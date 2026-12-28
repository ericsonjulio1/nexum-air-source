from urllib.parse import urlencode, urlsplit

import frappe
from frappe import _

# Nexum: no default gateway. Upstream points every site at Frappe's MCP gateway (https://mcp.bom.frappe.cloud) and,
# from after_install and EVERY after_migrate, registers it as a public OAuth client with scope "all" for every
# System User (CRM 16.10: skip_authorization 1, i.e. without the site's consent screen). On a NexumAir site that is
# an unreviewed third party able to hold full-access tokens to tenant data, so the connector stays off until the
# server admin sets `mcp_gateway_url` in site config (the same key upstream uses to point a test site elsewhere):
# no OAuth client is created and return_to_connector refuses every URL.
CLIENT_ID = "mcp-gateway"
# The gateway keeps a sign in open for 30 minutes.
PENDING_TTL = 1800


@frappe.whitelist(methods=["GET"])
def return_to_connector(return_to: str):
	"""Send a user who signed in from an AI app back to the gateway, with this site's address."""
	if not is_gateway(return_to):
		frappe.throw(_("This app cannot connect to your CRM."), frappe.PermissionError)

	from crm.www.crm import will_see_guided_setup

	site = frappe.local.request.host
	location = f"{return_to}{'&' if '?' in return_to else '?'}{urlencode({'site': site})}"
	if will_see_guided_setup():
		# A new site finishes its guided setup first, which then sends the user on.
		frappe.cache.set_value(pending_key(), location, expires_in_sec=PENDING_TTL)
		location = "/crm/setup"
	redirect(location)


@frappe.whitelist(methods=["GET"])
def continue_to_connector():
	"""After the guided setup, back to the AI app the user signed in from, else to the CRM."""
	location = frappe.cache.get_value(pending_key()) or "/crm"
	frappe.cache.delete_value(pending_key())
	redirect(location)


def has_pending_return() -> bool:
	return bool(frappe.cache.get_value(pending_key()))


def pending_key() -> str:
	return f"crm_connector_return:{frappe.session.user}"


def redirect(location: str):
	frappe.local.response["type"] = "redirect"
	frappe.local.response["location"] = location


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
	so no other app can receive its codes. It skips the site's consent screen: the person already
	allowed the AI app on the gateway's own page. Nexum: nothing without a configured gateway, and the site's consent screen stays on."""
	if not gateway_url():
		return
	redirect_uri = f"{gateway_url()}/site/callback"
	values = {
		"app_name": "ChatGPT and Claude",
		"redirect_uris": redirect_uri,
		"default_redirect_uri": redirect_uri,
		"grant_type": "Authorization Code",
		"response_type": "Code",
		"token_endpoint_auth_method": "None",
		"scopes": "all",
		# Nexum: keep the site's consent screen (upstream 16.10: 1), also for a gateway the server admin opted into.
		"skip_authorization": 0,
	}
	# Nexum: a migrate re-pins only how the gateway signs in (its redirect and the code flow of a public client); the
	# app name, scopes and consent setting stay what the site admin set after the client was created.
	pinned = {
		key: values[key]
		for key in ("redirect_uris", "default_redirect_uri", "grant_type", "response_type", "token_endpoint_auth_method")
	}
	current = frappe.db.get_value("OAuth Client", CLIENT_ID, list(pinned), as_dict=True)
	if current and all(current[key] == value for key, value in pinned.items()):
		return
	if current:
		frappe.get_doc("OAuth Client", CLIENT_ID).update(pinned).save(ignore_permissions=True)
	else:
		frappe.get_doc({"doctype": "OAuth Client", **values}).insert(
			ignore_permissions=True, set_name=CLIENT_ID
		)
