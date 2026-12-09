"""Smoke-script variants (v236): scripts/smoke_profile.py picks full (hq) or core (other
tenants, the demo), and the smoke scripts no longer assert the retired Financial Overview.
Stdlib only, no Playwright, no frappe:
    python3 -B -m unittest my_branding.tests.test_smoke_profile -v     (from the repo root)
"""
import ast
import importlib.util
import py_compile
import tempfile
import unittest
from pathlib import Path

from my_branding import brand_config

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
_spec = importlib.util.spec_from_file_location("smoke_profile_under_test", SCRIPTS / "smoke_profile.py")
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)

CORE = ("frappe", "erpnext", "hrms", "crm", "payments", "print_designer", "eam", "my_branding")
INTERNAL = ("helpdesk", "insights", "drive", "gameplan", "telephony")


def boot(desktop_page="Apps", versions=CORE + INTERNAL, hidden=()):
	app_data = [{"app_name": a, "app_route": "" if a in hidden else "/" + a} for a in versions]
	return {"desktop_page": desktop_page, "versions": list(versions), "app_data": app_data}


HQ = boot()
DEMO = boot("Desktop Icons", CORE)  # v235 signed-in smoke: Desktop Icons launcher, no internal tools
TENANT_NO_CRM = boot("Desktop Icons", tuple(a for a in CORE if a != "crm"))


class TestRequested(unittest.TestCase):
	def test_default_is_auto(self):
		self.assertEqual(sp.requested({}, []), "auto")

	def test_env_and_flag(self):
		self.assertEqual(sp.requested({"SMOKE_PROFILE": "core"}, []), "core")
		self.assertEqual(sp.requested({"SMOKE_PROFILE": "FULL "}, []), "full")
		self.assertEqual(sp.requested({"SMOKE_PROFILE": "core"}, ["--profile=full"]), "full")
		self.assertEqual(sp.requested({}, ["--profile", "core"]), "core")
		self.assertEqual(sp.requested({"SMOKE_PROFILE": ""}, []), "auto")

	def test_unknown_value_stops(self):
		with self.assertRaises(SystemExit):
			sp.requested({"SMOKE_PROFILE": "demo"}, [])
		with self.assertRaises(SystemExit):
			sp.requested({}, ["--profile=hq"])


class TestDetect(unittest.TestCase):
	def test_hq_is_full(self):
		self.assertEqual(sp.detect(HQ), "full")

	def test_demo_and_tenants_are_core(self):
		self.assertEqual(sp.detect(DEMO), "core")
		self.assertEqual(sp.detect(TENANT_NO_CRM), "core")

	def test_desktop_icons_mode_is_core_even_with_every_tool(self):
		self.assertEqual(sp.detect(boot("Desktop Icons")), "core")

	def test_installed_but_hidden_tool_is_core(self):
		# core_focus: a tenant still carrying helpdesk has its app_route blanked by boot
		self.assertEqual(sp.detect(boot(hidden=("helpdesk",))), "core")
		self.assertNotIn("helpdesk", sp.available_apps(boot(hidden=("helpdesk",))))

	def test_one_missing_tool_is_core(self):
		for tool in sp.INTERNAL_TOOLS:
			self.assertEqual(sp.detect(boot(versions=tuple(a for a in CORE + INTERNAL if a != tool))), "core", tool)

	def test_empty_or_partial_boot_is_core(self):
		self.assertEqual(sp.detect({}), "core")
		self.assertEqual(sp.detect(None), "core")
		self.assertEqual(sp.detect({"desktop_page": "Apps"}), "core")

	def test_app_without_app_data_entry_counts_as_available(self):
		b = boot()
		b["app_data"] = [a for a in b["app_data"] if a["app_name"] != "insights"]
		self.assertEqual(sp.detect(b), "full")

	def test_resolve(self):
		self.assertEqual(sp.resolve("auto", HQ), "full")
		self.assertEqual(sp.resolve("auto", DEMO), "core")
		self.assertEqual(sp.resolve("core", HQ), "core")
		self.assertEqual(sp.resolve("full", DEMO), "full")


