"""No "Your CRM has sample data" card on a tenant without CRM demo data (v232).

my_branding.crm_defaults keeps CRM from seeding demo data without telling CRM's page the site holds
some; the patch my_branding.patches.crm_no_false_sample_data heals tenants that setup_guard flagged
"1". R-CRM-1 (v237): CRM 16.8 queues demo data on a System Manager's first /crm visit
(crm.demo.api.queue_demo_data); crm_defaults.ensure_no_demo_seeding (after_migrate / install hooks)
keeps it from doing so on every site with crm, and leaves a set key alone.
Uses CRM's own code (crm.demo.api, crm.www.crm.get_boot). Needs crm; skipped without it.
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
		keys = (crm_defaults.DEMO_STATE_KEY, crm_defaults.DEMO_LEADS_KEY, crm_defaults.DEMO_DISCARDED_KEY)
		saved = {k: frappe.db.get_default(k) for k in keys}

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
		self.assertEqual(api.DEMO_DISCARDED_KEY, crm_defaults.DEMO_DISCARDED_KEY)

	def _no_demo_keys(self):
		for key in (crm_defaults.DEMO_STATE_KEY, crm_defaults.DEMO_LEADS_KEY, crm_defaults.DEMO_DISCARDED_KEY):
			frappe.db.set_default(key, None)

	def _crm_queues_demo_data(self):
		from crm.demo.api import queue_demo_data

		with patch("frappe.enqueue") as enqueue:
			queue_demo_data()  # what crm/www/crm.py runs for a System Manager while setup is unfinished
		return enqueue.called

	def test_crm_16_8_seeds_a_site_without_the_guard(self):
		self._no_demo_keys()
		self.assertTrue(self._crm_queues_demo_data(), "CRM no longer seeds by itself: R-CRM-1 guard can be revisited")

	def test_a_site_that_got_crm_late_is_guarded_by_migrate(self):
		self._no_demo_keys()
		self.assertTrue(crm_defaults.ensure_no_demo_seeding())
		self.assertFalse(self._crm_queues_demo_data())
		self.assertFalse(self._crm_page_says_demo_data())
		self.assertFalse(crm_defaults.ensure_no_demo_seeding(), "a second migrate writes nothing")

	def test_crm_installed_after_my_branding_is_guarded_at_install(self):
		self._no_demo_keys()
		with patch.object(crm_defaults, "turn_off"):  # the digest is test_crm_morning_digest's
			crm_defaults.after_app_install("crm")
		self.assertFalse(self._crm_queues_demo_data())

	def test_real_demo_data_and_a_discard_are_kept(self):
		self._no_demo_keys()
		frappe.db.set_default(crm_defaults.DEMO_STATE_KEY, "1")
		frappe.db.set_default(crm_defaults.DEMO_LEADS_KEY, '["CRM-LEAD-2026-00001"]')
		self.assertFalse(crm_defaults.ensure_no_demo_seeding())
		self.assertEqual(frappe.db.get_default(crm_defaults.DEMO_STATE_KEY), "1")
		self.assertTrue(self._crm_page_says_demo_data())
		self._no_demo_keys()
		frappe.db.set_default(crm_defaults.DEMO_DISCARDED_KEY, "1")
		self.assertFalse(crm_defaults.ensure_no_demo_seeding())
		self.assertIsNone(frappe.db.get_default(crm_defaults.DEMO_STATE_KEY))


if __name__ == "__main__":
	unittest.main()
