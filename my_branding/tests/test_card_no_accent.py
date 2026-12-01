"""No accent stripe on top of KPI / number cards anywhere in Nexum Air (owner ruling, 2026-11-29).

Owner: "remove these accent on top of the cards across the entire Nexum Air ... in all of the modules".
The stripe was report-theme.css's `border-top: 3px solid var(--nx-report-accent)` on desk number cards
(.widget.number-widget-box) and on the SPA KPI cards the release toolkit's CRM / Helpdesk overlays mark
`nx-report-kpi`. report-theme.css is the only stylesheet that styles those cards; the accent colour token
stays (EAM's Financial Overview charts read it). Stdlib only, no frappe import.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # my_branding/ package dir
CSS = ROOT / "public" / "css"
CARDS = re.compile(r"number-widget-box|nx-report-kpi")


def _rules(text):
	text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
	return re.findall(r"([^{}]+)\{([^{}]*)\}", text)


class NoCardAccent(unittest.TestCase):
	def test_no_stylesheet_gives_a_kpi_or_number_card_a_top_stripe(self):
		hits = []
		for path in sorted(CSS.glob("*.css")):
			for selector, body in _rules(path.read_text(encoding="utf-8")):
				if CARDS.search(selector) and re.search(r"border-top(-width|-color|-style)?\s*:", body):
					hits.append(f"{path.name}: {selector.strip()[:80]}")
		self.assertEqual(hits, [])

	def test_cards_keep_one_uniform_border(self):
		rules = _rules((CSS / "report-theme.css").read_text(encoding="utf-8"))
		bodies = [body for selector, body in rules if ".widget.number-widget-box" in selector]
		self.assertTrue(any("border: 1px solid var(--nx-report-border)" in body for body in bodies))

	def test_the_accent_token_survives_for_charts(self):
		self.assertIn("--nx-report-accent:", (CSS / "report-theme.css").read_text(encoding="utf-8"))

	def test_report_theme_is_served_with_the_new_cache_token(self):
		for name in ("hooks.py", "spa_brand.py"):
			text = (ROOT / name).read_text(encoding="utf-8")
			self.assertIn("report-theme.css?v=20261129-noaccent", text, name)
			self.assertNotIn("report-theme.css?v=20261123-frappe1660", text, name)


if __name__ == "__main__":
	unittest.main()
