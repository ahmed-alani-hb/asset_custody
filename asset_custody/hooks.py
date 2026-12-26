app_name = "asset_custody"
app_title = "Asset Custody"
app_publisher = "Honey Bird"
app_description = "Custody assets in ERPNext without a mandatory purchase document"
app_email = ""
app_license = "mit"

required_apps = ["erpnext"]

after_install = "asset_custody.install.after_install"
before_uninstall = "asset_custody.install.before_uninstall"

extend_bootinfo = "asset_custody.custody.extend_bootinfo"

doctype_js = {"Asset": "public/js/asset.js"}

override_whitelisted_methods = {
	"erpnext.assets.doctype.asset.asset.get_values_from_purchase_doc": "asset_custody.custody.get_values_from_purchase_doc"
}
