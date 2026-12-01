"""CRM's morning digest e-mail stays off on an existing site (owner decision D1, 2026-11-29).

crm.patches.v1_0.enable_morning_digest (CRM 16.5) switches the digest ON for every site. A migrate
runs each app's post_model_sync patches in installed-app order, and on most NexumAir sites
my_branding was installed before crm (every plan installs erpnext, my_branding, then the rest), so
crm's patch would run after this one and switch the digest back on. This patch therefore runs
crm's patch first when it is still pending (frappe then records it as done and skips it at crm's
turn), and only then switches the digest off. On a site where crm's patch already ran, it only
switches the digest off.

It runs once per site; a site admin can switch the digest back on in CRM Settings > General.
See my_branding.crm_defaults for the install paths.
"""

import frappe
from frappe.modules.patch_handler import get_patches_from_app, run_single

from my_branding import crm_defaults


def execute():
	if "crm" not in frappe.get_installed_apps() or not crm_defaults.has_digest_setting():
		return
	if crm_defaults.CRM_DIGEST_PATCH in get_patches_from_app("crm"):
		# A no-op when crm's patch already ran (run_single checks the Patch Log).
		run_single(patchmodule=crm_defaults.CRM_DIGEST_PATCH)
	crm_defaults.turn_off()
