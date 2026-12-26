// ERPNext makes the purchase document mandatory in "toggle_reference_doc".
// This handler runs after it and lifts that for categories marked "Purchase Document Optional".
frappe.ui.form.on("Asset", {
	asset_category(frm) {
		frm.trigger("toggle_reference_doc");
	},

	toggle_reference_doc(frm) {
		const categories = frappe.boot.custody_asset_categories || [];
		if (!categories.includes(frm.doc.asset_category)) return;

		["purchase_receipt", "purchase_receipt_item", "purchase_invoice", "purchase_invoice_item"].forEach(
			(field) => frm.toggle_reqd(field, 0)
		);
	},
});
