// v238 (Frappe 16.67): System Settings > AI Agents carries frappe.ui.ai_agent_help — the "MCP guide" link to
// docs.frappe.io in Enable MCP's description and the "frappectl" section (uv tool install frappectl, links to
// github.com/frappe/frappectl). MCP is off on Nexum Air sites (enable_mcp 0), so while it is off the frappectl
// section is hidden and Enable MCP gets a plain description. Ticking Enable MCP (or a site that has it on)
// brings Frappe's own help back, so the switch itself always stays reachable. Pairs with compatibility.js
// connectAiTab (My Settings > Connect AI).
(function () {
	var FRAPPECTL = ["frappectl_section", "frappectl_help"];

	function nexumAiHelp(frm) {
		var on = !!frm.doc.enable_mcp;
		frm.toggle_display(FRAPPECTL, on);
		if (!on) {
			frm.set_df_property("enable_mcp", "description", __("Turn on to let AI clients connect to this site over MCP."));
		}
	}

	frappe.ui.form.on("System Settings", {
		// runs after Frappe's own refresh, which has just written its help (set_ai_agent_help)
		refresh: function (frm) {
			try { nexumAiHelp(frm); } catch (e) { /* keep Frappe's form as it is */ }
		},
		enable_mcp: function (frm) {
			try {
				if (frm.doc.enable_mcp) frm.trigger("set_ai_agent_help");
				nexumAiHelp(frm);
			} catch (e) { /* as above */ }
		},
	});
})();
