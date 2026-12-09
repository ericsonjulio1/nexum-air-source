import json
import re
from html import escape as html_escape

import frappe

from my_branding import brand_config

# The standalone frappe-ui SPAs (Frappe HR/CRM/Helpdesk/Drive/Insights/Builder/
# Gameplan/LMS) each serve their OWN full HTML document that does NOT extend
# Frappe's web.html, so `web_include_css` / brand.css never reaches them and
# everything inside reverts to the native Frappe look. We can't fix that from
# inside those apps without editing their source (un-maintainable across
# updates), so instead we post-process their rendered HTML in the after_request
# hook: inject a Nexum Air brand stylesheet + script, and rewrite the tab title
# and favicon. This touches ZERO app source, so it survives every app update.
#
#   name = the brand tab title + the wordmark text we paint in
#   old  = the native string ("Frappe X") to replace in title + body text
# Derived from brand_config (one source of truth): route -> {name, old}.
SPA_BRAND = brand_config.spa_brand()

# Bump when editing spa-brand.css / spa-brand.js (the SPA service worker + HTTP
# layer cache them aggressively).
_VER = "20261129-drawn"  # v232: hand-drawn launcher icons (dark swaps); before that the Teams rail logo + Apps menu Desk item.

_FAVICON = "/assets/my_branding/images/favicon.png?v=20261117-perf"
# Swap the href of any <link rel="icon"|"shortcut icon"> to the Nexum Air favicon.
_FAVICON_RE = re.compile(r'(<link\b[^>]*\brel="(?:shortcut )?icon"[^>]*\bhref=")[^"]*"', re.I)
_TITLE_RE = re.compile(r"<title>.*?</title>", re.I | re.S)
_MARKER = "nexum-spa-brand"
_DEMO_THEME_RESET = '<script>try{localStorage.setItem("theme","light")}catch(e){}</script>'


# Owner rule (2026-11-04): Nexum Air must not load remote telemetry. The frappe-ui
# telemetry plugin bundled into the SPAs does `await import(<pulse client url>)` on
# every load, before any enabled check. Remap that remote URL to an inert same-origin
# module with an import map placed as the FIRST child of <head> (import maps only
# affect module scripts that run after them). Needs no rebuild of any SPA.
PULSE_CLIENT_URL = "https://pulse.m.frappe.cloud/assets/pulse/js/pulse_client.js"
PULSE_NOOP_URL = "/assets/my_branding/js/nexum-pulse-noop.js?v=20261107"
_HEAD_OPEN_RE = re.compile(r"<head(?=[\s>])[^>]*>", re.I)
_IMPORTMAP_RE = re.compile(
	r"(<script\b[^>]*\btype=[\"']?importmap[\"']?[^>]*>)(.*?)(</script>)", re.I | re.S
)


def inject_pulse_guard(html):
	"""Return `html` with the Pulse client import map guaranteed (idempotent).

	- An existing import map already mapping PULSE_CLIENT_URL is left as is (CRM's
	  build-time one).
	- Else an existing parseable import map in <head> gets the entry merged in.
	- Else a new import map is inserted right after the opening <head> tag.
	"""
	head = _HEAD_OPEN_RE.search(html)
	if not head:
		return html
	end = html.find("</head>", head.end())
	scope = html[head.end(): end if end != -1 else len(html)]
	for m in _IMPORTMAP_RE.finditer(scope):
		if PULSE_CLIENT_URL in m.group(2):
			return html
	for m in _IMPORTMAP_RE.finditer(scope):
		try:
			data = json.loads(m.group(2))
			if not isinstance(data, dict) or not isinstance(data.get("imports", {}), dict):
				continue
		except ValueError:
			continue
		data.setdefault("imports", {})[PULSE_CLIENT_URL] = PULSE_NOOP_URL
		merged = m.group(1) + json.dumps(data, separators=(",", ":")) + m.group(3)
		a = head.end() + m.start()
		return html[:a] + merged + html[head.end() + m.end():]
	tag = '<script type="importmap">%s</script>' % json.dumps(
		{"imports": {PULSE_CLIENT_URL: PULSE_NOOP_URL}}, separators=(",", ":")
	)
	return html[: head.end()] + tag + html[head.end():]


# App-name <meta> tags (v236). The tab title alone is not the app's name everywhere:
# iOS "Add to Home Screen" names the icon from apple-mobile-web-app-title (crm 16.7 /
# helpdesk 16.3 / hrms ship "Frappe X" there), and link previews read og:/twitter: tags
# (drive renders og:title/twitter:title = "Frappe Drive"). Only <head> is touched.
#   _NAME_METAS  : the content IS the app's name -> set to the brand name.
#   _TITLE_METAS : the content may be a page/file title -> swap only the native "Frappe X".
# Every branded SPA gets an apple-mobile-web-app-title (gameplan/insights/drive ship none,
# so iOS would fall back to a manifest or page title we do not control).
# Not reachable here: the web-app manifests (name/short_name) are static files under
# /assets (nginx), never this after_request path.
_NAME_METAS = frozenset({"apple-mobile-web-app-title", "application-name", "og:site_name"})
_TITLE_METAS = frozenset({"og:title", "twitter:title"})
_META_RE = re.compile(r"<meta\b[^>]*>", re.I)
_META_KEY_RE = re.compile(r"""\b(?:name|property)\s*=\s*(["'])(.*?)\1""", re.I | re.S)
_META_CONTENT_RE = re.compile(r"""(\bcontent\s*=\s*)(["'])(.*?)\2""", re.I | re.S)


