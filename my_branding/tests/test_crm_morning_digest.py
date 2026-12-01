"""CRM's morning digest starts off on NexumAir sites (owner decision D1, 2026-11-29).

my_branding.patches.crm_morning_digest_off (existing sites) and the my_branding.crm_defaults install
hooks (crm or my_branding installed later) write FCRM Settings.enable_morning_digest = 0 once; an
admin's later choice stands. Needs crm on the test site; skipped without it.
Run via:  bench --site <site> run-tests --module my_branding.tests.test_crm_morning_digest
"""
import unittest
from unittest.mock import patch

import frappe
from frappe.modules.patch_handler import run_single

from my_branding import crm_defaults

PATCH = "my_branding.patches.crm_morning_digest_off"
CRM_PATCH = crm_defaults.CRM_DIGEST_PATCH


def _digest():
	return frappe.db.get_single_value("FCRM Settings", "enable_morning_digest")


def _logged(patch_name):
	return frappe.get_all("Patch Log", filters={"patch": patch_name}, pluck="name")


@unittest.skipUnless("crm" in frappe.get_installed_apps(), "crm is not installed on this site")
class TestCrmMorningDigest(unittest.TestCase):
	def setUp(self):
		before = _digest()
		logged = {name: _logged(name) for name in (PATCH, CRM_PATCH)}

		def restore():
			# The patches commit (frappe's patch runner does), so put the site back as it was.
			for name, rows in logged.items():
				if not rows:
					frappe.db.delete("Patch Log", {"patch": name})
				elif not _logged(name):
					frappe.get_doc({"doctype": "Patch Log", "patch": name}).insert(ignore_permissions=True)
			frappe.db.set_single_value("FCRM Settings", "enable_morning_digest", before)
			frappe.db.commit()

		self.addCleanup(restore)

	def _pending(self, *names):
		for name in names:
			frappe.db.delete("Patch Log", {"patch": name})

	def test_the_upgrade_ends_off_when_my_branding_runs_before_crm(self):
		# Installed-app order on most sites: my_branding's patch runs before crm's.
		self._pending(PATCH, CRM_PATCH)
		frappe.db.set_single_value("FCRM Settings", "enable_morning_digest", 0)
		run_single(patchmodule=PATCH)
		self.assertEqual(_digest(), 0)
		self.assertTrue(_logged(CRM_PATCH), "crm's patch runs inside ours and is recorded as done")
		run_single(patchmodule=CRM_PATCH)  # crm's own turn later in the same migrate
		self.assertEqual(_digest(), 0)

	def test_the_upgrade_ends_off_when_crm_runs_first(self):
		self._pending(PATCH, CRM_PATCH)
		run_single(patchmodule=CRM_PATCH)
		self.assertEqual(_digest(), 1, "precondition: crm 16.5 switches the digest on")
		run_single(patchmodule=PATCH)
		self.assertEqual(_digest(), 0)

	def test_an_admin_who_turns_it_on_keeps_it_on(self):
		self._pending(PATCH)
		run_single(patchmodule=PATCH)
		frappe.db.set_single_value("FCRM Settings", "enable_morning_digest", 1)
		run_single(patchmodule=PATCH)  # the next migrate: already done, skipped
		run_single(patchmodule=CRM_PATCH)
		self.assertEqual(_digest(), 1)

	def test_crm_installed_after_my_branding_starts_off(self):
		frappe.db.set_single_value("FCRM Settings", "enable_morning_digest", 1)
		crm_defaults.after_app_install("hrms")
		self.assertEqual(_digest(), 1, "another app's install leaves CRM alone")
		crm_defaults.after_app_install("crm")
		self.assertEqual(_digest(), 0)
		self.assertIn("my_branding.crm_defaults.after_app_install", frappe.get_hooks("after_app_install"))

	def test_my_branding_installed_on_a_crm_site_starts_off(self):
		frappe.db.set_single_value("FCRM Settings", "enable_morning_digest", 1)
		crm_defaults.after_install()
		self.assertEqual(_digest(), 0)
		self.assertIn("my_branding.crm_defaults.after_install", frappe.get_hooks("after_install", app_name="my_branding"))

	def test_a_site_without_crm_settings_is_left_alone(self):
		with patch.object(crm_defaults, "has_digest_setting", return_value=False), patch.object(
			frappe.db, "set_single_value"
		) as write:
			self.assertFalse(crm_defaults.turn_off())
			crm_defaults.after_app_install("crm")
		write.assert_not_called()


if __name__ == "__main__":
	unittest.main()
