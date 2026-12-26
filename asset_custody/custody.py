import frappe
from erpnext.assets.doctype.asset import asset as erpnext_asset
from erpnext.controllers.buying_controller import get_linked_asset_qty
from frappe.utils import flt

OPTIONAL_FIELD = "custom_purchase_document_optional"


def extend_bootinfo(bootinfo):
	bootinfo.custody_asset_categories = frappe.get_all(
		"Asset Category", filters={OPTIONAL_FIELD: 1}, pluck="name"
	)


@frappe.whitelist()
def get_values_from_purchase_doc(
	purchase_doc_name: str, item_code: str, doctype: str, asset: str | None = None
):
	"""Let custody assets reuse a purchase document whose quantity is already linked to assets.

	Everything else goes to ERPNext, which rejects such a document since v15.125.0.
	"""
	if doctype in ("Purchase Receipt", "Purchase Invoice") and is_custody_item(item_code):
		values = get_values_from_used_up_doc(purchase_doc_name, item_code, doctype, asset)
		if values:
			return values

	return erpnext_asset.get_values_from_purchase_doc(purchase_doc_name, item_code, doctype, asset)


def is_custody_item(item_code):
	category = frappe.db.get_value("Item", item_code, "asset_category")
	return bool(category and frappe.db.get_value("Asset Category", category, OPTIONAL_FIELD))


def get_values_from_used_up_doc(purchase_doc_name, item_code, doctype, asset=None):
	"""Return the values for one more unit, or None when ERPNext can handle the document itself."""
	# same permission checks as the ERPNext method
	frappe.has_permission("Asset", "write", throw=True)
	purchase_doc = frappe.get_doc(doctype, purchase_doc_name)
	purchase_doc.check_permission("read")
	if asset:
		frappe.get_doc("Asset", asset).check_permission("write")

	rows = purchase_doc.get("items", {"item_code": item_code})
	linked_qty = get_linked_asset_qty(frappe.scrub(doctype) + "_item", [row.name for row in rows], asset)
	if not rows or any(flt(row.qty) > flt(linked_qty.get(row.name)) for row in rows):
		return None

	row = rows[0]
	return {
		"company": purchase_doc.company,
		"purchase_date": purchase_doc.posting_date,
		"gross_purchase_amount": flt(row.valuation_rate) * flt(row.conversion_factor or 1),
		"asset_quantity": 1,
		"cost_center": row.cost_center or purchase_doc.get("cost_center"),
		"asset_location": row.get("asset_location"),
		# no row has quantity left, so the asset refers to the document only
		"purchase_receipt_item": None,
		"purchase_invoice_item": None,
	}
