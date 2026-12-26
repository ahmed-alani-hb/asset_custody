import frappe
from erpnext.assets.doctype.asset.asset import get_values_from_purchase_doc as core_method
from frappe.tests.utils import FrappeTestCase
from frappe.utils import today

from asset_custody.custody import OPTIONAL_FIELD, extend_bootinfo, get_values_from_purchase_doc


class TestCustody(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.company = frappe.get_all("Company", pluck="name")[0]
		if not frappe.db.exists("Location", "Custody Test"):
			frappe.get_doc({"doctype": "Location", "location_name": "Custody Test"}).insert()
		self.custody_item = self.make_item("Custody Test Item", optional=1)
		self.normal_item = self.make_item("Normal Test Item", optional=0)

	def make_item(self, name, optional):
		if not frappe.db.exists("Asset Category", name):
			account = frappe.db.get_value(
				"Account", {"company": self.company, "account_type": "Fixed Asset", "is_group": 0}
			)
			frappe.get_doc(
				{
					"doctype": "Asset Category",
					"asset_category_name": name,
					OPTIONAL_FIELD: optional,
					"accounts": [{"company_name": self.company, "fixed_asset_account": account}],
				}
			).insert()
		if not frappe.db.exists("Item", name):
			frappe.get_doc(
				{
					"doctype": "Item",
					"item_code": name,
					"item_group": frappe.db.get_value("Item Group", {"is_group": 0}),
					"stock_uom": "Nos",
					"is_stock_item": 0,
					"is_fixed_asset": 1,
					"asset_category": name,
				}
			).insert()
		return name

	def make_receipt(self, item, qty=1):
		receipt = frappe.get_doc(
			{
				"doctype": "Purchase Receipt",
				"company": self.company,
				"supplier": frappe.get_all("Supplier", pluck="name")[0],
				"items": [{"item_code": item, "qty": qty, "rate": 10, "asset_location": "Custody Test"}],
			}
		).insert()
		return receipt.submit()

	def make_asset(self, item, receipt=None):
		return frappe.get_doc(
			{
				"doctype": "Asset",
				"company": self.company,
				"item_code": item,
				"asset_name": item,
				"location": "Custody Test",
				"purchase_receipt": receipt,
				"gross_purchase_amount": 10,
				"purchase_date": today(),
				"available_for_use_date": today(),
				"asset_quantity": 1,
			}
		).insert()

	def test_boot_lists_only_marked_categories(self):
		boot = frappe._dict()
		extend_bootinfo(boot)
		self.assertIn(self.custody_item, boot.custody_asset_categories)
		self.assertNotIn(self.normal_item, boot.custody_asset_categories)

	def test_custody_reuses_used_up_receipt(self):
		receipt = self.make_receipt(self.custody_item).name
		self.make_asset(self.custody_item, receipt)
		self.assertRaises(
			frappe.ValidationError, core_method, receipt, self.custody_item, "Purchase Receipt"
		)
		values = get_values_from_purchase_doc(receipt, self.custody_item, "Purchase Receipt")
		self.assertEqual((values["gross_purchase_amount"], values["asset_quantity"]), (10, 1))

		asset = self.make_asset(self.custody_item, receipt)
		asset.submit()
		self.assertEqual(asset.purchase_receipt, receipt)
		self.assertFalse(frappe.db.exists("GL Entry", {"voucher_no": asset.name}))

	def test_custody_with_quantity_left_uses_erpnext(self):
		receipt = self.make_receipt(self.custody_item, qty=3).name
		args = (receipt, self.custody_item, "Purchase Receipt")
		self.assertEqual(get_values_from_purchase_doc(*args), core_method(*args))

	def test_other_categories_are_still_rejected(self):
		receipt = self.make_receipt(self.normal_item).name
		self.make_asset(self.normal_item, receipt)
		self.assertRaises(
			frappe.ValidationError,
			get_values_from_purchase_doc,
			receipt,
			self.normal_item,
			"Purchase Receipt",
		)

	def test_permissions_are_checked(self):
		receipt = self.make_receipt(self.custody_item).name
		self.make_asset(self.custody_item, receipt)
		frappe.set_user("Guest")
		self.assertRaises(
			frappe.PermissionError,
			get_values_from_purchase_doc,
			receipt,
			self.custody_item,
			"Purchase Receipt",
		)