class TestPlans(unittest.TestCase):
	def test_full_visits_all_five_spas(self):
		self.assertEqual([r[1] for r in sp.spa_routes("full", HQ)], ["Helpdesk", "CRM", "Drive", "Insights", "Teams"])

	def test_core_visits_only_installed_core_spas(self):
		self.assertEqual(sp.spa_routes("core", DEMO), [("crm", "CRM", "crm")])
		self.assertEqual(sp.spa_routes("core", TENANT_NO_CRM), [])
		# forced core on hq never reaches an internal tool
		self.assertEqual([r[2] for r in sp.spa_routes("core", HQ)], ["crm"])

	def test_spa_routes_match_brand_config(self):
		for route, label, app in sp.SPA_ROUTES:
			self.assertEqual("/" + route.split("/")[0], brand_config.APPS[app]["route"], app)
			self.assertEqual(label, brand_config.display_name(app), app)

	def test_launcher_selectors(self):
		self.assertEqual(sp.LAUNCHER["full"], '.desktop-icon img[alt="ERP"]')
		self.assertIn(".desktop-icon", sp.LAUNCHER["core"])
		self.assertEqual(set(sp.LAUNCHER), set(sp.PROFILES))

	def test_announce(self):
		self.assertEqual(sp.announce("full", "auto", HQ), "PROFILE full (detected)")
		self.assertEqual(sp.announce("core", "auto", DEMO), "PROFILE core (detected)")
		line = sp.announce("full", "full", DEMO)
		self.assertIn("WARNING", line)
		for gap in ("Apps mode", "helpdesk", "drive", "insights", "gameplan"):
			self.assertIn(gap, line)

	def test_boot_probe_reads_the_three_boot_keys(self):
		for key in ("frappe.boot.desktop_page", "frappe.boot.versions", "frappe.boot.app_data"):
			self.assertIn(key, sp.BOOT_PROBE)


class TestScripts(unittest.TestCase):
	def read(self, name):
		return (SCRIPTS / name).read_text(encoding="utf-8")

	def test_scripts_compile(self):
		with tempfile.TemporaryDirectory() as tmp:
			for name in ("smoke_profile.py", "ux_contract_smoke.py", "apps_navigation_smoke.py", "suite_consistency_smoke.py"):
				py_compile.compile(str(SCRIPTS / name), cfile=str(Path(tmp) / (name + "c")), doraise=True)

	def test_variant_scripts_use_the_profile(self):
		for name in ("apps_navigation_smoke.py", "suite_consistency_smoke.py"):
			src = self.read(name)
			self.assertIn("import smoke_profile", src, name)
			self.assertIn("smoke_profile.requested(", src, name)
			self.assertIn("smoke_profile.resolve(", src, name)
			self.assertIn("smoke_profile.BOOT_PROBE", src, name)
			# the script dir is put on sys.path so runpy.run_path / any cwd finds the helper
			self.assertIn("sys.path.insert(0, str(Path(__file__).resolve().parent))", src, name)

	def test_no_spa_list_hard_coded_in_suite(self):
		src = self.read("suite_consistency_smoke.py")
		self.assertNotIn("('helpdesk','Helpdesk')", src)
		self.assertIn("smoke_profile.spa_routes(", src)

	def test_retired_financial_overview_is_not_expected_to_open(self):
		# owner ruling 2026-11-30: nothing may click into or wait for the retired page
		for name in ("ux_contract_smoke.py", "suite_consistency_smoke.py"):
			src = self.read(name)
			for needle in (".fo-tabs a", ".fo-cards section", "card.click()", "'financial-overview' && frappe.get_route()",
					'("financial-overview", "Financial Overview", "Accounts")'):
				self.assertNotIn(needle, src, (name, needle))
		ux = self.read("ux_contract_smoke.py")
		self.assertIn("contract 13", ux)
		self.assertIn('"maintenance-workbench", "Maintenance Workbench", "Maintenance"', ux)
		self.assertIn("| 13 |", self.read("UX-CONTRACT.md"))

	def test_cost_reports_match_between_scripts(self):
		def literal(src, name):
			for node in ast.walk(ast.parse(src)):
				if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
					return ast.literal_eval(node.value)
			return None
		suite = literal(self.read("suite_consistency_smoke.py"), "COST_REPORTS")
		ux = literal(self.read("ux_contract_smoke.py"), "cost_reports")
		self.assertEqual(len(suite), 6)
		self.assertEqual(suite, ux)


if __name__ == "__main__":
	unittest.main()
