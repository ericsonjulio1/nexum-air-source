"""v238: an owner-type user lands on Home from creation (the ensure_owner_landing gap). Pure python, a fake frappe module.

provision-tenant.sh inserts the customer's admin user after the tenant's only provisioning migrate, so
my_branding.branding.ensure_owner_landing (after_migrate) used to set their default_workspace only at
the next release migrate (a tenant, v237 stage: tabUser default_workspace NULL -> Home).
my_branding.owner_landing.land_new_owner applies the same rule in the User before_save hook.

    python3 -m unittest my_branding.tests.test_owner_landing_at_creation     (from the repo root)
"""
import ast
import importlib.util
import os
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = os.path.dirname(__file__)
PATH = os.path.join(HERE, "..", "owner_landing.py")
HOOKS = os.path.join(HERE, "..", "hooks.py")
PROVISION = os.path.join(HERE, "..", "..", "saas", "provision-tenant.sh")


class Row(dict):
	__getattr__ = dict.get


class FakeUser:
	"""The bits of a frappe User document the hook reads."""

	def __init__(self, name, roles=(), enabled=1, user_type="System User", default_workspace=None, new=True, before_roles=None):
		self.name = name
		self._d = {"enabled": enabled, "user_type": user_type, "default_workspace": default_workspace,
			"roles": [Row(role=r) for r in roles]}
		self._new = new
		self._before = None if before_roles is None else FakeUser(name, before_roles, new=False)

	def get(self, key, default=None):
		return self._d.get(key, default)

	def __getattr__(self, key):
		if key.startswith("_"):
			raise AttributeError(key)
		return self._d.get(key)

	def __setattr__(self, key, value):
		if key in ("name",) or key.startswith("_"):
			object.__setattr__(self, key, value)
		else:
			self._d[key] = value

	def is_new(self):
		return self._new

	def get_doc_before_save(self):
		return self._before


class FakeCache:
	def __init__(self):
		self.hdels = []

	def hdel(self, key, field):
		self.hdels.append((key, field))


def fake_frappe(workspaces=("Home",), exists_raises=False):
	frappe = types.ModuleType("frappe")
	frappe.errors = []

	def exists(doctype, name):
		if exists_raises:
			raise RuntimeError("db down")
		return doctype == "Workspace" and name in workspaces

	frappe.db = types.SimpleNamespace(exists=exists)
	frappe.cache = FakeCache()
	frappe.log_error = lambda title=None, message=None: frappe.errors.append(title)
	frappe.get_traceback = lambda: "tb"
	return frappe


def load(frappe):
	with patch.dict(sys.modules, {"frappe": frappe}):
		spec = importlib.util.spec_from_file_location("nx_owner_landing_under_test", PATH)
		mod = importlib.util.module_from_spec(spec)
		spec.loader.exec_module(mod)
	return mod


def run(user, **kw):
	frappe = fake_frappe(**kw)
	mod = load(frappe)
	mod.land_new_owner(user, "before_save")
	return frappe


class TestLandNewOwner(unittest.TestCase):
	def test_provisioned_admin_lands_on_home_at_insert(self):
		# provision-tenant.sh [4/6]: frappe.client.insert User with System Manager + the core roles
		u = FakeUser("owner@acme.com", ["System Manager", "Accounts Manager", "Sales User"])
		frappe = run(u)
		self.assertEqual(u.default_workspace, "Home")
		self.assertEqual(frappe.cache.hdels, [("home_page", "owner@acme.com")])
		self.assertEqual(frappe.errors, [])

	def test_a_chosen_workspace_is_never_overridden(self):
		u = FakeUser("owner@acme.com", ["System Manager"], default_workspace="Selling")
		frappe = run(u)
		self.assertEqual(u.default_workspace, "Selling")
		self.assertEqual(frappe.cache.hdels, [])

	def test_non_owner_users_are_left_alone(self):
		for u in (
			FakeUser("clerk@acme.com", ["Sales User", "Accounts User"]),  # no System Manager
			FakeUser("off@acme.com", ["System Manager"], enabled=0),  # disabled
			FakeUser("portal@acme.com", ["System Manager"], user_type="Website User"),
			FakeUser("Administrator", ["System Manager"]),
			FakeUser("Guest", ["Guest"]),
		):
			run(u)
			self.assertIsNone(u.default_workspace, u.name)

	def test_gaining_system_manager_later_lands_on_home(self):
		# desk User form: saved first without roles, System Manager ticked on a later save
		u = FakeUser("staff@acme.com", ["System Manager", "Sales User"], new=False, before_roles=["Sales User"])
		run(u)
		self.assertEqual(u.default_workspace, "Home")

	def test_an_existing_owner_saved_again_is_unchanged(self):
		# e.g. crm add_insights_roles (user.add_roles -> save) or a profile edit: they were
		# already a System Manager, so their (empty) choice stays with the after_migrate reconciler
		u = FakeUser("owner@acme.com", ["System Manager", "Insights Admin"], new=False, before_roles=["System Manager"])
		frappe = run(u)
		self.assertIsNone(u.default_workspace)
		self.assertEqual(frappe.cache.hdels, [])

	def test_no_home_workspace_no_write(self):
		u = FakeUser("owner@acme.com", ["System Manager"])
		run(u, workspaces=())
		self.assertIsNone(u.default_workspace)

	def test_a_failure_never_blocks_the_save(self):
		u = FakeUser("owner@acme.com", ["System Manager"])
		frappe = run(u, exists_raises=True)
		self.assertIsNone(u.default_workspace)
		self.assertEqual(frappe.errors, ["my_branding land_new_owner failed"])

	def test_same_rule_as_the_after_migrate_reconciler(self):
		# branding.ensure_owner_landing touches: System Manager, enabled, System User, empty
		# default_workspace, not Administrator/Guest, Workspace "Home" exists -> "Home".
		src = Path(os.path.join(HERE, "..", "branding.py")).read_text(encoding="utf-8")
		body = src[src.index("def ensure_owner_landing"):src.index("def ensure_gameplan_tile_label")]
		for needle in ('"System Manager"', '("Administrator", "Guest")', "row.enabled", 'row.user_type != "System User"',
				"row.default_workspace", '"default_workspace", "Home"', 'frappe.db.exists("Workspace", "Home")'):
			self.assertIn(needle, body)
		mod = load(fake_frappe())
		self.assertEqual((mod.OWNER_ROLE, mod.OWNER_WORKSPACE), ("System Manager", "Home"))
		self.assertEqual(mod.SKIP_USERS, ("Administrator", "Guest"))


class TestWiring(unittest.TestCase):
	def hooks_doc_events(self):
		tree = ast.parse(Path(HOOKS).read_text(encoding="utf-8"))
		for node in tree.body:
			if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "doc_events":
				return ast.literal_eval(node.value)
		self.fail("doc_events not found")

	def test_user_before_save_hook(self):
		ev = self.hooks_doc_events()
		self.assertEqual(ev["User"], {"before_save": "my_branding.owner_landing.land_new_owner"})

	def test_after_migrate_reconciler_still_wired(self):
		src = Path(HOOKS).read_text(encoding="utf-8")
		self.assertIn('"my_branding.branding.ensure_owner_landing"', src)

	def test_provisioning_creates_the_admin_after_its_migrate(self):
		# the gap this closes: [2/6] migrate runs before [4/6] inserts the customer admin
		sh = Path(PROVISION).read_text(encoding="utf-8")
		self.assertLess(sh.index('--site "$SITE" migrate'), sh.index('"doctype\\":\\"User\\"'))


if __name__ == "__main__":
	unittest.main()