def rewrite_app_meta(html, cfg):
	"""Return `html` with the <head> app-name metas branded for `cfg` (idempotent)."""
	head = _HEAD_OPEN_RE.search(html)
	if not head:
		return html
	end = html.find("</head>", head.end())
	if end == -1:
		return html
	name = html_escape(cfg["name"], quote=True)
	old = cfg.get("old")
	seen = set()

	def sub(m):
		tag = m.group(0)
		key = _META_KEY_RE.search(tag)
		key = key.group(2).strip().lower() if key else ""
		seen.add(key)
		if key in _NAME_METAS:
			new = name
		elif key in _TITLE_METAS and old:
			new = None
		else:
			return tag

		def content(c):
			value = new if new is not None else c.group(3).replace(old, name)
			return c.group(1) + c.group(2) + value + c.group(2)

		return _META_CONTENT_RE.sub(content, tag, count=1)

	scope = _META_RE.sub(sub, html[head.end():end])
	if "apple-mobile-web-app-title" not in seen:
		scope += '<meta name="apple-mobile-web-app-title" content="%s">' % name
	return html[: head.end()] + scope + html[end:]


def _match(path):
	for prefix, cfg in SPA_BRAND.items():
		if path == prefix or path.startswith(prefix + "/"):
			return cfg
	return None


def inject_brand_assets(response, request):
	"""after_request hook — paint Nexum Air branding onto the standalone frappe-ui
	SPAs by rewriting their server-rendered HTML.

	Hardened: matches fast, bails on anything unexpected; any exception leaves the
	original response untouched (worst case the SPA looks native for that one
	request). It can never 500 a page load.
	"""
	try:
		path = getattr(request, "path", "") or ""
		cfg = _match(path)
		if not cfg:
			return
		if (getattr(response, "mimetype", "") or "") != "text/html":
			return

		html = response.get_data(as_text=True)
		if not html or _MARKER in html or "</head>" not in html:
			return

		try:
			html = inject_pulse_guard(html)
		except Exception:
			frappe.log_error(title="my_branding pulse guard failed", message=frappe.get_traceback())

		# tab title + favicon for the initial paint (spa-brand.js keeps the title
		# branded across client-side route changes)
		html = _TITLE_RE.sub("<title>%s</title>" % cfg["name"], html, count=1)
		html = _FAVICON_RE.sub(lambda m: m.group(1) + _FAVICON + '"', html)
		try:
			html = rewrite_app_meta(html, cfg)
		except Exception:
			frappe.log_error(title="my_branding spa app meta failed", message=frappe.get_traceback())

		# Per-app brand config for spa-brand.js (which wordmark to swap, etc.).
		theme, csrf = "Light", None
		if frappe.session.user != "Guest":
			theme = frappe.db.get_value("User", frappe.session.user, "desk_theme") or "Light"
			csrf = frappe.sessions.get_csrf_token()
		if frappe.conf.get("is_demo_site"):
			theme, csrf = "Light", None
		brand = json.dumps({"name": cfg["name"], "old": cfg["old"], "extra": cfg.get("extra") or [],
			"theme": theme, "theme_csrf": csrf})
		inject = (
			'<!-- %s -->'
			'<link rel="stylesheet" href="/assets/my_branding/css/spa-brand.css?v=%s">'
			"<script>window.__NEXUM_BRAND__=%s;</script>"
			'<link rel="stylesheet" href="/assets/my_branding/css/report-theme.css?v=20261129-noaccent">'
			'<script src="/assets/my_branding/js/suite-theme.js?v=20261016-audit215r2"></script>'
			'<script src="/assets/my_branding/js/spa-brand.js?v=%s"></script>'
		) % (_MARKER, _VER, brand, _VER)
		if frappe.conf.get("is_demo_site"):
			# the public demo must always show the branded LIGHT look: frappe-ui apps
			# (CRM/HR/Helpdesk/…) read `localStorage.theme`, so a visitor who once flipped
			# the in-app toggle (or a shared browser) would see a dark CRM next to the
			# light desk. Reset it before the app bundle reads it; real tenants keep
			# their own choice.
			inject = _DEMO_THEME_RESET + inject
		html = html.replace("</head>", inject + "</head>", 1)
		response.set_data(html)
	except Exception:
		frappe.log_error(
			title="my_branding spa_brand injection failed",
			message=frappe.get_traceback(),
		)
