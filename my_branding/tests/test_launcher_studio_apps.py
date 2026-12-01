"""One Helpdesk tile on the apps screen (owner screenshot, v231 live, 2026-11-29).

Frappe 16.60+ lists every published Studio App on the apps screen and in the app switcher;
Helpdesk's own Studio App "helpdesk" (its /help portal, no favicon) drew a second, letter "H"
"Helpdesk" tile. my_branding.boot drops a Studio App named after an installed app.
Run via:  bench --site <site> run-tests --module my_branding.tests.test_launcher_studio_apps
"""
import unittest
from unittest.mock import patch

import frappe

from my_branding import boot

INSTALLED = ["frappe", "erpnext", "my_branding", "helpdesk"]
HELPDESK_PORTAL = {"name": "helpdesk", "app_title": "Helpdesk", "route": "help", "favicon": None}
OWN_APP = {"name": "field-visits", "app_title": "Field Visits", "route": "visits", "favicon": None}


class TestLauncherStudioApps(unittest.TestCase):
	def test_an_installed_apps_portal_is_not_a_second_tile(self):
		bootinfo = frappe._dict(studio_apps=[dict(HELPDESK_PORTAL), dict(OWN_APP)])
		with patch.object(frappe, "get_installed_apps", return_value=INSTALLED):
			boot.drop_app_portal_studio_apps(bootinfo)
		self.assertEqual(bootinfo.studio_apps, [OWN_APP])

	def test_without_helpdesk_its_name_is_just_a_studio_app(self):
		bootinfo = frappe._dict(studio_apps=[dict(HELPDESK_PORTAL)])
		with patch.object(frappe, "get_installed_apps", return_value=INSTALLED[:-1]):
			boot.drop_app_portal_studio_apps(bootinfo)
		self.assertEqual(bootinfo.studio_apps, [HELPDESK_PORTAL])

	def test_a_boot_without_studio_apps_is_untouched(self):
		for bootinfo in (frappe._dict(), frappe._dict(studio_apps=[])):
			boot.drop_app_portal_studio_apps(bootinfo)
			self.assertFalse(bootinfo.get("studio_apps"))

	def test_the_desk_boot_runs_it(self):
		bootinfo = frappe._dict(app_data=[], studio_apps=[dict(HELPDESK_PORTAL), dict(OWN_APP)])
		with patch.object(frappe, "get_installed_apps", return_value=INSTALLED):
			boot.boot_session(bootinfo)
		self.assertEqual([a["name"] for a in bootinfo.studio_apps], ["field-visits"])


if __name__ == "__main__":
	unittest.main()
