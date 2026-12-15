"""Frappe CRM defaults that NexumAir sets differently from CRM's own.

1. The morning digest e-mail starts OFF (owner decision D1, 2026-11-29).
   CRM 16.5 added FCRM Settings "Morning digest email" (enable_morning_digest, field default 1), an
   hourly job that mails every sales user a summary at about 8 AM, and the patch
   crm.patches.v1_0.enable_morning_digest that switches it on for every existing site. NexumAir keeps
   it off until a site admin turns it on in CRM Settings > General. Each path below writes 0 once
   and never again, so that choice is the admin's from then on:
   - an existing site: the post_model_sync patch my_branding.patches.crm_morning_digest_off;
   - a site that gets crm later (a paid plan change, or provisioning a Business tenant, installs crm
     after my_branding): the `after_app_install` hook. crm's after_install saves FCRM Settings with
     the field default 1, and frappe marks crm's own patches done without running them;
   - my_branding installed on a site that already has crm: the `after_install` hook.
   A site without crm has no FCRM Settings and nothing happens.

2. No "Your CRM has sample data" card on a site that has none.
   CRM reads its default `crm_demo_data_created` two ways: any value stops crm.demo.api
   create_demo_data (the setup_wizard_complete hook that seeds @example.com demo users, leads and
   deals), and the value "1" means "this site holds demo data" (crm/www/crm.py demo_data_created),
   which CRM 16.5 shows to Sales and System Managers as a sidebar card with "Clear sample data".
   setup_guard.autocomplete_setup stored "1" to stop the seeding, so every tenant showed the card.
   NO_DEMO_DATA still stops the seeding and is not "1". Sites that really hold CRM demo data keep "1".

   CRM 16.8 seeds on its own (R-CRM-1, v237): crm/www/crm.py get_context calls
   crm.demo.api.queue_demo_data() whenever a System Manager opens /crm while FCRM Settings
   setup_completed is 0, and it seeds unless crm_demo_data_created or the new
   crm_demo_data_discarded is set. setup_guard stores NO_DEMO_DATA only on sites that had crm at
   provisioning; a site that gets crm later (a paid plan change) had neither key and would be seeded
   with @example.com demo users (assignment mails hard-bounce at Resend). ensure_no_demo_seeding
   stores NO_DEMO_DATA on every site with crm where CRM itself would seed (neither key set): when crm
   is installed after my_branding (after_app_install), when my_branding is installed after crm
   (after_install), and on every migrate (after_migrate: tenants that got crm before v237, restored
   backups, the nightly demo restore). It never changes a key that is set, so a site holding real
   demo data ("1"), a site that discarded it, and every tenant setup_guard already guarded keep
   their value, and a second run writes nothing.

3. CRM's dropdown sync runs twice per migrate (DEMORESET-01b, v235).
   crm.fcrm.doctype.fcrm_settings.fcrm_settings.after_migrate -> sync_table("dropdown_items", ...)
   APPENDS a missing standard item as given by the hook; the "help" item has no parent_submenu key,
   so the new row stores NULL. Only an EXISTING standard row is normalised
   (`existing.parent_submenu = item.get("parent_submenu") or ""`). A site that lacks the row (the
   demo golden DB, restored every night) therefore ends one migrate on NULL and the NEXT migrate
   (release stage / deploy) changes it to "": a data delta on demo every release (v234 DEMORESET-01).
   resync_crm_dropdown_items runs that sync once more from my_branding's after_migrate, so every
   migrate makes two passes in either installed-app order and ends on "". Each call builds a fresh
   FCRMSettings, whose load_from_db reads tabSingles and the child table with plain SQL on the same
   connection (no document cache), so the second pass sees the first pass's row in the same process.
"""

import frappe

CRM_DIGEST_PATCH = "crm.patches.v1_0.enable_morning_digest"

DEMO_STATE_KEY = "crm_demo_data_created"  # crm.demo.api.DEMO_STATE_KEY
DEMO_LEADS_KEY = "crm_demo_leads"  # crm.demo.api.DEMO_LEADS_KEY: set only when demo data was created
DEMO_DISCARDED_KEY = "crm_demo_data_discarded"  # crm.demo.api.DEMO_DISCARDED_KEY (CRM 16.8)
NO_DEMO_DATA = "0"


def has_digest_setting():
	return bool(
		frappe.db.exists("DocType", "FCRM Settings")
		and frappe.get_meta("FCRM Settings").has_field("enable_morning_digest")
	)


def turn_off():
	"""Switch the morning digest off. Returns whether the site has the setting."""
	if not has_digest_setting():
		return False
	frappe.db.set_single_value("FCRM Settings", "enable_morning_digest", 0)
	return True


def after_app_install(app_name):
	if app_name == "crm":
		turn_off()
		_guard_demo_seeding()


def after_install():
	turn_off()
	ensure_no_demo_seeding()


def skip_demo_data():
	"""Before CRM's setup-wizard hook runs: never seed demo data, and do not claim any exists."""
	frappe.db.set_default(DEMO_STATE_KEY, NO_DEMO_DATA)


def _stored_default(key):
	# The committed row, not the defaults cache: a stale cache must never make us overwrite a "1".
	return frappe.db.get_value("DefaultValue", {"parent": "__default", "defkey": key}, "defvalue")


def _guard_demo_seeding():
	"""Where CRM would seed demo data (neither key set, crm.demo.api.queue_demo_data's own test),
	store NO_DEMO_DATA. Returns whether it wrote."""
	if _stored_default(DEMO_STATE_KEY) or _stored_default(DEMO_DISCARDED_KEY):
		return False
	skip_demo_data()
	return True


def ensure_no_demo_seeding():
	"""Every site with crm: CRM never seeds demo data by itself (R-CRM-1, see 2. above).
	after_install / after_migrate. Returns whether it wrote."""
	if "crm" not in frappe.get_installed_apps():
		return False
	return _guard_demo_seeding()


def clear_false_demo_claim():
	"""A site that says it holds CRM demo data but never created any stops saying so.
	Returns whether it changed the flag."""
	if frappe.db.get_default(DEMO_STATE_KEY) != "1" or frappe.db.get_default(DEMO_LEADS_KEY):
		return False
	skip_demo_data()
	return True


CRM_DROPDOWN_SYNC = "crm.fcrm.doctype.fcrm_settings.fcrm_settings.after_migrate"


def resync_crm_dropdown_items():
	"""after_migrate: run CRM's idempotent dropdown sync once more (see 3. above).

	Only with crm installed. Never fails a migrate: an error goes to Error Log (on the demo site
	titled reconcile_demo..., which the ops watchdog's check 11 reports)."""
	savepoint = None
	try:
		if "crm" not in frappe.get_installed_apps() or not frappe.db.exists("DocType", "FCRM Settings"):
			return False
		savepoint = "nx_crm_dropdown_resync"
		frappe.db.savepoint(savepoint)
		frappe.get_attr(CRM_DROPDOWN_SYNC)()
		return True
	except Exception:
		if savepoint:
			try:
				frappe.db.rollback(save_point=savepoint)  # a half-done sync leaves nothing behind
			except Exception:
				pass
		title = (
			"reconcile_demo_crm_dropdown failed"
			if frappe.conf.get("is_demo_site")
			else "my_branding resync_crm_dropdown_items failed"
		)
		try:
			frappe.log_error(title=title, message=frappe.get_traceback())
		except Exception:
			pass
		return False
