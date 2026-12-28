// v238: Frappe 16.67 "Connect AI" tab in My Settings is dropped while MCP is off.
//
//   node --test my_branding/tests/connect_ai_tab.test.cjs
//
// The tabs below are the shape frappe 16.67.1 user_settings_dialog.js passes to
// new frappe.ui.SettingsDialog({ tabs: [{ group, items: [..., _connect_ai_tab(), ...] }] }),
// and SettingsDialog.make() reads this.tabs / this.default_tab (settings_dialog.js).
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const SOURCE = fs.readFileSync(path.join(__dirname, '..', 'public', 'js', 'compatibility.js'), 'utf8');

function fakeSettingsDialog() {
	class SettingsDialog {
		constructor(opts) {
			Object.assign(this, opts); // frappe.ui.form.Layout: $.extend(this, opts)
			this.make();
		}
		make() {
			this.built = { tabs: this.tabs, default_tab: this.default_tab };
			return 'native';
		}
		reset(tabs, default_tab) {
			this.reset_with = { tabs, default_tab };
			return 'native-reset';
		}
	}
	return SettingsDialog;
}

const userTabs = () => [
	{
		group: 'My Settings',
		items: [
			{ id: 'profile', label: 'Profile' },
			{ id: 'session-defaults', label: 'Session Defaults' },
			{ id: 'connect-ai', label: 'Connect AI' },
			{ id: 'keyboard-shortcuts', label: 'Keyboard Shortcuts' },
		],
	},
];

function install(SettingsDialog, boot, adapter = 'connectAiTab') {
	const timers = [];
	const ctx = {
		frappe: { ui: SettingsDialog ? { SettingsDialog } : {}, boot },
		setInterval: (fn) => timers.push(fn),
		clearInterval() {},
	};
	ctx.window = ctx;
	vm.runInNewContext(SOURCE + `\nwindow.NexumCompatibility.install(${JSON.stringify(adapter)});`, ctx);
	return { ctx, timers };
}

const ids = (tabs) => tabs.flatMap((g) => g.items.map((i) => i.id));

test('MCP off: the Connect AI tab is not in My Settings', () => {
	const D = fakeSettingsDialog();
	install(D, { nx_mcp_enabled: false });
	const d = new D({ title: 'My Settings', default_tab: 'profile', tabs: userTabs() });
	assert.deepEqual(ids(d.built.tabs), ['profile', 'session-defaults', 'keyboard-shortcuts']);
	assert.equal(d.built.default_tab, 'profile');
});

test('no flag in boot (older server) counts as off', () => {
	const D = fakeSettingsDialog();
	install(D, {});
	const d = new D({ tabs: userTabs() });
	assert.ok(!ids(d.built.tabs).includes('connect-ai'));
});

test('opening straight on connect-ai falls back to the first tab', () => {
	const D = fakeSettingsDialog();
	install(D, { nx_mcp_enabled: false });
	const d = new D({ default_tab: 'connect-ai', tabs: userTabs() });
	assert.equal(d.built.default_tab, null); // SettingsDialog.make: this.default_tab || this.first_tab_id()
});

test('MCP on: the tab stays', () => {
	const D = fakeSettingsDialog();
	install(D, { nx_mcp_enabled: true });
	const d = new D({ default_tab: 'connect-ai', tabs: userTabs() });
	assert.deepEqual(ids(d.built.tabs), ['profile', 'session-defaults', 'connect-ai', 'keyboard-shortcuts']);
	assert.equal(d.built.default_tab, 'connect-ai');
});

test('other settings dialogs are left as they are', () => {
	const D = fakeSettingsDialog();
	install(D, { nx_mcp_enabled: false });
	const tabs = [{ group: 'Workspace', items: [{ id: 'general' }, { id: 'members' }] }];
	const d = new D({ tabs });
	assert.equal(d.built.tabs[0], tabs[0], 'a group without the tab is the same object');
	assert.deepEqual(ids(d.built.tabs), ['general', 'members']);
});

test('reset() filters the same way', () => {
	const D = fakeSettingsDialog();
	install(D, { nx_mcp_enabled: false });
	const d = new D({ tabs: [] });
	assert.equal(d.reset(userTabs(), 'connect-ai'), 'native-reset');
	assert.ok(!ids(d.reset_with.tabs).includes('connect-ai'));
	assert.equal(d.reset_with.default_tab, null);
});

