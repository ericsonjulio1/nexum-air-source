"""DEMORESET-01b (v235): resync_crm_dropdown_items is guarded. Pure python, a fake frappe module.

    python3 -m unittest my_branding.tests.test_crm_dropdown_resync_guard     (from the repo root)
"""
import importlib.util
import os
import sys
import types
import unittest
from unittest.mock import patch

PATH = os.path.join(os.path.dirname(__file__), "..", "crm_defaults.py")


class FakeDb:
	def __init__(self, doctype_exists=True):
		self.doctype_exists, self.calls = doctype_exists, []

	def exists(self, doctype, name):
		return self.doctype_exists and (doctype, name) == ("DocType", "FCRM Settings")

	def savepoint(self, name):
		self.calls.append(("savepoint", name))

	def rollback(self, save_point=None):
		self.calls.append(("rollback", save_point))


def fake_frappe(apps=("frappe", "crm"), sync=None, demo=False, doctype_exists=True):
	frappe = types.ModuleType("frappe")
	frappe.db = FakeDb(doctype_exists)
	frappe.conf = {"is_demo_site": 1} if demo else {}
	frappe.errors, frappe.synced = [], []
	frappe.get_installed_apps = lambda: list(apps)
	frappe.get_traceback = lambda: "Traceback: synthetic"
	frappe.log_error = lambda title=None, message=None: frappe.errors.append(title)

	def get_attr(path):
		assert path == "crm.fcrm.doctype.fcrm_settings.fcrm_settings.after_migrate", path
		return sync or (lambda: frappe.synced.append(1))

	frappe.get_attr = get_attr
	return frappe


def load(frappe):
	with patch.dict(sys.modules, {"frappe": frappe}):
		spec = importlib.util.spec_from_file_location("nx_crm_defaults_under_test", PATH)
		mod = importlib.util.module_from_spec(spec)
		spec.loader.exec_module(mod)
	return mod


class TestResyncGuard(unittest.TestCase):
	def test_runs_crm_sync_once_inside_a_savepoint(self):
		f = fake_frappe()
		self.assertTrue(load(f).resync_crm_dropdown_items())
		self.assertEqual(f.synced, [1])
		self.assertEqual(f.db.calls, [("savepoint", "nx_crm_dropdown_resync")])
		self.assertEqual(f.errors, [])

	def test_no_crm_or_no_settings_doctype_is_a_no_op(self):
		for f in (fake_frappe(apps=("frappe", "erpnext")), fake_frappe(doctype_exists=False)):
			self.assertFalse(load(f).resync_crm_dropdown_items())
			self.assertEqual((f.synced, f.db.calls, f.errors), ([], [], []))

	def test_a_failing_sync_never_fails_migrate_and_is_rolled_back_and_logged(self):
		def boom():
			raise RuntimeError("synthetic validation error")
		for demo, title in ((True, "reconcile_demo_crm_dropdown failed"),
							(False, "my_branding resync_crm_dropdown_items failed")):
			f = fake_frappe(sync=boom, demo=demo)
			self.assertFalse(load(f).resync_crm_dropdown_items())
			self.assertEqual(f.db.calls, [("savepoint", "nx_crm_dropdown_resync"), ("rollback", "nx_crm_dropdown_resync")])
			self.assertEqual(f.errors, [title])

	def test_demo_failure_title_is_one_the_watchdog_reports(self):
		# nexum-watchdog.py check 11 reads Error Log rows whose method (the title) is LIKE 'reconcile_demo%'
		self.assertTrue("reconcile_demo_crm_dropdown failed".startswith("reconcile_demo"))

	def test_registered_once_as_an_after_migrate_hook(self):
		import ast
		tree = ast.parse(open(os.path.join(os.path.dirname(__file__), "..", "hooks.py")).read())
		hooks = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
					 and getattr(n.targets[0], "id", None) == "after_migrate")
		self.assertEqual(hooks.count("my_branding.crm_defaults.resync_crm_dropdown_items"), 1)


if __name__ == "__main__":
	unittest.main()
