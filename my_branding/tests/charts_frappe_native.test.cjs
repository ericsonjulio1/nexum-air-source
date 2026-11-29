// Owner decision 2026-11-23 ("Let Frappe's own bar sizing take over with its colors"):
// on Frappe 16.60 every chart keeps Frappe's own colours and sizing. This supersedes the
// 2026-08-29 chart palette / mark restyle and the v219 (2026-10-21) 56 px bar cap, so
// my_branding wraps no chart constructor, ships no chart palette and styles no chart.
//
//   node --test my_branding/tests/charts_frappe_native.test.cjs
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const PKG = path.join(__dirname, '..');
const PUBLIC = path.join(PKG, 'public');
const read = (rel) => fs.readFileSync(path.join(PUBLIC, rel), 'utf8');
const files = (dir, ext) => fs.readdirSync(path.join(PUBLIC, dir)).filter((f) => f.endsWith(ext)).map((f) => `${dir}/${f}`);
const stripComments = (src) => src.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');

function fakeFrappe() {
	// The 16.60 shapes (frappe/public/js/frappe/ui/chart.js @ v16.60.2): frappe.ui.chart draws
	// classic charts with the module's own frappe-charts Chart; frappe.Chart is deprecated.
	class Chart { // the parts of frappe-charts' AxisChart a sizing patch would reach
		constructor(parent, options) {
			this.parent = parent; this.options = options; this.data = options.data || { labels: [] };
			this.barOptions = options.barOptions || {}; this.state = {};
			this.calcXPositions();
		}
		calcXPositions() { this.state.unitWidth = 1000 / Math.max(1, this.data.labels.length); return 'native'; }
	}
	class RealtimeChart extends Chart {}
	const chart = function (el, config) { return new Chart(el, config); };
	chart.is_classic = () => true;
	chart.with_classic_palette = (config) => config;
	const make_chart = (wrapper, options) => new Chart(wrapper, options);
	const frappe = {
		Chart, ui: { chart, RealtimeChart }, utils: { make_chart }, views: {},
		boot: { module_sidebars: {}, module_wise_workspaces: {} },
		router: { on() {} }, get_route: () => [],
	};
	return { frappe, Chart, RealtimeChart, chart, make_chart };
}

function install(frappe, name) {
	const timers = [];
	const ctx = {
		frappe, __: (s) => s, cint: (v) => Number(v) || 0, console, document: { documentElement: { getAttribute: () => 'light' } },
		setInterval: (fn) => { timers.push(fn); return timers.length; }, clearInterval() {},
		setTimeout: (fn) => { timers.push(fn); return timers.length; }, clearTimeout() {},
		localStorage: { getItem: () => null, setItem() {} },
	};
	ctx.window = ctx;
	// hooks.py load order; report-theme.js shipped the old palette and is retired
	if (fs.existsSync(path.join(PUBLIC, 'js/report-theme.js'))) vm.runInNewContext(read('js/report-theme.js'), ctx);
	vm.runInNewContext(read('js/compatibility.js') + `\nwindow.NexumCompatibility.install(${name ? JSON.stringify(name) : ''});`, ctx);
	for (let i = 0; i < 120; i++) timers.slice().forEach((fn) => { try { fn(); } catch (e) { /* adapter polls */ } });
	return ctx;
}

test('install() leaves every Frappe 16.60 chart entry point exactly as Frappe defined it', () => {
	const f = fakeFrappe();
	const calc = f.Chart.prototype.calcXPositions;
	install(f.frappe);
	for (const [owner, key, value] of [[f.frappe, 'Chart', f.Chart], [f.frappe.ui, 'chart', f.chart],
		[f.frappe.ui, 'RealtimeChart', f.RealtimeChart], [f.frappe.utils, 'make_chart', f.make_chart]]) {
		const d = Object.getOwnPropertyDescriptor(owner, key);
		assert.equal(d.value, value, key + ' is not replaced');
		assert.equal(d.get, undefined, key + ' has no accessor interception');
	}
	assert.equal(f.chart.is_classic, f.frappe.ui.chart.is_classic);
	assert.equal(f.Chart.prototype.calcXPositions, calc, 'no prototype sizing patch');
	for (const flag of ['__nexumChartHook', '__nxChartLabelHook']) assert.equal(f.frappe[flag], undefined, flag);
});