test('installs once (idempotent), and waits for SettingsDialog if it is not there yet', () => {
	const D = fakeSettingsDialog();
	const { ctx, timers } = install(null, { nx_mcp_enabled: false });
	assert.equal(timers.length, 1);
	ctx.frappe.ui.SettingsDialog = D;
	timers[0]();
	const make = D.prototype.make;
	ctx.window.NexumCompatibility.install('connectAiTab'); // already installed: no second wrap
	assert.equal(D.prototype.make, make);
	const d = new D({ tabs: userTabs() });
	assert.ok(!ids(d.built.tabs).includes('connect-ai'));
});

test('matches the frappe 16.67.1 tab id', () => {
	// frappe/public/js/frappe/ui/user_settings_dialog.js _connect_ai_tab(): id: "connect-ai"
	assert.match(SOURCE, /var TAB = "connect-ai";/);
});

// System Settings > AI Agents (frappe 16.67.1 system_settings.js set_ai_agent_help): MCP guide link in
// Enable MCP's description + the frappectl section, shown only while enable_mcp is on.
const SYS = fs.readFileSync(path.join(__dirname, '..', 'public', 'js', 'system_settings.js'), 'utf8');

function systemSettingsForm(enable_mcp) {
	const handlers = [];
	const frm = {
		doc: { enable_mcp },
		shown: {},
		desc: 'Connect MCP clients … <a href="https://docs.frappe.io/framework/guides-integration/mcp">MCP guide</a>',
		triggered: [],
		toggle_display(fields, show) {
			(Array.isArray(fields) ? fields : [fields]).forEach((f) => (this.shown[f] = show));
		},
		set_df_property(field, prop, value) {
			assert.equal(field, 'enable_mcp');
			assert.equal(prop, 'description');
			this.desc = value;
		},
		trigger(name) {
			this.triggered.push(name);
			if (name === 'set_ai_agent_help') this.desc = 'frappe help with docs.frappe.io';
		},
	};
	const ctx = {
		__: (s) => s,
		frappe: { ui: { form: { on: (dt, h) => handlers.push([dt, h]) } } },
	};
	vm.runInNewContext(SYS, ctx);
	assert.equal(handlers.length, 1);
	assert.equal(handlers[0][0], 'System Settings');
	return { frm, h: handlers[0][1] };
}

test('System Settings, MCP off: no frappectl section, no docs.frappe.io link', () => {
	const { frm, h } = systemSettingsForm(0);
	h.refresh(frm);
	assert.deepEqual(frm.shown, { frappectl_section: false, frappectl_help: false });
	assert.ok(!frm.desc.includes('frappe.io'));
});

test('System Settings, MCP on: Frappe help as upstream', () => {
	const { frm, h } = systemSettingsForm(1);
	h.refresh(frm);
	assert.deepEqual(frm.shown, { frappectl_section: true, frappectl_help: true });
	assert.ok(frm.desc.includes('docs.frappe.io'), 'description left as Frappe set it');
});

test('System Settings: ticking Enable MCP brings the help back, unticking hides it again', () => {
	const { frm, h } = systemSettingsForm(0);
	h.refresh(frm);
	frm.doc.enable_mcp = 1;
	h.enable_mcp(frm);
	assert.deepEqual(frm.triggered, ['set_ai_agent_help']);
	assert.equal(frm.shown.frappectl_help, true);
	assert.ok(frm.desc.includes('docs.frappe.io'));
	frm.doc.enable_mcp = 0;
	h.enable_mcp(frm);
	assert.equal(frm.shown.frappectl_help, false);
	assert.ok(!frm.desc.includes('frappe.io'));
});

test('wired: hooks.py loads system_settings.js on the System Settings form and compatibility.js on desk', () => {
	const hooks = fs.readFileSync(path.join(__dirname, '..', 'hooks.py'), 'utf8');
	assert.match(hooks, /"System Settings": "public\/js\/system_settings\.js"/);
	assert.match(hooks, /"\/assets\/my_branding\/js\/compatibility\.js\?v=20261220-connectai"/);
	const boot = fs.readFileSync(path.join(__dirname, '..', 'boot.py'), 'utf8');
	assert.match(boot, /bootinfo\.nx_mcp_enabled = bool\(frappe\.get_system_settings\("enable_mcp"\)\)/);
});
