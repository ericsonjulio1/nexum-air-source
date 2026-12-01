import frappe

from my_branding.brand_config import app_titles

# Master white-label name map: app name -> the brand display name. Derived from
# brand_config (one source of truth). Used for:
#   - the /apps switcher + navbar app dropdown  (get_apps override, below)
#   - the desk sidebar header / app-launcher group heading  (boot.boot_session)
# The in-app SPA wordmarks/titles are handled separately (spa_brand), and the
# desk launcher TILE labels via Translation overrides (branding.TRANSLATIONS).
#
# We override get_apps rather than Translation-ing the titles, because several of
# them are bare common words ("Drive", "Builder", "Learning", "ERPNext", "CRM")
# that appear all over the UI — a global Translation would corrupt unrelated text.
# Overriding get_apps scopes the rename to exactly the apps screen.
APP_TITLES = app_titles()

# Per-app teal launcher icons (Nexum Air squircles in public/images/icons/). The
# frappe-ui SPA app-switcher (the in-app "Apps" dropdown) renders each app's
# `logo` from get_apps DIRECTLY and never loads brand.css — so the CSS icon-swaps
# don't reach it. Rewriting `logo` here rebrands those icons at the source, which
# also covers the /apps switcher + navbar dropdown.
ICON = "/assets/my_branding/images/icons/%s?v=c1"
# v232: the eight launcher apps are redrawn by hand (owner pick, Option A), so their
# files carry the next svg token. brand.css / spa-brand.css swap in the -dark.svg
# variant under [data-theme="dark"].
DRAWN_ICON = "/assets/my_branding/images/icons/%s?v=c2"
APP_LOGOS = {
	"erpnext": DRAWN_ICON % "erp_app.svg",
	"hrms": DRAWN_ICON % "hrms_app.svg",
	"crm": DRAWN_ICON % "crm_app2.svg",
	"gameplan": DRAWN_ICON % "gameplan_app2.svg",
	"builder": ICON % "builder_app.svg",
	"helpdesk": DRAWN_ICON % "helpdesk_app.svg",
	"lms": ICON % "lms_app2.svg",
	"drive": DRAWN_ICON % "drive_app.svg",
	"slides": ICON % "slides_app.svg",
	"insights": DRAWN_ICON % "insights_app.svg",
	"lending": ICON % "lending_app.svg",
}
# Automatic on-brand fallback: ANY app without a hand-made icon above gets this
# generic Nexum Air slate squircle, so a newly-adopted Frappe app never shows its
# raw Frappe-coloured logo in the apps screen. Add the app to APP_LOGOS later to
# give it a bespoke glyph.
DEFAULT_LOGO = ICON % "_default_app.svg"


def can_access_insights():
	"""True only if the CURRENT user can actually open the Insights SPA.

	Insights ships no `add_to_apps_screen` hook, so it bypasses get_apps'/boot's
	normal permission filtering and we add its tile by hand — but its own
	`get_user_info` 403s for anyone WITHOUT an Insights role (System Manager alone
	is NOT enough), and the SPA renders a blank page on that 403. So a user without
	the role must not be shown the tile at all. Administrator implicitly holds every
	role. Hardened: on any error hide the tile (a missing tile beats a dead link)."""
	try:
		return any(r.startswith("Insights") for r in frappe.get_roles())
	except Exception:
		return False


@frappe.whitelist()
def get_apps():
	"""override_whitelisted_methods for frappe.apps.get_apps — relabel the apps
	screen to the Nexum Air names + teal icons. Calls the real implementation (the
	function object, not the whitelisted path, so there's no recursion) and
	rewrites the display `title` and `logo`. ERP in a SPA's switcher returns
	to the suite launcher; the ERP tile's own landing remains in boot.app_data.
	Hardened: on any error fall back to the original list."""
	from frappe.apps import get_apps as _get_apps

	apps = _get_apps()
	try:
		# Core-focus 2026-08-24: apps hidden on this site (all non-core on tenants;
		# non-core minus the internal tools on hq) never appear in the /apps
		# switcher, navbar dropdown, or SPA "Apps" dropdowns — even while still
		# installed (uninstalls are Phase 3). Fail-open: an error keeps the list.
		from my_branding.core_focus import hidden_apps

		hide = hidden_apps()
		apps = [a for a in apps if a.get("name") not in hide]
		for app in apps:
			new_title = APP_TITLES.get(app.get("name"))
			if new_title:
				app["title"] = new_title
			# custom icon if we have one, else the generic on-brand squircle so
			# any new/unmapped app auto-rebrands (never raw Frappe colours).
			app["logo"] = APP_LOGOS.get(app.get("name")) or DEFAULT_LOGO
			if app.get("name") == "erpnext":
				app["route"] = "/desk"

		# Insights ships no `add_to_apps_screen` hook, so the stock apps screen
		# never lists it. Add it here (teal icon + branded title) when installed
		# and the user can access it, so it appears alongside the other apps.
		# The access gate matters: without an Insights role the SPA 403s to a
		# blank page, so a user who can't open it must not see the tile.
		if (
			"insights" in frappe.get_installed_apps()
			and "insights" not in hide
			and can_access_insights()
			and not any(a.get("name") == "insights" for a in apps)
		):
			apps.append(
				{
					"name": "insights",
					"logo": "/assets/my_branding/images/icons/insights_app.svg?v=c2",
					"title": APP_TITLES.get("insights") or "Insights",
					"route": "/insights",
				}
			)
	except Exception:
		frappe.log_error(title="my_branding get_apps relabel failed", message=frappe.get_traceback())
	return apps


# Builder ships its OWN apps endpoint (builder.api.get_apps) that bypasses
# frappe.apps.get_apps, prepends a "Desk" entry, and lists "ERPNext" with stock
# logos. Override it too: rebrand the two ERPNext-jargon titles + teal logos.
BUILDER_TITLE_OVERRIDES = {"frappe": "Home", "erpnext": APP_TITLES["erpnext"]}


@frappe.whitelist()
def builder_get_apps():
	"""override_whitelisted_methods for builder.api.get_apps — relabel "Desk"->
	"Home" and "ERPNext"->"ERP" and swap to teal logos. Hardened: on any
	error fall back to Builder's original list."""
	try:
		from builder.api import get_apps as _builder_get_apps
	except Exception:
		# Builder isn't installed on this plan (Starter/Business). The override is
		# registered globally, so a stray call here must degrade gracefully rather
		# than 500 on the import — return an empty list (Builder's UI, the only
		# real caller, only exists where Builder IS installed).
		return []

	apps = _builder_get_apps()
	try:
		for app in apps:
			name = app.get("name")
			logo = APP_LOGOS.get(name) or (APP_LOGOS["erpnext"] if name == "frappe" else None)
			if logo:
				app["logo"] = logo
			new_title = BUILDER_TITLE_OVERRIDES.get(name) or APP_TITLES.get(name)
			if new_title:
				app["title"] = new_title
	except Exception:
		frappe.log_error(title="my_branding builder_get_apps relabel failed", message=frappe.get_traceback())
	return apps
