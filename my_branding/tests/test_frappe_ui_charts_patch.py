"""Every NexumAir site uses Frappe 16.60's frappe-ui charts (owner decision, 2026-11-23).

my_branding.patches.use_frappe_ui_charts turns System Settings "Use Classic Charts" off after
frappe.patches.v17_0.keep_existing_sites_on_classic_charts turned it on for an upgraded site.
Run via:  bench --site <site> run-tests --module my_branding.tests.test_frappe_ui_charts_patch
"""
import unittest
from unittest.mock import patch

import frappe

PATCH = "my_branding.patches.use_frappe_ui_charts.execute"
FRAPPE_PATCH = "frappe.patches.v17_0.keep_existing_sites_on_classic_charts.execute"


def _state():
	return (
		frappe.db.get_single_value("System Settings", "use_classic_charts"),
		frappe.defaults.get_defaults().get("use_classic_charts"),
	)


class TestFrappeUiChartsPatch(unittest.TestCase):
	def setUp(self):
		self.addCleanup(
			frappe.db.set_single_value,
			"System Settings",
			"use_classic_charts",
			frappe.db.get_single_value("System Settings", "use_classic_charts"),
		)
		self.addCleanup(
			frappe.db.set_default, "use_classic_charts", frappe.db.get_default("use_classic_charts")
		)

	def test_an_upgraded_site_ends_on_the_new_charts(self):
		# The migrate order: frappe's post_model_sync patch first, then my_branding's.
		with patch("frappe.is_setup_complete", return_value=True):
			frappe.get_attr(FRAPPE_PATCH)()
		self.assertEqual(_state(), (1, "1"), "precondition: frappe keeps an upgraded site classic")
		frappe.get_attr(PATCH)()
		self.assertEqual(_state(), (0, "0"))

	def test_running_again_keeps_the_new_charts(self):
		frappe.db.set_single_value("System Settings", "use_classic_charts", 0)
		frappe.db.set_default("use_classic_charts", 0)
		for _ in range(2):
			frappe.get_attr(PATCH)()
			self.assertEqual(_state(), (0, "0"))


if __name__ == "__main__":
	unittest.main()
