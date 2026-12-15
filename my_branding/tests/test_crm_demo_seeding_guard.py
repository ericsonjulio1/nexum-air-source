"""R-CRM-1 (v237): CRM never seeds demo data on a site that gets crm late. Pure python, a fake frappe module.

CRM 16.8 seeds @example.com demo users, leads and deals the first time a System Manager opens /crm
while CRM setup is unfinished, unless crm_demo_data_created or crm_demo_data_discarded is set
(crm.demo.api.queue_demo_data). my_branding.crm_defaults.ensure_no_demo_seeding stores the
no-demo-data value wherever neither is set, and never changes a value that is.

    python3 -m unittest my_branding.tests.test_crm_demo_seeding_guard     (from the repo root)
"""
import ast
import importlib.util
import os
import sys
import types
import unittest
from unittest.mock import patch

HERE = os.path.dirname(__file__)
PATH = os.path.join(HERE, "..", "crm_defaults.py")
HOOKS = os.path.join(HERE, "..", "hooks.py")

STATE, DISCARDED, LEADS = "crm_demo_data_created", "crm_demo_data_discarded", "crm_demo_leads"


class FakeDb:
	"""tabDefaultValue rows of parent __default (the committed values) + a defaults cache that can lag."""

	def __init__(self, rows=None, cache=None, has_digest=True):
		self.rows = dict(rows or {})
		self.cache = dict(self.rows if cache is None else cache)
		self.has_digest = has_digest
		self.writes = []

	def get_value(self, doctype, filters, fieldname):
		assert doctype == "DefaultValue" and fieldname == "defvalue", (doctype, fieldname)
		assert filters.get("parent") == "__default", filters
		return self.rows.get(filters["defkey"])

	def get_default(self, key):
		return self.cache.get(key)

	def set_default(self, key, value):
		self.writes.append((key, value))
		if value is None:
			self.rows.pop(key, None)
		else:
			self.rows[key] = value
		self.cache = dict(self.rows)

	def exists(self, doctype, name):
		return self.has_digest and (doctype, name) == ("DocType", "FCRM Settings")

	def set_single_value(self, doctype, field, value):
		self.writes.append((doctype, field, value))


def fake_frappe(apps=("frappe", "crm", "my_branding"), **db):
	frappe = types.ModuleType("frappe")
	frappe.db = FakeDb(**db)
	frappe.conf = {}
	frappe.get_installed_apps = lambda: list(apps)
	frappe.get_meta = lambda doctype: types.SimpleNamespace(has_field=lambda f: f == "enable_morning_digest")
	return frappe


def load(frappe):
	with patch.dict(sys.modules, {"frappe": frappe}):
		spec = importlib.util.spec_from_file_location("nx_crm_defaults_demo_guard_under_test", PATH)
		mod = importlib.util.module_from_spec(spec)
		spec.loader.exec_module(mod)
	return mod


def crm_would_seed(db):
	"""crm 16.8.0 crm/demo/api.py queue_demo_data: `if get_default(STATE) or get_default(DISCARDED): return`."""
	return not (db.get_default(STATE) or db.get_default(DISCARDED))


class TestDemoSeedingGuard(unittest.TestCase):
	def test_a_late_crm_site_is_guarded_on_the_next_migrate(self):
		f = fake_frappe()
		self.assertTrue(crm_would_seed(f.db), "precondition: CRM 16.8 would seed this site")
		self.assertTrue(load(f).ensure_no_demo_seeding())
		self.assertEqual(f.db.rows, {STATE: "0"})
		self.assertFalse(crm_would_seed(f.db))

	def test_crm_installed_after_my_branding_is_guarded_at_install(self):
		f = fake_frappe()
		load(f).after_app_install("crm")
		self.assertIn((STATE, "0"), f.db.writes)
		self.assertIn(("FCRM Settings", "enable_morning_digest", 0), f.db.writes)  # D1 still runs
		self.assertFalse(crm_would_seed(f.db))

	def test_my_branding_installed_after_crm_is_guarded_at_install(self):
		f = fake_frappe()
		load(f).after_install()
		self.assertEqual(f.db.rows, {STATE: "0"})

	def test_other_apps_and_sites_without_crm_are_left_alone(self):
		f = fake_frappe()
		load(f).after_app_install("helpdesk")
		self.assertEqual(f.db.writes, [])
		for hook in ("ensure_no_demo_seeding", "after_install"):
			f = fake_frappe(apps=("frappe", "erpnext", "my_branding"), has_digest=False)
			getattr(load(f), hook)()
			self.assertEqual(f.db.writes, [], hook)

	def test_a_set_key_is_never_changed(self):
		for rows in ({STATE: "1", LEADS: '["CRM-LEAD-2026-00001"]'},  # real demo data (a demo site)
					 {STATE: "0"},  # setup_guard / v232 patch
					 {DISCARDED: "1"},  # the admin replaced demo data with an import
					 {STATE: "1"}):  # flagged without leads: the v232 patch's job, not this one
			f = fake_frappe(rows=rows)
			self.assertFalse(load(f).ensure_no_demo_seeding(), rows)
			self.assertEqual((f.db.writes, f.db.rows), ([], rows))

	def test_a_stale_defaults_cache_never_overwrites_real_demo_data(self):
		f = fake_frappe(rows={STATE: "1", LEADS: "[]"}, cache={})
		self.assertFalse(load(f).ensure_no_demo_seeding())
		self.assertEqual(f.db.writes, [])

	def test_idempotent(self):
		f = fake_frappe()
		mod = load(f)
		self.assertTrue(mod.ensure_no_demo_seeding())
		self.assertFalse(mod.ensure_no_demo_seeding())
		mod.after_app_install("crm")
		self.assertEqual([w for w in f.db.writes if w[0] == STATE], [(STATE, "0")])

	def test_key_names_and_value(self):
		mod = load(fake_frappe())
		self.assertEqual((mod.DEMO_STATE_KEY, mod.DEMO_DISCARDED_KEY, mod.NO_DEMO_DATA), (STATE, DISCARDED, "0"))
		self.assertTrue(mod.NO_DEMO_DATA, "CRM tests the key for truth: the value must be a non-empty string")
		self.assertNotEqual(mod.NO_DEMO_DATA, "1", "'1' tells CRM's page the site holds sample data")

	def test_registered_hooks(self):
		tree = ast.parse(open(HOOKS).read())
		hooks = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body
				 if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None)
				 in ("after_migrate", "after_install", "after_app_install")}
		self.assertEqual(hooks["after_migrate"].count("my_branding.crm_defaults.ensure_no_demo_seeding"), 1)
		self.assertIn("my_branding.crm_defaults.after_install", hooks["after_install"])
		self.assertIn("my_branding.crm_defaults.after_app_install", hooks["after_app_install"])


if __name__ == "__main__":
	unittest.main()
