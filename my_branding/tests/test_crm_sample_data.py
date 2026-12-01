"""No "Your CRM has sample data" card on a tenant without CRM demo data (v232).

my_branding.crm_defaults keeps CRM from seeding demo data without telling CRM's page the site holds
some; the patch my_branding.patches.crm_no_false_sample_data heals tenants that setup_guard flagged
"1". Uses CRM's own code (crm.demo.api, crm.www.crm.get_boot). Needs crm; skipped without it.
Run via:  bench --site <site> run-tests --module my_branding.tests.test_crm_sample_data
"""
import unittest
from unittest.mock import patch

import frappe

from my_branding import crm_defaults

PATCH = "my_branding.patches.crm_no_false_sample_data"


@unittest.skipUnless("crm" in frappe.get_installed_apps(), "crm is not installed on this site")
class TestCrmSampleData(unittest.TestCase):
	def setUp(self):
		saved = {k: frappe.db.get_default(k) for k in (crm_defaults.DEMO_STATE_KEY, crm_defaults.DEMO_LEADS_KEY)}

		def restore():
			for key, value in saved.items():
				frappe.db.set_default(key, value)

		self.addCleanup(restore)

	def _crm_page_says_demo_data(self):
		from crm.www.crm import get_boot

		return get_boot()["demo_data_created"]

	def test_a_provisioned_tenant_gets_no_demo_data_and_no_card(self):
		frappe.db.set_default(crm_defaults.DEMO_STATE_KEY, None)
		crm_defaults.skip_demo_data()
		from crm.demo.api import create_demo_data

		with patch("crm.demo.users.create_demo_users", side_effect=AssertionError("demo data seeded")):
			create_demo_data()  # CRM's setup_wizard_complete hook
		self.assertFalse(self._crm_page_says_demo_data())

	def test_a_tenant_flagged_by_the_old_setup_guard_is_healed(self):
		frappe.db.set_default(crm_defaults.DEMO_STATE_KEY, "1")
		frappe.db.set_default(crm_defaults.DEMO_LEADS_KEY, None)
		self.assertTrue(self._crm_page_says_demo_data(), "precondition: CRM shows the card")
		frappe.get_attr(PATCH + ".execute")()
		self.assertFalse(self._crm_page_says_demo_data())
		from crm.demo.api import create_demo_data

		with patch("crm.demo.users.create_demo_users", side_effect=AssertionError("demo data seeded")):
			create_demo_data()

	def test_a_site_with_real_demo_data_keeps_its_card(self):
		frappe.db.set_default(crm_defaults.DEMO_STATE_KEY, "1")
		frappe.db.set_default(crm_defaults.DEMO_LEADS_KEY, '["CRM-LEAD-2026-00001"]')
		frappe.get_attr(PATCH + ".execute")()
		self.assertTrue(self._crm_page_says_demo_data())
		self.assertEqual(frappe.db.get_default(crm_defaults.DEMO_STATE_KEY), "1")

	def test_the_flag_names_match_crm(self):
		from crm.demo import api

		self.assertEqual(api.DEMO_STATE_KEY, crm_defaults.DEMO_STATE_KEY)
		self.assertEqual(api.DEMO_LEADS_KEY, crm_defaults.DEMO_LEADS_KEY)


if __name__ == "__main__":
	unittest.main()
