"""spa_brand rewrites the app-name <meta> tags of every branded SPA (v236). No bench needed:
    python3 -B -m unittest my_branding.tests.test_spa_app_meta -v     (from the repo root)

Since v233 /crm served <meta name="apple-mobile-web-app-title" content="Frappe CRM">: spa_brand
rewrote only <title>, so "Add to Home Screen" on an iPhone named the icon "Frappe CRM". The heads
below are excerpts of the upstream templates the image serves (crm 16.7.0 frontend/index.html,
helpdesk 16.3.0 desk/index.html, hrms 16.60.2 frontend/index.html, drive 0.4.5 frontend/index.html
rendered by drive/www/drive.py with title "Frappe Drive", gameplan 0.1.52 frontend/index.html,
insights 3.51.0 frontend/index.html).
"""
import re
import sys
import types
import unittest

if "frappe" not in sys.modules:
	try:
		import frappe  # noqa: F401
	except ImportError:
		stub = types.ModuleType("frappe")
		stub.conf = {}
		stub.session = types.SimpleNamespace(user="Guest")
		stub.log_error = lambda **kw: None
		stub.get_traceback = lambda: ""
		sys.modules["frappe"] = stub

from my_branding import brand_config, spa_brand  # noqa: E402
from my_branding.tests.test_spa_pulse_guard import run_hook  # noqa: E402

CRM = (
	'<!doctype html>\n<html class="h-full" lang="en">\n  <head>\n'
	'    <meta charset="UTF-8" />\n'
	'    <meta\n      name="viewport"\n      content="width=device-width, initial-scale=1.0"\n    />\n'
	'    <title>Frappe CRM</title>\n'
	'    <meta name="mobile-web-app-capable" content="yes" />\n'
	'    <meta name="apple-mobile-web-app-title" content="Frappe CRM" />\n'
	'    <meta name="apple-mobile-web-app-status-bar-style" content="white" />\n'
	'    <link rel="apple-touch-icon" href="/assets/crm/manifest/apple-icon-180.png" />\n'
	'  </head>\n  <body><div id="app"></div><p>Frappe CRM</p></body>\n</html>'
)
HELPDESK = (
	'<!DOCTYPE html>\n<html lang="en" dir="ltr">\n  <head>\n    <meta charset="UTF-8" />\n'
	'    <title>Helpdesk</title>\n    <meta name="mobile-web-app-capable" content="yes" />\n'
	'    <meta name="apple-mobile-web-app-capable" content="yes" />\n'
	'    <meta name="apple-mobile-web-app-title" content="Frappe Helpdesk" />\n'
	'  </head>\n  <body></body>\n</html>'
)
HRMS = (
	'<!DOCTYPE html>\n<html lang="en">\n\t<head>\n\t\t<meta charset="UTF-8" />\n\t\t<title>Frappe HR</title>\n'
	'\t\t<meta name="apple-mobile-web-app-capable" content="yes" />\n'
	'\t\t<meta name="apple-mobile-web-app-title" content="Frappe HR" />\n\t</head>\n\t<body></body>\n</html>'
)
DRIVE = (
	'<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="UTF-8" />\n'
	'    <title>Frappe Drive</title>\n'
	'    <meta\n      property="og:type"\n      content="website"\n    />\n'
	'    <meta\n      property="og:title"\n      content="Frappe Drive"\n    />\n'
	'    <meta\n      property="og:description"\n      content="Visit Drive online."\n    />\n'
	'    <meta\n      name="twitter:title"\n      content="Frappe Drive"\n    />\n'
	'  </head>\n  <body></body>\n</html>'
)
GAMEPLAN = (
	'<!doctype html>\n<html class="h-full" lang="en">\n  <head>\n    <meta charset="UTF-8" />\n'
	'    <title>Gameplan</title>\n'
	'    <link rel="manifest" href="/assets/gameplan/manifest/site.webmanifest" />\n'
	'    <meta name="apple-mobile-web-app-capable" content="yes" />\n'
	'  </head>\n  <body class="h-full bg-surface-base"></body>\n</html>'
)
INSIGHTS = (
	'<!DOCTYPE html>\n<html lang="en">\n\t<head>\n\t\t<meta charset="UTF-8" />\n'
	'\t\t<link rel="icon" href="/favicon.png" />\n\t\t<title>Frappe Insights</title>\n\t</head>\n\t<body></body>\n</html>'
)


def metas(html, key):
	"""content values of every <meta name|property=key> in html."""
	out = []
	for tag in re.findall(r"<meta\b[^>]*>", html, re.I):
		k = re.search(r"""\b(?:name|property)\s*=\s*["']([^"']*)["']""", tag, re.I)
		if k and k.group(1).lower() == key:
			out.append(re.search(r"""\bcontent\s*=\s*(["'])(.*?)\1""", tag, re.I | re.S).group(2))
	return out


