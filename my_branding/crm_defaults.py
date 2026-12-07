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


def after_install():
	turn_off()


def skip_demo_data():
	"""Before CRM's setup-wizard hook runs: never seed demo data, and do not claim any exists."""
	frappe.db.set_default(DEMO_STATE_KEY, NO_DEMO_DATA)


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