test('a chart keeps its config: no palette, no bar sizing, no restyle', () => {
	const f = fakeFrappe();
	install(f.frappe);
	const config = { type: 'bar', data: { labels: ['FY'], datasets: [{ name: 'Sales', values: [1] }] } };
	const before = JSON.stringify(config);
	for (const make of [() => f.frappe.ui.chart(null, config), () => new f.frappe.Chart(null, config)]) {
		for (let n = 0; n < 2; n++) { // a second chart would meet any prototype patch the first installed
			const chart = make();
			assert.equal(chart.options, config);
			chart.calcXPositions();
			assert.deepEqual(chart.barOptions, {});
		}
	}
	assert.equal(JSON.stringify(config), before, 'colours, barOptions and lineOptions stay Frappe\'s');
});

test('a chart class assigned after install is stored as given', () => {
	const f = fakeFrappe();
	delete f.frappe.Chart;
	install(f.frappe);
	assert.equal(Object.getOwnPropertyDescriptor(f.frappe, 'Chart'), undefined, 'no accessor waits for frappe.Chart');
	f.frappe.Chart = f.Chart;
	assert.equal(f.frappe.Chart, f.Chart);
});

test('the chart adapters are gone, not just unused', () => {
	for (const name of ['chartPalette', 'chartSizing']) {
		assert.throws(() => install(fakeFrappe().frappe, name), /Unknown Nexum compatibility adapter/);
	}
});

test('no shipped script defines a chart palette or wraps a chart', () => {
	assert.equal(fs.existsSync(path.join(PUBLIC, 'js/report-theme.js')), false, 'report-theme.js is retired');
	for (const rel of files('js', '.js')) {
		const code = stripComments(read(rel));
		for (const re of [/NexumCharts/, /frappe\.Chart\b/, /frappe\.ui\.chart\b/, /RealtimeChart/, /make_chart\b/,
			/calcXPositions/, /spaceRatio/, /frappe-charts/]) {
			assert.equal(re.test(code), false, `${rel} must not touch charts (${re})`);
		}
	}
	for (const rel of ['hooks.py', 'spa_brand.py']) {
		assert.equal(fs.readFileSync(path.join(PKG, rel), 'utf8').includes('report-theme.js'), false, rel);
	}
});

test('stylesheets style the card around a chart, never the chart', () => {
	for (const rel of files('css', '.css')) {
		const css = stripComments(read(rel));
		for (const re of [/\.chart-container/, /\.graph-svg-tip/, /\.frappe-ui-chart/, /rect\.bar|\.bar\.mini|\.pie-path|\.line-graph-path|\.region-fill/,
			/--chart-[\w-]+\s*:/, /\.dataset-/]) {
			assert.equal(re.test(css), false, `${rel} must not style a chart (${re})`);
		}
	}
});

test('Balance Sheet: stacked composition columns, colours and bar sizing stay Frappe\'s', () => {
	const f = fakeFrappe();
	// erpnext v16.60.0 accounts/report/balance_sheet/balance_sheet.py get_chart_data shape
	const native = () => ({ type: 'bar', fieldtype: 'Currency', options: 'currency', currency: 'PHP',
		data: { labels: ['FY'], datasets: [{ name: 'Assets', values: [100] }, { name: 'Liabilities', values: [30] },
			{ name: 'Equity', values: [50] }] } });
	function QueryReport(name) { this.report_name = name; }
	QueryReport.prototype.get_chart_options = native;
	f.frappe.views.QueryReport = QueryReport;
	install(f.frappe, 'balanceSheet');
	const opts = new QueryReport('Balance Sheet').get_chart_options({});
	// the reshape runs in the page realm: compare plain JSON
	assert.equal(JSON.stringify(opts.data.datasets.map((d) => d.name)), JSON.stringify(['Liabilities', 'Equity', 'Provisional P/L']));
	assert.equal(JSON.stringify(opts.data.datasets[2].values), '[20]');
	assert.equal(JSON.stringify(opts.barOptions), JSON.stringify({ stacked: 1 }));
	assert.equal(opts.colors, undefined);
	assert.equal(opts.currency, 'PHP');
	assert.deepEqual(new QueryReport('Profit and Loss Statement').get_chart_options({}), native());
});
