// Copyright (c) 2026, test and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Ecommerce Channel", {
// 	refresh(frm) {

// 	},
// });
frappe.ui.form.on("Ecommerce Channel", {
	refresh(frm) {
		if (frm.doc.type === "Shopee") {
			frm.add_custom_button(__("Connect to Shopee"), function () {
				frappe.call({
					method: "test_woopee.woocommerce_shoppe.doctype.ecommerce_channel.ecommerce_channel.get_shopee_auth_url",
					callback: function (r) {
						const newTab = window.open(r.message, "_blank");
						if (newTab) newTab.focus();
					},
				});
			});
		}
	},
});
