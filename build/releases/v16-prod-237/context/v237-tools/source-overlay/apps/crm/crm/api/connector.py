from urllib.parse import urlencode, urlsplit

import frappe
from frappe import _

# Nexum: no default gateway. Upstream points every site at Frappe's MCP gateway (https://mcp.bom.frappe.cloud) and,
# from after_install and EVERY after_migrate, registers it as a public OAuth client with scope "all" for every
# System User. On a NexumAir site that is an unreviewed third party able to hold full-access tokens to tenant data,
# so the connector stays off until the server admin sets `mcp_gateway_url` in site config (the same key upstream
# uses to point a test site elsewhere): no OAuth client is created and return_to_connector refuses every URL.
CLIENT_ID = "mcp-gateway"


@frappe.whitelist(methods=["GET"])
def return_to_connector(return_to: str):
	"""Send a user who signed in from an AI app back to the gateway, with this site's address."""
	if not is_gateway(return_to):
		frappe.throw(_("This app cannot connect to your CRM."), frappe.PermissionError)

	site = frappe.local.request.host
	frappe.local.response["type"] = "redirect"
	frappe.local.response["location"] = (
		f"{return_to}{'&' if '?' in return_to else '?'}{urlencode({'site': site})}"
	)


def gateway_url() -> str:
	"""The MCP gateway for ChatGPT and Claude: `mcp_gateway_url` in site config, else none (Nexum: off by default)."""
	return (frappe.conf.get("mcp_gateway_url") or "").rstrip("/")


def is_gateway(url: str) -> bool:
	gateway_address = gateway_url()
	if not gateway_address:
		return False
	parts, gateway = urlsplit(url), urlsplit(gateway_address)
	return bool(gateway.scheme and gateway.netloc) and (parts.scheme, parts.netloc) == (gateway.scheme, gateway.netloc)


def ensure_gateway_client():
	"""The public OAuth client the gateway signs users in with. Its only redirect is the gateway,
	so no other app can receive its codes. Nexum: nothing without a configured gateway."""
	if not gateway_url():
		return
	redirect_uri = f"{gateway_url()}/site/callback"
	if frappe.db.get_value("OAuth Client", CLIENT_ID, "redirect_uris") == redirect_uri:
		return

	values = {
		"app_name": "ChatGPT and Claude",
		"redirect_uris": redirect_uri,
		"default_redirect_uri": redirect_uri,
		"grant_type": "Authorization Code",
		"response_type": "Code",
		"token_endpoint_auth_method": "None",
		"scopes": "all",
		"skip_authorization": 0,
	}
	if frappe.db.exists("OAuth Client", CLIENT_ID):
		frappe.get_doc("OAuth Client", CLIENT_ID).update(values).save(ignore_permissions=True)
	else:
		frappe.get_doc({"doctype": "OAuth Client", **values}).insert(
			ignore_permissions=True, set_name=CLIENT_ID
		)
