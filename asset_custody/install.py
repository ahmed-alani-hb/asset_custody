import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

from asset_custody.custody import OPTIONAL_FIELD

DEFAULT_CATEGORY = "ذمة"


def after_install():
	create_custom_fields(
		{
			"Asset Category": [
				{
					"fieldname": OPTIONAL_FIELD,
					"fieldtype": "Check",
					"label": "Purchase Document Optional",
					"description": "Assets of this category can be saved without a Purchase Receipt or Purchase Invoice, and can share a receipt whose quantity is already used.",
					"insert_after": "enable_cwip_accounting",
				}
			]
		}
	)
	if frappe.db.exists("Asset Category", DEFAULT_CATEGORY):
		frappe.db.set_value("Asset Category", DEFAULT_CATEGORY, OPTIONAL_FIELD, 1)


def before_uninstall():
	name = frappe.db.exists("Custom Field", {"dt": "Asset Category", "fieldname": OPTIONAL_FIELD})
	if name:
		frappe.delete_doc("Custom Field", name)
