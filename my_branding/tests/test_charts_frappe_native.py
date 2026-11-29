"""Charts keep Frappe 16.60's own colours and sizing (owner decision, 2026-11-23).

It supersedes the 2026-08-29 chart palette / mark restyle and the v219 (2026-10-21) 56 px bar cap.
my_branding ships no chart palette, wraps no chart constructor and styles no chart; the cards around
charts stay branded. Behaviour tests: tests/charts_frappe_native.test.cjs. Stdlib only, no frappe import.

Owner decision 2026-11-23 (second ruling): every site uses the frappe-ui chart style, existing sites
included: patch my_branding.patches.use_frappe_ui_charts sets use_classic_charts back to 0 after
Frappe's keep_existing_sites_on_classic_charts set it to 1 (database test: test_frappe_ui_charts_patch).
"""
import builtins
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # my_branding/ package dir
PUBLIC = ROOT / "public"


def _code(path):
	"""Source without block comments and whole-line // comments."""
	text = re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.S)
	return re.sub(r"(?m)^\s*//.*$", "", text)


class ChartsFollowFrappe(unittest.TestCase):
	def test_no_chart_palette_script_is_shipped_or_loaded(self):
		self.assertFalse((PUBLIC / "js" / "report-theme.js").exists())
		for name in ("hooks.py", "spa_brand.py"):
			self.assertNotIn("report-theme.js", (ROOT / name).read_text(encoding="utf-8"), name)

	def test_no_script_wraps_or_recolours_a_chart(self):
		pattern = re.compile(
			r"NexumCharts|frappe\.Chart\b|frappe\.ui\.chart\b|RealtimeChart|make_chart\b|calcXPositions"
			r"|spaceRatio|frappe-charts"
		)
		hits = [
			f"{p.relative_to(ROOT)}: {m.group(0)}"
			for p in sorted((PUBLIC / "js").glob("*.js"))
			for m in pattern.finditer(_code(p))
		]
		self.assertEqual(hits, [])

	def test_no_stylesheet_styles_a_chart(self):
		pattern = re.compile(
			r"\.chart-container|\.graph-svg-tip|\.frappe-ui-chart|rect\.bar|\.bar\.mini|\.pie-path"
			r"|\.line-graph-path|\.region-fill|\.dataset-|--chart-[\w-]+\s*:"
		)
		hits = [
			f"{p.relative_to(ROOT)}: {m.group(0)}"
			for p in sorted(PUBLIC.rglob("*.*css"))
			for m in pattern.finditer(_code(p))
		]
		self.assertEqual(hits, [])


PATCH_FILE = ROOT / "patches" / "use_frappe_ui_charts.py"


class _FakeFrappe:
	"""Records the writes the patch makes; nothing else is reachable from it."""

	def __init__(self, has_field=True):
		self.calls = []
		fake = self

		class Meta:
			def has_field(self, fieldname):
				return has_field and fieldname == "use_classic_charts"

		class DB:
			def set_single_value(self, *args):
				fake.calls.append(("set_single_value", *args))

			def set_default(self, *args):
				fake.calls.append(("set_default", *args))

		self.db = DB()
		self.get_meta = lambda doctype: Meta() if doctype == "System Settings" else None


def _run_patch(fake):
	"""Execute the patch with `import frappe` bound to `fake`, leaving sys.modules alone (this
	module also runs under bench, where the real frappe is loaded)."""

	def _import(name, *args, **kwargs):
		return fake if name == "frappe" else builtins.__import__(name, *args, **kwargs)

	namespace = {"__builtins__": {**vars(builtins), "__import__": _import}, "__name__": "patch"}
	exec(compile(PATCH_FILE.read_text(encoding="utf-8"), str(PATCH_FILE), "exec"), namespace)
	namespace["execute"]()


class FrappeUiChartsEverywhere(unittest.TestCase):
	def test_patch_runs_post_model_sync_once(self):
		section, found = None, []
		for line in (ROOT / "patches.txt").read_text(encoding="utf-8").splitlines():
			line = line.strip()
			if line.startswith("[") and line.endswith("]"):
				section = line
			elif line == "my_branding.patches.use_frappe_ui_charts":
				found.append(section)
		# post_model_sync: after frappe's own post_model_sync patch in the same migrate
		self.assertEqual(found, ["[post_model_sync]"])

	def test_patch_mirrors_frappes_classic_chart_writes_with_zero(self):
		# frappe.patches.v17_0.keep_existing_sites_on_classic_charts (v16.60.2) writes
		# set_single_value("System Settings", "use_classic_charts", 1) and
		# set_default("use_classic_charts", 1); this patch writes the same two with 0.
		want = [
			("set_single_value", "System Settings", "use_classic_charts", 0),
			("set_default", "use_classic_charts", 0),
		]
		for _ in range(2):  # idempotent: absolute writes, the same on every run
			fake = _FakeFrappe()
			_run_patch(fake)
			self.assertEqual(fake.calls, want)

	def test_patch_does_nothing_before_frappe_1660(self):
		fake = _FakeFrappe(has_field=False)
		_run_patch(fake)
		self.assertEqual(fake.calls, [])


if __name__ == "__main__":
	unittest.main()