def name(app):
	return brand_config.branded_name(app)


class TestAppNameMeta(unittest.TestCase):
	def test_crm_home_screen_name(self):
		out = run_hook("/crm", CRM)
		self.assertEqual(metas(out, "apple-mobile-web-app-title"), ["Nexum Air CRM"])
		self.assertNotIn('content="Frappe CRM"', out)
		self.assertIn("<title>Nexum Air CRM</title>", out)
		# body text is spa-brand.js's job (it skips user text); the server leaves the body alone
		self.assertIn("<p>Frappe CRM</p>", out)
		# untouched neighbours
		self.assertEqual(metas(out, "apple-mobile-web-app-status-bar-style"), ["white"])
		self.assertEqual(metas(out, "mobile-web-app-capable"), ["yes"])
		self.assertIn('href="/assets/crm/manifest/apple-icon-180.png"', out)

	def test_every_spa_template(self):
		for route, page, app in (("/crm", CRM, "crm"), ("/helpdesk", HELPDESK, "helpdesk"),
				("/hrms", HRMS, "hrms"), ("/drive", DRIVE, "drive"), ("/g", GAMEPLAN, "gameplan"),
				("/insights", INSIGHTS, "insights")):
			out = run_hook(route + "/x", page)
			self.assertEqual(metas(out, "apple-mobile-web-app-title"), [name(app)], route)
			# the native name is gone from the served head (the brand config script names it on purpose)
			self.assertNotIn("Frappe", out.split("<!-- nexum-spa-brand -->")[0], route)
			self.assertIn("nexum-spa-brand", out, route)

	def test_names_follow_brand_config(self):
		self.assertEqual(name("crm"), "Nexum Air CRM")
		self.assertEqual(name("gameplan"), "Nexum Air Teams")
		self.assertEqual(name("helpdesk"), "Nexum Air Helpdesk")

	def test_missing_home_screen_meta_is_added_once(self):
		out = run_hook("/g/home", GAMEPLAN)
		self.assertEqual(metas(out, "apple-mobile-web-app-title"), ["Nexum Air Teams"])
		self.assertEqual(metas(out, "apple-mobile-web-app-capable"), ["yes"])
		self.assertEqual(run_hook("/g/home", out), out)

	def test_share_card_titles_swap_only_the_native_name(self):
		out = run_hook("/drive", DRIVE)
		self.assertEqual(metas(out, "og:title"), ["Nexum Air Drive"])
		self.assertEqual(metas(out, "twitter:title"), ["Nexum Air Drive"])
		self.assertEqual(metas(out, "og:description"), ["Visit Drive online."])
		self.assertEqual(metas(out, "og:type"), ["website"])
		# a shared file keeps its own title in the share card
		shared = DRIVE.replace('content="Frappe Drive"', 'content="Q3 budget.xlsx"')
		out = run_hook("/drive/d/abc", shared)
		self.assertEqual(metas(out, "og:title"), ["Q3 budget.xlsx"])

	def test_application_name_and_site_name(self):
		page = CRM.replace("</head>", '<meta name="application-name" content="Frappe CRM">'
			"<meta property='og:site_name' content='Frappe CRM'></head>")
		out = run_hook("/crm", page)
		self.assertEqual(metas(out, "application-name"), ["Nexum Air CRM"])
		self.assertEqual(metas(out, "og:site_name"), ["Nexum Air CRM"])

	def test_body_metas_untouched(self):
		page = CRM.replace("<body>", '<body><meta name="apple-mobile-web-app-title" content="Frappe CRM">')
		out = run_hook("/crm", page)
		self.assertIn('<body><meta name="apple-mobile-web-app-title" content="Frappe CRM">', out)

	def test_rewrite_meta_direct(self):
		cfg = {"name": "Nexum Air CRM", "old": "Frappe CRM"}
		once = spa_brand.rewrite_app_meta(CRM, cfg)
		self.assertEqual(spa_brand.rewrite_app_meta(once, cfg), once)
		self.assertEqual(spa_brand.rewrite_app_meta("<html><body>x</body></html>", cfg), "<html><body>x</body></html>")
		# a name with markup characters is escaped, never injected raw
		odd = spa_brand.rewrite_app_meta(CRM, {"name": 'A"&<B', "old": "Frappe CRM"})
		self.assertIn('content="A&quot;&amp;&lt;B"', odd)

	def test_hook_failure_in_meta_keeps_the_rest(self):
		orig = spa_brand.rewrite_app_meta
		try:
			def boom(html, cfg):
				raise ValueError("x")
			spa_brand.rewrite_app_meta = boom
			out = run_hook("/crm", CRM)
		finally:
			spa_brand.rewrite_app_meta = orig
		self.assertIn("<title>Nexum Air CRM</title>", out)
		self.assertIn("nexum-spa-brand", out)


if __name__ == "__main__":
	unittest.main()
