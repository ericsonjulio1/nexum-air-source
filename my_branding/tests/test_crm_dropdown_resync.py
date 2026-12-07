"""DEMORESET-01b (v235): a migrate ends with CRM's standard dropdown rows normalised.

CRM's after_migrate sync appends a missing standard "help" item with parent_submenu NULL and only a
second sync sets "" (my_branding.crm_defaults, section 3). my_branding.crm_defaults
.resync_crm_dropdown_items is the second sync, in the same process. Needs crm; skipped without it.
Nothing here commits: each test rolls back.
Run via:  bench --site <site> run-tests --module my_branding.tests.test_crm_dropdown_resync
"""
import unittest

import frappe

from my_branding import crm_defaults

ITEM = "CRM Dropdown Item"


def _help_rows():
	return frappe.db.sql(
		f"SELECT name, parent_submenu FROM `tab{ITEM}` WHERE parent='FCRM Settings' AND name1='help'",
		as_dict=True,
	)


def _null_standard_rows():
	return frappe.db.sql(
		f"SELECT COUNT(*) FROM `tab{ITEM}` WHERE parent='FCRM Settings' AND is_standard=1 AND parent_submenu IS NULL"
	)[0][0]


def _rows():
	return frappe.db.sql(f"SELECT COUNT(*) FROM `tab{ITEM}` WHERE parent='FCRM Settings'")[0][0]


def _crm_sync():
	frappe.get_attr(crm_defaults.CRM_DROPDOWN_SYNC)()


@unittest.skipUnless("crm" in frappe.get_installed_apps(), "crm is not installed on this site")
class TestCrmDropdownResync(unittest.TestCase):
	def setUp(self):
		frappe.db.commit()  # start from the committed site state; every test rolls back to it
		self.addCleanup(frappe.db.rollback)
		_crm_sync()
		_crm_sync()
		self.rows = _rows()
		# the golden-DB situation: the standard "help" row does not exist yet
		frappe.db.delete(ITEM, {"parent": "FCRM Settings", "name1": "help"})

	def test_one_crm_sync_leaves_the_new_help_row_null(self):
		# the mechanism itself, on this frappe + crm: if this ever fails, the second sync is moot
		_crm_sync()
		(row,) = _help_rows()
		self.assertIsNone(row.parent_submenu)

	def test_crm_then_my_branding_ends_on_empty_string(self):
		_crm_sync()  # crm's own after_migrate
		self.assertTrue(crm_defaults.resync_crm_dropdown_items())
		(row,) = _help_rows()
		self.assertEqual(row.parent_submenu, "")
		self.assertEqual(_null_standard_rows(), 0)
		self.assertEqual(_rows(), self.rows)

	def test_my_branding_then_crm_ends_on_empty_string(self):
		# my_branding precedes crm in installed-app order on NexumAir sites
		self.assertTrue(crm_defaults.resync_crm_dropdown_items())
		_crm_sync()
		(row,) = _help_rows()
		self.assertEqual(row.parent_submenu, "")
		self.assertEqual(_null_standard_rows(), 0)

	def test_idempotent_once_normalised(self):
		_crm_sync()
		crm_defaults.resync_crm_dropdown_items()
		before = _help_rows()
		crm_defaults.resync_crm_dropdown_items()
		self.assertEqual(_help_rows(), before)
		self.assertEqual(_rows(), self.rows)
