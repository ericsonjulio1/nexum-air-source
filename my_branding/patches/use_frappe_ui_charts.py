"""Every NexumAir site draws its charts with Frappe 16.60's frappe-ui charts.

Owner decision 2026-11-23: all sites, existing ones included, use the new chart style
(System Settings "Use Classic Charts" off). Frappe's own post_model_sync patch
frappe.patches.v17_0.keep_existing_sites_on_classic_charts switches classic charts ON
for every site that finished the setup wizard. This post_model_sync patch runs after it
in the same migrate (a migrate runs frappe's patches before any other app's), so it
writes the same two places back to 0: the System Settings field and the global default
that desk reads (frappe.boot.sysdefaults; set_single_value alone does not reach it).

New sites already start at 0 (the field default; fresh installs skip patches). A site
restored from an older backup (the demo reset) runs frappe's patch and then this one
again. The `dashboards` setting stays as Frappe ships it. The patch runs once per site,
so a System Manager can still switch classic charts back on.
"""

import frappe


def execute():
	# Frappe 16.60 added the field. This my_branding revision ships with 16.60 (v231).
	if not frappe.get_meta("System Settings").has_field("use_classic_charts"):
		return
	frappe.db.set_single_value("System Settings", "use_classic_charts", 0)
	frappe.db.set_default("use_classic_charts", 0)
