// v235: ERPNext 16.62 sidebar "Switch to" banners — keep the internal ones, never the frappe.io promo.
//
//   node --test my_branding/tests/sidebar_banners.test.cjs
//
// The banner objects below are what frappe 16.63.1 Sidebar.setup_promotional_banners builds from
// erpnext 16.62.0 sidebar_banners.js: { ...installed, link: app.route, icon, is_internal: true } when the
// app is in boot.apps_data, else { ...promo, icon } (an external https://frappe.io link).
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const SOURCE = fs.readFileSync(path.join(__dirname, '..', 'public', 'js', 'compatibility.js'), 'utf8');

const INTERNAL_CRM = { title: 'Switch to CRM', message: 'Open Frappe CRM', link: '/crm', icon: '<svg/>', is_internal: true };
const PROMO_HELPDESK = {
	title: 'Switch to Helpdesk',
	message: 'Support without complexity, lock-in and per-user costs. Try it for free!',
	link: 'https://frappe.io/helpdesk?utm_source=support-sidebar&utm_medium=sidebar&utm_campaign=frappe-ad',
	icon: '<svg/>',
};
const PROMO_CRM = { title: 'Switch to Frappe CRM', message: 'Sales without complexity…', link: 'https://frappe.io/crm', icon: '<svg/>' };

function fakeSidebar() {
	class Sidebar {
		render_promotional_banners() {
			this.rendered = this.promotional_banners;
			return 'native';
		}
	}
	return Sidebar;
}

function install(Sidebar, adapter = 'sidebarBanners') {
	const timers = [];
	const ctx = { frappe: { ui: Sidebar ? { Sidebar } : {} }, setInterval: (fn) => timers.push(fn), clearInterval() {} };
	ctx.window = ctx;
	vm.runInNewContext(SOURCE + `\nwindow.NexumCompatibility.install(${JSON.stringify(adapter)});`, ctx);
	return { ctx, timers };
}

test('promo banners (app not installed) are dropped; internal ones keep their link', () => {
	const Sidebar = fakeSidebar();
	install(Sidebar);
	const sidebar = new Sidebar();
	sidebar.promotional_banners = [INTERNAL_CRM, PROMO_HELPDESK, PROMO_CRM];
	assert.equal(sidebar.render_promotional_banners(), 'native');
	assert.equal(sidebar.rendered.length, 1);
	assert.equal(sidebar.rendered[0].link, '/crm');
	assert.equal(sidebar.rendered[0].title, 'Switch to CRM');
	assert.equal(sidebar.rendered[0].message, 'Open CRM', 'no Frappe in the tooltip');
	assert.ok(!JSON.stringify(sidebar.rendered).includes('frappe.io'));
	assert.equal(INTERNAL_CRM.message, 'Open Frappe CRM', 'the banner factory output is not mutated');
});

test('only promos: nothing is rendered (frappe then hides the banner area)', () => {
	const Sidebar = fakeSidebar();
	install(Sidebar);
	const sidebar = new Sidebar();
	sidebar.promotional_banners = [PROMO_CRM, PROMO_HELPDESK];
	sidebar.render_promotional_banners();
	assert.equal(sidebar.rendered.length, 0);
});

test('a malformed banner list renders nothing rather than a promo', () => {
	const Sidebar = fakeSidebar();
	install(Sidebar);
	const sidebar = new Sidebar();
	sidebar.promotional_banners = { not: 'a list' };
	sidebar.render_promotional_banners();
	assert.equal(sidebar.rendered.length, 0);
});

test('installing twice wraps once; a late Sidebar class is wrapped by the poll', () => {
	const Sidebar = fakeSidebar();
	const { ctx } = install(Sidebar);
	const wrapped = Sidebar.prototype.render_promotional_banners;
	ctx.NexumCompatibility.install('sidebarBanners');
	vm.runInNewContext(SOURCE + '\nwindow.NexumCompatibility.install("sidebarBanners");', ctx);
	assert.equal(Sidebar.prototype.render_promotional_banners, wrapped);

	const late = install(null);
	const Late = fakeSidebar();
	late.ctx.frappe.ui.Sidebar = Late;
	late.timers.forEach((fn) => fn());
	const sidebar = new Late();
	sidebar.promotional_banners = [PROMO_CRM];
	sidebar.render_promotional_banners();
	assert.equal(sidebar.rendered.length, 0);
});
