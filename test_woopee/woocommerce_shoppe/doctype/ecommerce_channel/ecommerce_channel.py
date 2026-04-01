# Copyright (c) 2026, test and contributors
# For license information, please see license.txt

import requests
import frappe
from frappe.model.document import Document
import time
import hmac
import hashlib
from frappe import _
from frappe.model.meta import add_to_date
from frappe.utils import now_datetime

class EcommerceChannel(Document):
	pass

@frappe.whitelist(allow_guest=True)
def get_shopee_auth_url():

    partner_id = frappe.db.get_single_value("Woocommerce Shoppe Settings", "partner_id")
    partner_key = frappe.db.get_single_value("Woocommerce Shoppe Settings", "partner_key")
    redirect_url = frappe.db.get_single_value("Woocommerce Shoppe Settings", "redirect_url")

    old_url = f"https://nonvisional-raven-spastically.ngrok-free.dev/"
    path = "/api/v2/auth/token/get"
    timestamp = int(time.time())

    shop_id = "226818200"

    base_string = f"{partner_id}{path}{timestamp}{shop_id}"

    sign = hmac.new(
        partner_key.encode(),
        base_string.encode(),
        hashlib.sha256
    ).hexdigest()

    # print("sign: ", sign)
    # print("timestamp: ", timestamp)

    url = f"https://open.sandbox.test-stable.shopee.com/auth?auth_type=seller&partner_id={partner_id}&redirect_uri={redirect_url}/api/method/test_woopee.woocommerce_shoppe.doctype.ecommerce_channel.ecommerce_channel.sp_call_back_code&response_type=code"
    #url_golive = f"https://open.shopee.com/auth?auth_type=seller&partner_id={partner_id}&redirect_uri={redirect_url}&response_type=code"
    return url

@frappe.whitelist()
def sp_call_back_code(code, shop_id):
    frappe.db.set_value("Ecommerce Channel", shop_id, "shop_code", code)
    frappe.db.set_value("Ecommerce Channel", shop_id, "connection_status", "Connected")
    refresh_token, access_token, time_exp = sp_get_token(code, shop_id)
    frappe.db.set_value("Ecommerce Channel", shop_id, "refresh_token", refresh_token)
    frappe.db.set_value("Ecommerce Channel", shop_id, "access_token", access_token)
    frappe.db.set_value("Ecommerce Channel", shop_id, "token_expiry", time_exp)
    frappe.db.commit()

    print("refresh_token: ", refresh_token)
    print("access_token: ", access_token)
    print("token_expiry: ", time_exp)
    return _("Shop connected successfully")


@frappe.whitelist()
def sp_get_token(code, shop_id):
    partner_id = frappe.db.get_single_value("Woocommerce Shoppe Settings", "partner_id")
    partner_key = frappe.db.get_single_value("Woocommerce Shoppe Settings", "partner_key")
    # redirect_url = frappe.db.get_single_value("Woocommerce Shoppe Settings", "redirect_url")


    path = "/api/v2/auth/token/get"
    timestamp = int(time.time())
    base_string = f"{partner_id}{path}{timestamp}{shop_id}"

    sign = hmac.new(
		partner_key.encode(),
		base_string.encode(),
		hashlib.sha256
	).hexdigest()

    params = {
        "shop_id": shop_id,
        "partner_id": partner_id,
        "timestamp": timestamp,
        "sign": sign
    }

    print("sign: ", sign)
    print("timestamp: ", timestamp)
    print("shop_id: ", shop_id)

    payload = {
        "code": code,
        "shop_id": shop_id,
        "partner_id": partner_id,
    }

    headers = {
        "Content-Type": "application/json"
    }

    url = f"https://openplatform.sandbox.test-stable.shopee.sg{path}"
    response = requests.post(url, params=params, json=payload, headers=headers)

    refresh_token = response.json()["refresh_token"]
    access_token = response.json()["access_token"]
    expires_in = int(response.json()["expire_in"])
    time_exp = add_to_date(now_datetime(), seconds=expires_in)

    print("refresh_token: ", refresh_token)
    print("access_token: ", access_token)
    print("token_expiry: ", time_exp)

    return refresh_token, access_token, time_exp
