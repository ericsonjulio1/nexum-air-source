"""CRM stops telling every tenant "Your CRM has sample data" (v232).

setup_guard.autocomplete_setup used to store crm_demo_data_created = "1" to keep CRM from seeding
demo data, and CRM reads "1" as "this site holds demo data": CRM 16.5 shows Sales and System Managers
a "Clear sample data" card on every tenant. Sites that never created CRM demo data get the value that
still stops the seeding but claims nothing (my_branding.crm_defaults). A site that really holds CRM
demo data keeps its flag and the card. Runs once per site.
"""

import frappe

from my_branding import crm_defaults


def execute():
	if "crm" not in frappe.get_installed_apps():
		return
	crm_defaults.clear_false_demo_claim()
