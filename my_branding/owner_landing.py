"""Owner landing at user creation (v238).

my_branding.branding.ensure_owner_landing (after_migrate, since 2026-08-23) lands owner-type
users (enabled System Users with System Manager) on the owner-first Home workspace by setting
their empty `default_workspace` to "Home" (frappe's get_home_page then returns /app/home for the
post-login redirect and for the bare `/` the desktop app opens).

That reconciler only runs on a migrate. provision-tenant.sh creates the customer's admin user
AFTER the tenant's only provisioning migrate (step [4/6] after [2/6]), so a new tenant's admin
landed on the bare /desk launcher until the next release migrate changed it (a tenant,
provisioned 2026-12-14: v237's stage measured tabUser default_workspace NULL -> Home). The same
held for a System Manager a tenant adds later.

`land_new_owner` is the same rule applied when a user BECOMES owner-type: a User before_save
hook, so the value is written with the user's own row in the same save — whoever creates the
user (provision-tenant.sh `frappe.client.insert`, the desk User form, the CRM invite flow, a data
import) and whenever System Manager is added later. Like the reconciler it never overrides a
default_workspace the user (or anyone) set, and it leaves Administrator and Guest alone. A user
who was already a System Manager is left as they are (their empty choice is the reconciler's,
as before), so an ordinary save of an existing owner changes nothing.
"""

import frappe

OWNER_ROLE = "System Manager"
OWNER_WORKSPACE = "Home"
SKIP_USERS = ("Administrator", "Guest")


def _roles(doc):
	return {row.role for row in (doc.get("roles") or []) if row.get("role")}


def becomes_owner(doc):
	"""True when this save makes `doc` an owner-type user who has no landing yet."""
	if doc.name in SKIP_USERS or doc.get("default_workspace"):
		return False
	if not doc.get("enabled") or doc.get("user_type") != "System User":
		return False
	if OWNER_ROLE not in _roles(doc):
		return False
	before = None if doc.is_new() else doc.get_doc_before_save()
	return before is None or OWNER_ROLE not in _roles(before)


def land_new_owner(doc, method=None):
	"""User before_save: a new owner-type user lands on the Home workspace (see module doc).
	Hardened: a failure is logged and never blocks saving the user."""
	try:
		if not becomes_owner(doc):
			return
		if not frappe.db.exists("Workspace", OWNER_WORKSPACE):
			return
		doc.default_workspace = OWNER_WORKSPACE
		# get_home_page caches per user under "home_page"
		frappe.cache.hdel("home_page", doc.name)
	except Exception:
		frappe.log_error(title="my_branding land_new_owner failed", message=frappe.get_traceback())
