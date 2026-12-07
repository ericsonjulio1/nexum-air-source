"""2026-10-20 watchdog checks 9-11 — pure helpers of saas/nexum-watchdog.py.

No frappe needed (the watchdog is a host script), so this also runs without a bench:
    python3 -m unittest my_branding.tests.test_watchdog_jobs     (from the repo root)
    bench --site <site> run-tests --module my_branding.tests.test_watchdog_jobs
"""
import ast
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import time
import types
import unittest
from unittest.mock import patch


def _load_watchdog():
    path = os.path.join(os.path.dirname(__file__), "..", "..", "saas", "nexum-watchdog.py")
    if not os.path.exists(path):
        raise unittest.SkipTest("saas/nexum-watchdog.py not present")
    spec = importlib.util.spec_from_file_location("nexum_watchdog", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _job(freq, *statuses, method="app.jobs.thing"):
    """A probe `jobs` entry whose runs (newest first) have the given statuses."""
    runs = [[s, f"2026-10-20 1{i}:00:00", "ValueError: boom" if s == "Failed" else ""]
            for i, s in enumerate(statuses)]
    return {"method": method, "frequency": freq, "runs": runs}


class TestFailingJobs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wd = _load_watchdog()

    def failing(self, *jobs):
        return [f[0] for f in self.wd.failing_jobs(list(jobs))]

    def test_hourly_needs_three_in_a_row(self):
        self.assertEqual(self.failing(_job("Hourly", "Failed", "Failed", "Failed")), ["app.jobs.thing"])
        self.assertEqual(self.failing(_job("Hourly Long", "Failed", "Failed", "Complete")), [])
        self.assertEqual(self.failing(_job("Hourly Maintenance", "Failed", "Failed")), [])

    def test_complete_breaks_the_streak(self):
        self.assertEqual(self.failing(_job("Hourly", "Failed", "Complete", "Failed")), [])
        self.assertEqual(self.failing(_job("Daily", "Complete", "Failed", "Failed")), [])

    def test_daily_or_slower_fails_on_newest_run(self):
        for freq in ("Daily", "Daily Long", "Daily Maintenance", "Weekly", "Weekly Long",
                     "Monthly", "Monthly Long"):
            self.assertEqual(self.failing(_job(freq, "Failed")), ["app.jobs.thing"], freq)
            self.assertEqual(self.failing(_job(freq, "Complete", "Failed")), [], freq)

    def test_no_runs_is_not_failing(self):
        self.assertEqual(self.failing(_job("Daily")), [])
        self.assertEqual(self.wd.failing_jobs([]), [])

    def test_reports_newest_run_time_and_line(self):
        (method, streak, when, line), = self.wd.failing_jobs([_job("Hourly", "Failed", "Failed", "Failed")])
        self.assertEqual((method, streak, when, line),
                         ("app.jobs.thing", 3, "2026-10-20 10:00:00", "ValueError: boom"))

    def test_only_failing_jobs_reported(self):
        got = self.failing(_job("Hourly", "Failed", "Failed", "Failed", method="a.bad"),
                           _job("Hourly", "Complete", method="a.good"),
                           _job("Daily", "Failed", method="b.bad"))
        self.assertEqual(got, ["a.bad", "b.bad"])

    def test_malformed_input_raises_not_healthy(self):
        for bad in ("ERR:boom", None, {"method": "x"}):
            with self.assertRaises(Exception):
                self.wd.failing_jobs(bad)
        for entry in ({"frequency": "Daily", "runs": []},                     # no method
                      {"method": "x", "frequency": "Daily", "runs": "nope"},   # runs not a list
                      {"method": "x", "frequency": "Daily", "runs": [["Failed", "t"]]},  # short row
                      {"method": "x", "frequency": "Daily", "runs": [["Scheduled", "t", ""]]}):
            with self.assertRaises(Exception, msg=str(entry)):
                self.wd.failing_jobs([entry])


class TestMaintenanceTracking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wd = _load_watchdog()

    def test_first_sighting_then_age(self):
        since = {}
        self.assertEqual(self.wd.track_maintenance(since, "a", True, 1000.0), 0.0)
        self.assertAlmostEqual(self.wd.track_maintenance(since, "a", True, 1000.0 + 3 * 3600), 3.0)

    def test_unreadable_or_deferred_keeps_first_sighting_and_age(self):
        since = {}
        self.wd.track_maintenance(since, "a", True, 1000.0)
        for unknown in (None, "ERR:x", 1):
            self.assertAlmostEqual(self.wd.track_maintenance(since, "a", unknown, 1000.0 + 3 * 3600), 3.0)
            self.assertEqual(since, {"a": 1000.0})
        self.assertAlmostEqual(self.wd.track_maintenance(since, "a", True, 1000.0 + 7200), 2.0)

    def test_unknown_without_a_sighting_is_not_maintenance(self):
        since = {}
        self.assertIsNone(self.wd.track_maintenance(since, "a", None, 1000.0))
        self.assertEqual(since, {})

    def test_only_explicit_off_clears(self):
        since = {}
        self.wd.track_maintenance(since, "a", True, 1000.0)
        self.assertIsNone(self.wd.track_maintenance(since, "a", False, 2000.0))
        self.assertEqual(since, {})
        self.assertEqual(self.wd.track_maintenance(since, "a", True, 9000.0), 0.0)  # clock restarts

    def test_sites_are_independent(self):
        since = {}
        self.wd.track_maintenance(since, "a", True, 1000.0)
        self.wd.track_maintenance(since, "b", False, 2000.0)
        self.assertEqual(since, {"a": 1000.0})


class TestDemoResetDeferral(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wd = _load_watchdog()

    CRON = "  4101   120 /bin/sh -c /opt/nexum/nexum-demo-reset.sh\n"
    BASH = "  4102   119 /bin/bash /opt/nexum/nexum-demo-reset.sh\n"

    def test_running_reset_detected(self):
        self.assertTrue(self.wd.demo_reset_in_progress(self.CRON).startswith("pid 4101"))
        self.assertTrue(self.wd.demo_reset_in_progress(self.BASH).startswith("pid 4102"))

    def test_wedged_reset_stops_deferring(self):
        self.assertIsNone(self.wd.demo_reset_in_progress(
            "  4102  %d /bin/bash /opt/nexum/nexum-demo-reset.sh\n" % (self.wd.DEMO_RESET_MAX_MIN * 60 + 1)))

    def test_editors_greps_and_other_scripts_ignored(self):
        for ln in ("  5 30 vim /opt/nexum/nexum-demo-reset.sh",
                   "  6 30 grep nexum-demo-reset.sh /var/log/syslog",
                   "  7 30 /bin/bash /opt/nexum/deploy.sh v16-prod-217",
                   "  8 30 /bin/bash /opt/nexum/nexum-demo-reset.sh.bak-20261010",
                   "garbage line", ""):
            self.assertIsNone(self.wd.demo_reset_in_progress(ln + "\n"), ln)

    PREVIOUS = (
        "SCHEDULED JOB FAILING {d}: x.y — fix it",
        "DEMO RECONCILE FAILED {d}: 'reconcile_demo_health sidebars failed' in Error Log (last 24h)",
        "PROBE FAILED {d}: watchdog could not read site health",
        "MAINTENANCE check FAILED {d}: the probe did not report maintenance_mode",
        "SITE https://{d}: HTTP Error 500",
        "B2 BACKUP {d}: newest object 30h old (limit 26h)",                 # re-derived every run
        "DEMO RESET: no successful reset within 26h (~/nexum-demo-reset.log) — {d} may be stale",
        "SCHEDULED JOB FAILING hq.nexumair.com: a.b — fix it",              # hq ran normally
    )

    def _previous(self):
        return [p.format(d=self.wd.DEMO_SITE) for p in self.PREVIOUS]

    def test_carry_forward_probe_problems_only(self):
        prev = self._previous()
        problems = [prev[0]]  # already present: no duplicate
        self.wd.carry_forward(prev, problems, self.wd.DEMO_SITE, self.wd.PROBE_PROBLEM_PREFIXES)
        self.assertEqual(sorted(problems), sorted(prev[:4]))

    def test_carry_forward_url_problems_only(self):
        prev = self._previous()
        problems = []
        self.wd.carry_forward(prev, problems, self.wd.DEMO_SITE, self.wd.URL_PROBLEM_PREFIXES)
        self.assertEqual(problems, [prev[4]])

    def test_carry_forward_keeps_alert_signature(self):
        demo = self.wd.DEMO_SITE
        last = sorted([f"SCHEDULER {demo}: disabled", "DISK /: 90% used (limit 85%)"])
        now = ["DISK /: 90% used (limit 85%)"]  # demo's probe deferred this run
        self.wd.carry_forward(last, now, demo, self.wd.PROBE_PROBLEM_PREFIXES)
        sig = lambda ps: hashlib.sha256("\n".join(sorted(ps)).encode()).hexdigest()  # noqa: E731
        self.assertEqual(sig(now), sig(last))

    def test_carry_forward_without_history(self):
        problems = []
        self.wd.carry_forward(None, problems, self.wd.DEMO_SITE, self.wd.PROBE_PROBLEM_PREFIXES)
        self.assertEqual(problems, [])


class TestProbeFindings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wd = _load_watchdog()

    def healthy(self, site):
        p = {"maint": False, "jobs": []}
        if site == self.wd.DEMO_SITE:
            p["reconcile"] = []
        return p

    def test_healthy_probe_has_no_problems(self):
        for site in ("hq.nexumair.com", self.wd.DEMO_SITE):
            problems, summary = self.wd.probe_findings(site, self.healthy(site))
            self.assertEqual(problems, [], site)
            self.assertTrue(summary)

    def test_check_failed_texts_are_fixed_whatever_the_error(self):
        demo = self.wd.DEMO_SITE
        runs = []
        for err in ("ERR:(2013, 'Lost connection')", "ERR:timeout 9s", None):
            p = {"maint": err, "jobs": err, "reconcile": err}
            problems, summary = self.wd.probe_findings(demo, p)
            runs.append(sorted(problems))
            if err:
                self.assertTrue(any(err[:20] in s for s in summary), summary)  # details kept here
        self.assertEqual(runs[0], runs[1])
        self.assertEqual(runs[1], runs[2])
        self.assertEqual(len(runs[0]), 3)  # maintenance, jobs and reconcile each report a failed check

    def test_malformed_jobs_payload_is_a_failed_check(self):
        problems, _ = self.wd.probe_findings("hq.nexumair.com", {"maint": False, "jobs": [{"method": 1}]})
        self.assertEqual(problems, ["JOB CHECK FAILED hq.nexumair.com: can't read Scheduled Job Log "
                                    "(details in the summary)"])

    def test_failing_job_problem_names_site_and_method_only(self):
        job = _job("Daily", "Failed", method="drive.api.files.auto_delete_from_trash")
        a, _ = self.wd.probe_findings("hq.nexumair.com", {"maint": False, "jobs": [job]})
        job["runs"][0][1], job["runs"][0][2] = "2026-10-21 00:00:00", "OtherError: changed"
        b, _ = self.wd.probe_findings("hq.nexumair.com", {"maint": False, "jobs": [job]})
        self.assertEqual(a, b)
        self.assertIn("drive.api.files.auto_delete_from_trash", a[0])


class _FakeRun:
    """subprocess.run stand-in for main(): every external command answers healthy except
    the per-site probes, which come from `probes` (None = no WDPROBE line)."""

    def __init__(self, wd, probes, stopped=()):
        self.wd, self.probes, self.stopped = wd, probes, stopped

    def __call__(self, args, input=None, **kw):
        out = ""
        if args[:2] == ["systemctl", "is-active"]:
            out = "active\n"
        elif args[0] == "df":
            out = "Use%\n 34%\n"
        elif args[:2] == ["docker", "ps"]:
            out = "\n".join(c for c in self.wd.CONTAINERS if c not in self.stopped)
        elif "console" in args:
            probe = self.probes.get(args[args.index("--site") + 1])
            out = "WDPROBE " + json.dumps(probe) if probe is not None else "Traceback: no site"
        elif "execute" in args:
            out = "[]"
        return types.SimpleNamespace(stdout=out, stderr="", returncode=0)


class TestMainOrchestration(unittest.TestCase):
    """main() end to end with every side effect mocked (no email, no docker, no heal)."""

    HQ, SBL = "hq.nexumair.com", "sbl.nexumair.com"

    @classmethod
    def setUpClass(cls):
        cls.wd = _load_watchdog()

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.tsv = os.path.join(self.tmp, "tenants.tsv")
        with open(self.tsv, "w") as fh:
            for site in (self.SBL, self.wd.DEMO_SITE):
                fh.write(f"x\t{site}\towner@example.com\tbusiness\tactive\n")
        self.state_path = os.path.join(self.tmp, "state.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def probe(self, site, **over):
        p = {"sched": True, "setup": True, "stuck": 0, "maint": False, "jobs": [],
             "late": {"dormant": False, "jobs": []}}
        if site == self.HQ:
            p["billing"] = []
        if site == self.wd.DEMO_SITE:
            p["reconcile"] = []
        p.update(over)
        return p

    def run_main(self, probes=None, reset=lambda n: None, stale=(), deploy=None, state=None, stopped=(),
                 command_effect=None, unit_read=None, asset_read=None, fresh=None, b2_age=None):
        """Run main(); `reset(n)` answers the n-th demo_reset_in_progress() call (0-based).
        Returns (problems saved in state, heal calls, demo_reset call count, state)."""
        probes = {s: self.probe(s) for s in (self.HQ, self.SBL, self.wd.DEMO_SITE)} | (probes or {})
        if state is not None:
            with open(self.state_path, "w") as fh:
                json.dump(state, fh)
        calls, heals = [], []
        self.emails, self.logs = [], []

        def run(args, **kw):
            result = command_effect(args, **kw) if command_effect else None
            return result if result is not None else _FakeRun(self.wd, probes, stopped)(args, **kw)

        def fake_reset(*a, **kw):
            calls.append(1)
            return reset(len(calls) - 1)

        resp = types.SimpleNamespace(status=200)
        wd = self.wd
        with patch.object(wd, "TSV_PATH", self.tsv), patch.object(wd, "STATE_PATH", self.state_path), \
                patch.object(wd.subprocess, "run", run), \
                patch.object(wd.urllib.request, "urlopen", lambda *a, **k: resp), \
                patch.object(wd, "log_fresh", fresh or (lambda *a: (True, "ok (1h ago)"))), \
                patch.object(wd, "newest_b2_age_h", lambda tgt, **kw: b2_age(tgt) if b2_age else 1.0), \
                patch.object(wd, "unit_last_run", lambda unit, **kw: unit_read(unit) if unit_read else ("success", "0")), \
                patch.object(wd, "asset_fresh", lambda site, **kw: asset_read(site) if asset_read else site not in stale), \
                patch.object(wd, "deploy_in_progress", lambda **kw: deploy), \
                patch.object(wd, "demo_reset_in_progress", fake_reset), \
                patch.object(wd, "heal_stale_assets", lambda **kw: heals.append(1)), \
                patch.object(wd, "unhealed", lambda sites, **kw: []), \
                patch.object(wd, "load_config", lambda: {}), \
                patch.object(wd, "send_email", lambda *a: self.emails.append(a)), \
                patch.object(wd, "log", lambda line: self.logs.append(line)), \
                patch.object(wd.time, "sleep", lambda *a: None):
            wd.main()
        with open(self.state_path) as fh:
            saved = json.load(fh)
        return saved["last_problems"], heals, len(calls), saved

    def test_healthy_run_is_green(self):
        problems, heals, _, _ = self.run_main()
        self.assertEqual(problems, [])
        self.assertEqual(heals, [])

    def test_empty_bench_leads_stdout_is_a_healthy_empty_list(self):
        for stdout in ("", "\n", " \n\t", "[]\n"):
            with self.subTest(stdout=stdout):
                def answer(args, **kwargs):
                    if "execute" in args:
                        return types.SimpleNamespace(stdout=stdout, stderr="", returncode=0)
                problems, _, _, saved = self.run_main(command_effect=answer,
                    state={"provisioning_seen": ["old"], "approved_seen": ["old"]})
                self.assertFalse(any("provisioning-leads check FAILED" in p for p in problems), problems)
                self.assertEqual(saved["provisioning_seen"], [])
                self.assertEqual(saved["approved_seen"], [])

    def test_bad_or_failed_bench_leads_probe_still_alerts(self):
        for stdout, status in (("", 1), ("not JSON", 0), ("{}", 0), ("null", 0), ("false", 0)):
            with self.subTest(stdout=stdout, status=status):
                def answer(args, **kwargs):
                    if "execute" in args:
                        return types.SimpleNamespace(stdout=stdout, stderr="synthetic failure", returncode=status)
                problems, _, _, _ = self.run_main(command_effect=answer)
                self.assertTrue(any("provisioning-leads check FAILED" in p for p in problems), problems)

    def test_pending_billing_event_still_alerts_when_worker_log_is_fresh(self):
        probes = {self.HQ: self.probe(self.HQ, billing=[["synthetic-retried", "recurring.cycle.succeeded"]])}
        with patch.object(self.wd.os.path, "getmtime", return_value=time.time()):
            first, _, _, _ = self.run_main(probes=probes)
            second, _, _, _ = self.run_main(probes=probes)
        self.assertFalse(any("BILLING EVENTS UNPROCESSED" in problem for problem in first))
        self.assertTrue(any("BILLING EVENTS UNPROCESSED" in problem and "synthetic-retried" in problem
                            and "IS running" in problem for problem in second))

    def test_reset_starting_mid_run_holds_heal_but_alerts_other_sites(self):
        # reset not running at the demo probe (call 0), running from the URL check on
        problems, heals, n, _ = self.run_main(reset=lambda n: None if n == 0 else "pid 7: bash reset",
                                              stale=(self.HQ, self.wd.DEMO_SITE))
        self.assertEqual(n, 3)  # rechecked at the demo probe, the demo URL and right before the heal
        self.assertEqual(heals, [])
        self.assertIn("STALE ASSETS (auto-heal held during the demo reset, retried next run): "
                      + self.HQ, problems)

    def test_deploy_still_skips_heal_silently(self):
        problems, heals, _, _ = self.run_main(stale=(self.HQ,), deploy="pid 9: bash deploy.sh")
        self.assertEqual(heals, [])
        self.assertFalse([p for p in problems if p.startswith("STALE")])

    def test_stale_without_reset_or_deploy_heals(self):
        _, heals, _, _ = self.run_main(stale=(self.HQ,))
        self.assertEqual(heals, [1])

    def test_maintenance_alert_survives_an_unreadable_probe(self):
        old = {"maint_since": {self.HQ: time.time() - 3 * 3600}}
        for broken in ({self.HQ: self.probe(self.HQ, maint="ERR:x")}, {self.HQ: None}):
            problems, _, _, saved = self.run_main(probes=broken, state=dict(old))
            self.assertTrue(any(p.startswith(f"MAINTENANCE MODE {self.HQ}") for p in problems), problems)
            self.assertIn(self.HQ, saved["maint_since"])
        self.assertTrue(any(p.startswith(f"MAINTENANCE check FAILED {self.HQ}") for p in
                            self.run_main(probes={self.HQ: self.probe(self.HQ, maint="ERR:x")},
                                          state=dict(old))[0]))

    def test_explicit_off_clears_maintenance(self):
        problems, _, _, saved = self.run_main(state={"maint_since": {self.HQ: time.time() - 3 * 3600}})
        self.assertFalse([p for p in problems if p.startswith("MAINTENANCE")])
        self.assertEqual(saved["maint_since"], {})

    def test_failed_check_signature_stable_across_errors(self):
        a = self.run_main(probes={self.HQ: self.probe(self.HQ, jobs="ERR:(2013, 'Lost connection')")})[0]
        b = self.run_main(probes={self.HQ: self.probe(self.HQ, jobs="ERR:read timeout")})[0]
        self.assertEqual(a, b)
        self.assertEqual(len(a), 1)

    def test_deferred_probe_carries_previous_demo_problems(self):
        demo = self.wd.DEMO_SITE
        prev = [f"SCHEDULED JOB FAILING {demo}: x.y — fix it", f"SITE https://{demo}: HTTP Error 500"]
        problems, heals, _, _ = self.run_main(reset=lambda n: "pid 7: bash reset",
                                              state={"last_problems": prev})
        self.assertEqual(sorted(problems), sorted(prev))
        self.assertEqual(heals, [])

    def test_url_only_deferral_does_not_resurrect_probe_problems(self):
        demo = self.wd.DEMO_SITE
        prev = [f"SCHEDULED JOB FAILING {demo}: x.y — fix it", f"SITE https://{demo}: HTTP Error 500"]
        problems, _, _, _ = self.run_main(reset=lambda n: None if n == 0 else "pid 7: bash reset",
                                          state={"last_problems": prev})
        self.assertEqual(problems, [prev[1]])  # demo's probe ran healthy; only its URL was deferred

    def late(self, site, *jobs):
        return {site: self.probe(site, late={"dormant": False, "jobs": [list(j) for j in jobs]})}

    def test_late_site_alerts_on_its_second_consecutive_run(self):
        late = self.late(self.SBL, ("frappe.email.queue.flush", "All", 45))
        problems, _, _, saved = self.run_main(probes=late)
        self.assertEqual(problems, [])
        self.assertEqual(saved["late_seen"], [self.SBL])
        problems, _, _, saved = self.run_main(probes=late, state=saved)
        self.assertEqual(len(problems), 1)
        self.assertTrue(problems[0].startswith(f"SCHEDULED JOBS OVERDUE {self.SBL}: "), problems)

    def test_late_recovery_clears_the_sighting(self):
        _, _, _, saved = self.run_main(probes=self.late(self.SBL, ("x.y", "Hourly", 200)))
        problems, _, _, saved = self.run_main(state=saved)
        self.assertEqual(problems, [])
        self.assertEqual(saved["late_seen"], [])

    def test_late_text_is_stable_whatever_the_jobs(self):
        _, _, _, saved = self.run_main(probes=self.late(self.HQ, ("a.b", "All", 40)))
        a = self.run_main(probes=self.late(self.HQ, ("a.b", "All", 70)), state=dict(saved))[0]
        b = self.run_main(probes=self.late(self.HQ, ("c.d", "Daily", 999), ("a.b", "All", 41)),
                          state=dict(saved))[0]
        self.assertEqual(a, b)

    def test_failed_or_deferred_reading_keeps_the_sighting(self):
        demo = self.wd.DEMO_SITE
        state = {"late_seen": [self.HQ, demo]}
        _, _, _, saved = self.run_main(probes={self.HQ: self.probe(self.HQ, late="ERR:x")},
                                       reset=lambda n: "pid 7: bash reset", state=state)
        self.assertEqual(saved["late_seen"], [demo, self.HQ])
        self.assertIn(f"OVERDUE CHECK FAILED {self.HQ}: can't read Scheduled Job Type "
                      "(details in the summary)", saved["last_problems"])

    def test_demo_restore_catch_up_does_not_alert(self):
        # the nightly golden restore brings back old last_execution values: late until the
        # scheduler's next tick runs the jobs, then healthy — one sighting, no alert
        demo = self.wd.DEMO_SITE
        problems, _, _, saved = self.run_main(probes=self.late(demo, ("frappe.email.queue.flush", "All", 900)))
        self.assertEqual((problems, saved["late_seen"]), ([], [demo]))
        problems, _, _, saved = self.run_main(state=saved)
        self.assertEqual((problems, saved["late_seen"]), ([], []))

    def test_unreadable_scheduler_state_keeps_the_sighting(self):
        for sched in ("ERR:(2013, 'Lost connection')", None):
            probe = self.probe(self.SBL, sched=sched, late={"dormant": False, "jobs": []})
            _, _, _, saved = self.run_main(probes={self.SBL: probe}, state={"late_seen": [self.SBL]})
            self.assertEqual(saved["late_seen"], [self.SBL], sched)
            self.assertIn(f"OVERDUE CHECK FAILED {self.SBL}: can't read Scheduled Job Type "
                          "(details in the summary)", saved["last_problems"])

    def test_scheduler_off_is_not_late(self):
        probes = {self.SBL: self.probe(self.SBL, sched=False,
                                       late={"dormant": False, "jobs": [["x.y", "All", 900]]})}
        problems, _, _, saved = self.run_main(probes=probes, state={"late_seen": [self.SBL]})
        self.assertFalse([p for p in problems if "OVERDUE" in p])
        self.assertEqual(saved["late_seen"], [])

    def test_roster_last_row_wins(self):
        with open(self.tsv, "a") as fh:  # sbl deleted after its active row
            fh.write(f"y\t{self.SBL}\towner@example.com\tbusiness\tdeleted\n")
        probes = {self.SBL: None}  # would read PROBE FAILED if sbl were still probed
        problems, _, _, saved = self.run_main(probes=probes, state={"late_seen": [self.SBL]})
        self.assertEqual(problems, [])
        self.assertEqual(saved["late_seen"], [])

    def test_stopped_worker_container_alerts(self):
        problems, _, _, _ = self.run_main(stopped=("nexum-queue-long-1",))
        self.assertEqual(problems, ["CONTAINER nexum-queue-long-1: not running"])

    def test_unknown_email_count_alerts_with_stable_text_and_no_heartbeat(self):
        signatures = []
        for value in ("ERR:connection 1", "ERR:connection 2", None, True, -1):
            with self.subTest(value=value), patch.object(self.wd, "FORCE_HEARTBEAT", True):
                problems, _, _, _ = self.run_main(probes={self.HQ: self.probe(self.HQ, stuck=value)}, state={})
                self.assertTrue(any(p.startswith("EMAIL QUEUE") for p in problems), problems)
                self.assertFalse(any("all green" in mail[1] for mail in self.emails))
                signatures.append(problems)
        self.assertTrue(all(p == signatures[0] for p in signatures))

    def test_unknown_worker_retains_failure_and_alerts_on_second_unknown(self):
        svc = "nexum-billing-worker.service"
        read = lambda unit: None if unit == svc else ("success", "0")
        with patch.object(self.wd, "FORCE_HEARTBEAT", True):
            first, _, _, saved = self.run_main(unit_read=read, state={"failed_units_seen": [svc]})
            self.assertEqual(saved["failed_units_seen"], [svc])
            self.assertEqual(first, [])  # one unreadable worker snapshot is a transient
            self.assertFalse(self.emails, "An unknown snapshot must suppress the forced heartbeat")
            second, _, _, saved = self.run_main(unit_read=read)
            self.assertTrue(any("WORKER CHECK FAILED" in p and svc in p for p in second), second)
            third, _, _, saved = self.run_main(unit_read=read)
            self.assertEqual(second, third)
            self.assertFalse(self.emails, "The same unknown must deduplicate")
            read_failed = lambda unit: ("exit-code", "1") if unit == svc else ("success", "0")
            failed, _, _, _ = self.run_main(unit_read=read_failed)
            self.assertTrue(any(p.startswith("WORKER FAILING " + svc) for p in failed))
            healthy, _, _, saved = self.run_main()
            self.assertEqual(healthy, [])
            self.assertEqual(saved["failed_units_seen"], [])

    def test_failed_or_malformed_crm_read_retains_both_sightings(self):
        initial = {"provisioning_seen": ["synthetic-provisioning"], "approved_seen": ["synthetic-approved"]}
        texts = []
        # Empty stdout with rc=0 is bench's normal serialization of [].
        for code, output in ((1, ""), (1, "[]"), (0, "null"), (0, "{}"),
                             (0, '[{"name":"x"}]'), (0, 'not json')):
            with self.subTest(code=code, output=output), patch.object(self.wd, "FORCE_HEARTBEAT", True):
                def command(args, **kw):
                    if "execute" in args:
                        return types.SimpleNamespace(returncode=code, stdout=output, stderr="synthetic failure")
                problems, _, _, saved = self.run_main(command_effect=command, state=initial)
                for key in initial:
                    self.assertEqual(saved[key], initial[key])
                self.assertTrue(any(p.startswith("provisioning-leads check FAILED") for p in problems))
                self.assertFalse(any("all green" in mail[1] for mail in self.emails))
                texts.append(problems)
        self.assertTrue(all(p == texts[0] for p in texts))
        _, _, _, saved = self.run_main(state=initial)  # an explicit successful [] is a recovery
        self.assertEqual((saved["provisioning_seen"], saved["approved_seen"]), ([], []))

    def test_command_timeouts_still_email_preexisting_problems(self):
        predicates = (
            lambda args: args[:2] == ["systemctl", "is-active"],
            lambda args: args[0] == "df",
            lambda args: args[:2] == ["docker", "ps"],
            lambda args: "console" in args,
            lambda args: "execute" in args,
        )
        for i, predicate in enumerate(predicates):
            signatures = []
            for timeout in (7, 13):
                with self.subTest(command=i, timeout=timeout):
                    def command(args, **kw):
                        if predicate(args):
                            raise subprocess.TimeoutExpired(args, timeout)
                    problems, _, _, _ = self.run_main(command_effect=command, state={},
                                                       probes={self.HQ: self.probe(self.HQ, setup=False)})
                    self.assertTrue(problems)
                    self.assertEqual(len(self.emails), 1)
                    self.assertTrue(any("FAILED" in p or "could not read" in p for p in problems))
                    if i != 3:
                        self.assertTrue(any("SETUP INCOMPLETE" in p for p in problems))
                    signatures.append(problems)
            self.assertEqual(*signatures, "Timeout detail must not change the alert signature")

    def test_process_and_asset_timeouts_are_reported_without_aborting_mail(self):
        def timeout(*args):
            raise subprocess.TimeoutExpired(["synthetic-command"], 30)
        for kwargs in ({"reset": timeout}, {"asset_read": timeout}):
            with self.subTest(helper=next(iter(kwargs))):
                problems, heals, _, _ = self.run_main(**kwargs, state={}, stopped=("nexum-db-1",))
                self.assertIn("CONTAINER nexum-db-1: not running", problems)
                self.assertEqual(heals, [])
                self.assertEqual(len(self.emails), 1)

    def test_deferred_or_unknown_checks_withhold_all_green_heartbeat(self):
        def busy_map(args, **kw):
            if args[-1] == "--check":
                return types.SimpleNamespace(returncode=3, stdout="", stderr="")
        for options in ({"reset": lambda n: "demo reset running"}, {"command_effect": busy_map},
                        {"asset_read": lambda site: None}):
            with self.subTest(check=next(iter(options))), patch.object(self.wd, "FORCE_HEARTBEAT", True):
                self.run_main(**options, state={})
                self.assertFalse(any("all green" in mail[1] for mail in self.emails))

    def test_unknown_asset_alerts_only_on_second_run_and_recovers(self):
        for failure in (None, subprocess.TimeoutExpired(["curl"], 30), RuntimeError("curl exited 28")):
            with self.subTest(failure=failure), patch.object(self.wd, "FORCE_HEARTBEAT", True):
                def asset(site):
                    if site != self.HQ:
                        return True
                    if isinstance(failure, Exception):
                        raise failure
                    return failure
                first, heals, _, saved = self.run_main(asset_read=asset, state={})
                self.assertEqual(first, [])
                self.assertEqual(self.emails, [], "First unknown must withhold both alert and heartbeat")
                self.assertEqual(heals, [])
                self.assertEqual(saved["unknown_assets_seen"], [self.HQ])
                second, _, _, _ = self.run_main(asset_read=asset)
                self.assertEqual(second, [f"ASSET CHECK FAILED {self.HQ}: could not read the CSS bundle reference"])
                self.assertEqual(len(self.emails), 1)
                third, _, _, _ = self.run_main(asset_read=asset)
                self.assertEqual(second, third)
                self.assertEqual(self.emails, [], "Persistent unknowns must deduplicate")
                healthy, _, _, saved = self.run_main()
                self.assertEqual(healthy, [])
                self.assertEqual(saved["unknown_assets_seen"], [])
                self.assertTrue(any("all green" in mail[1] for mail in self.emails))

    def test_unknown_asset_sightings_are_per_site_and_reset_after_recovery(self):
        with patch.object(self.wd, "FORCE_HEARTBEAT", True):
            for site in (self.HQ, self.SBL, self.HQ):
                problems, _, _, saved = self.run_main(asset_read=lambda candidate: None if candidate == site else True)
                self.assertEqual(problems, [])
                self.assertEqual(saved["unknown_assets_seen"], [site])
                self.assertEqual(self.emails, [])

    def test_worker_command_timeout_keeps_history_until_explicit_success(self):
        real_unit_read = self.wd.unit_last_run
        svc = "nexum-billing-worker.service"
        def command(args, **kw):
            if args[:2] == ["systemctl", "show"]:
                if args[2] == svc:
                    raise subprocess.TimeoutExpired(args, 30)
                return types.SimpleNamespace(returncode=0, stdout="Result=success\nExecMainStatus=0\n", stderr="")
        for _ in range(2):
            _, _, _, saved = self.run_main(unit_read=real_unit_read, command_effect=command,
                                           state={"failed_units_seen": [svc]} if _ == 0 else None)
            self.assertEqual(saved["failed_units_seen"], [svc])
        self.assertTrue(any(p.startswith("WORKER CHECK FAILED " + svc) for p in saved["last_problems"]))


class TestAlertKey(unittest.TestCase):
    """WATCHDOG-DEDUP-01: the de-dupe identity masks readings that move while a fault persists."""

    @classmethod
    def setUpClass(cls):
        cls.wd = _load_watchdog()

    def test_moving_readings_are_masked(self):
        key = self.wd.alert_key
        for a, b in (("NIGHTLY BACKUP: last success 29h ago", "NIGHTLY BACKUP: last success 30h ago"),
                     ("TRIAL LIFECYCLE: last success 27h ago", "TRIAL LIFECYCLE: last success 140h ago"),
                     ("B2 BACKUP host-state: newest object 30h old (limit 26h)",
                      "B2 BACKUP host-state: newest object 31h old (limit 26h)"),
                     ("STALE ASSETS persist (heal attempted 0.5h ago, cooldown 6h): hq.nexumair.com",
                      "STALE ASSETS persist (heal attempted 5.5h ago, cooldown 6h): hq.nexumair.com"),
                     ("DISK /: 85% used (limit 85%)", "DISK /: 89% used (limit 85%)"),
                     ("DISK /: 90% used (limit 85%)", "DISK /: 94% used (limit 85%)"),
                     ("DISK /: 95% used (limit 85%)", "DISK /: 100% used (limit 85%)"),
                     ("EMAIL QUEUE hq.nexumair.com: 3 unsent/error emails older than 1h",
                      "EMAIL QUEUE hq.nexumair.com: 12 unsent/error emails older than 1h"),
                     ("BILLING QUEUE check FAILED on hq (ERR:(2013, 'Lost connection')) — can't tell whether "
                      "Xendit events are being consumed; check `journalctl -u nexum-billing-worker`",
                      "BILLING QUEUE check FAILED on hq (ERR:timeout) — can't tell whether "
                      "Xendit events are being consumed; check `journalctl -u nexum-billing-worker`")):
            with self.subTest(a=a):
                self.assertNotEqual(a, b)
                self.assertEqual(key(a), key(b))
                self.assertEqual(self.wd.problem_set_key([a]), self.wd.problem_set_key([b]))

    def test_problem_identity_is_kept(self):
        key = self.wd.alert_key
        for a, b in (("NIGHTLY BACKUP: last success 29h ago", "TRIAL LIFECYCLE: last success 29h ago"),
                     ("NIGHTLY BACKUP: last success 29h ago", "NIGHTLY BACKUP: no successful run recorded"),
                     ("B2 BACKUP hq.nexumair.com: newest object 30h old (limit 26h)",
                      "B2 BACKUP sbl.nexumair.com: newest object 30h old (limit 26h)"),
                     ("B2 BACKUP host-state: newest object 30h old (limit 26h)",
                      "B2 BACKUP host-state: no objects found (or listing failed)"),
                     ("DISK /: 90% used (limit 85%)", "DISK /mnt/tenant-files: 90% used (limit 85%)"),
                     ("EMAIL QUEUE hq.nexumair.com: 3 unsent/error emails older than 1h",
                      "EMAIL QUEUE sbl.nexumair.com: 3 unsent/error emails older than 1h"),
                     ("SITE https://hq.nexumair.com: HTTP Error 502: Bad Gateway",
                      "SITE https://hq.nexumair.com: HTTP Error 500: Internal Server Error"),
                     ("BILLING EVENTS UNPROCESSED >45min on hq: BE-0001 (paid)",
                      "BILLING EVENTS UNPROCESSED >45min on hq: BE-0002 (paid)")):
            with self.subTest(a=a):
                self.assertNotEqual(key(a), key(b))
        for low, high in ((89, 90), (94, 95), (85, 99)):
            with self.subTest(low=low, high=high):
                self.assertNotEqual(key(f"DISK /: {low}% used (limit 85%)"), key(f"DISK /: {high}% used (limit 85%)"),
                                    "a disk reading's severity band is identity (lead ruling R3)")
        self.assertNotEqual(self.wd.problem_set_key(["DISK /: 90% used (limit 85%)"]),
                            self.wd.problem_set_key(["DISK /: 90% used (limit 85%)", "SCHEDULER x: disabled"]))


class TestAlertDedup(unittest.TestCase):
    """WATCHDOG-DEDUP-01 end to end through main(): one mail per fault per ALERT_REMIND_H while only
    its readings move, an immediate mail when the set changes, one all-clear when it resolves, and
    no extra mail on the first run against a state file written by the deployed (v234) watchdog."""

    HQ, SBL = TestMainOrchestration.HQ, TestMainOrchestration.SBL
    setUpClass = TestMainOrchestration.__dict__["setUpClass"]
    setUp = TestMainOrchestration.setUp
    tearDown = TestMainOrchestration.tearDown
    probe = TestMainOrchestration.probe
    run_main = TestMainOrchestration.run_main

    @staticmethod
    def backup(hours):
        def fresh(path, marker):
            if path.endswith("nexum-backup.log") and hours is not None:
                return False, f"last success {hours}h ago"
            return True, "ok (1h ago)"
        return fresh

    @staticmethod
    def disk(pct):
        def command(args, **kw):
            if args[0] == "df" and args[-1] == "/":
                return types.SimpleNamespace(stdout=f"Use%\n {pct}%\n", stderr="", returncode=0)
        return command

    def saved_state(self):
        with open(self.state_path) as fh:
            return json.load(fh)

    def age_last_alert(self, hours):
        state = self.saved_state()
        state["last_alert"] -= hours * 3600
        return state

    def quiet(self):
        """State whose weekly heartbeat is not due (the tests must not depend on the weekday)."""
        return {"last_heartbeat": time.time()}

    def test_same_fault_with_growing_hours_mails_once_then_after_remind_interval(self):
        self.run_main(fresh=self.backup(27), state=self.quiet())
        self.assertEqual(len(self.emails), 1)
        self.assertIn("1 problem(s)", self.emails[0][1])
        self.assertIn("last success 27h ago", self.emails[0][2])  # the mail keeps the real reading
        for hours in (28, 29, 33):
            self.run_main(fresh=self.backup(hours))
            self.assertEqual(self.emails, [], f"{hours}h: the same fault must not mail again")
        self.run_main(fresh=self.backup(34), state=self.age_last_alert(self.wd.ALERT_REMIND_H))
        self.assertEqual(len(self.emails), 1, "an unchanged fault re-mails every ALERT_REMIND_H")
        self.assertIn("last success 34h ago", self.emails[0][2])

    def test_b2_age_growing_on_every_target_stays_one_mail(self):
        ages = iter((30, 31, 32))
        for run in range(3):
            age = next(ages)
            problems, _, _, _ = self.run_main(b2_age=lambda tgt: age, state=self.quiet() if run == 0 else None)
            self.assertTrue(all("newest object %dh old" % age in p for p in problems if p.startswith("B2")))
            self.assertEqual(len(self.emails), 1 if run == 0 else 0, run)

    def test_changed_problem_set_mails_at_once(self):
        self.run_main(fresh=self.backup(27), state=self.quiet())
        self.assertEqual(len(self.emails), 1)
        self.run_main(fresh=self.backup(28), command_effect=self.disk(90))
        self.assertEqual(len(self.emails), 1, "a new fault mails immediately")
        self.assertIn("2 problem(s)", self.emails[0][1])
        self.run_main(fresh=self.backup(29), command_effect=self.disk(91))
        self.assertEqual(self.emails, [], "both faults unchanged apart from their readings")
        self.run_main(fresh=self.backup(30))
        self.assertEqual(len(self.emails), 1, "a shrinking set is a changed set")
        body = self.emails[0][2]
        self.assertIn("Resolved since the last alert", body)
        self.assertIn("DISK /: 90% used", body)  # as it was alerted

    def test_disk_escalation_to_a_higher_band_mails_at_once(self):
        self.run_main(command_effect=self.disk(86), state=self.quiet())
        self.assertEqual(len(self.emails), 1)
        expected = ((88, 0), (92, 1), (93, 0), (94, 0), (97, 1), (99, 0))
        for pct, mails in expected:
            self.run_main(command_effect=self.disk(pct))
            self.assertEqual(len(self.emails), mails, f"{pct}%")
            if mails:
                self.assertIn(f"DISK /: {pct}% used", self.emails[0][2])

    def test_resolution_sends_exactly_one_all_clear(self):
        self.run_main(fresh=self.backup(27), state=self.quiet())
        self.assertEqual(len(self.emails), 1)
        problems, _, _, saved = self.run_main()
        self.assertEqual(problems, [])
        self.assertEqual(len(self.emails), 1)
        self.assertIn("all clear", self.emails[0][1])
        self.assertIn("NIGHTLY BACKUP: last success 27h ago", self.emails[0][2])
        self.assertNotIn("last_alert_sig", saved)
        self.assertNotIn("alerted", saved)
        self.run_main()
        self.assertEqual(self.emails, [], "the all-clear is sent once")
        self.run_main(fresh=self.backup(27))
        self.assertEqual(len(self.emails), 1, "after an all-clear the same fault mails at once")

    def test_unknown_or_deferred_run_keeps_the_alert_outstanding(self):
        self.run_main(fresh=self.backup(27), state=self.quiet())
        self.run_main(asset_read=lambda site: None if site == self.HQ else True)
        self.assertEqual(self.emails, [], "an unknown observation is not a recovery")
        self.run_main(reset=lambda n: "pid 7: bash reset")
        self.assertEqual(self.emails, [], "a deferred check is not a recovery")
        self.run_main()
        self.assertEqual(len(self.emails), 1)
        self.assertIn("all clear", self.emails[0][1])
        self.assertIn("NIGHTLY BACKUP: last success 27h ago", self.emails[0][2])

    def test_all_clear_stands_in_for_a_due_heartbeat(self):
        self.run_main(fresh=self.backup(27), state={})
        with patch.object(self.wd, "FORCE_HEARTBEAT", True):
            _, _, _, saved = self.run_main()
        self.assertEqual(len(self.emails), 1)
        self.assertIn("all clear", self.emails[0][1])
        self.assertIn("all green", self.emails[0][1])
        self.assertGreater(saved["last_heartbeat"], 0)

    def test_state_stays_readable_by_the_deployed_watchdog(self):
        _, _, _, saved = self.run_main(fresh=self.backup(27), stopped=("nexum-db-1",), state=self.quiet())
        raw = hashlib.sha256("\n".join(sorted(saved["last_problems"])).encode()).hexdigest()
        self.assertEqual(saved["last_alert_sig"], raw, "rollback: v234 compares the raw signature")
        self.assertEqual(saved["alerted"], {"sig": raw, "problems": saved["last_problems"]})

    def deployed_state(self, problems, alert_age_h=1.0):
        """A ~/.nexum-watchdog-state.json as the v234 watchdog leaves it after alerting `problems`."""
        problems = sorted(problems)
        return {"last_problems": problems, "last_alert": time.time() - alert_age_h * 3600,
                "last_alert_sig": hashlib.sha256("\n".join(problems).encode()).hexdigest(),
                "last_heartbeat": time.time(), "late_seen": [], "failed_units_seen": []}

    def test_first_run_on_the_deployed_state_format_does_not_spam(self):
        legacy = self.deployed_state(["NIGHTLY BACKUP: last success 29h ago"])
        _, _, _, saved = self.run_main(fresh=self.backup(30), state=legacy)
        self.assertEqual(self.emails, [], "29h -> 30h after the deploy is the same fault")
        self.assertEqual((saved["last_alert"], saved["last_alert_sig"]), (legacy["last_alert"], legacy["last_alert_sig"]))
        self.assertEqual(saved["alerted"], {"sig": legacy["last_alert_sig"], "problems": legacy["last_problems"]})
        self.run_main(fresh=self.backup(31))
        self.assertEqual(self.emails, [])
        self.run_main(fresh=self.backup(36), state=self.age_last_alert(self.wd.ALERT_REMIND_H))
        self.assertEqual(len(self.emails), 1)

    def test_deployed_state_resolution_names_the_resolved_problem(self):
        self.run_main(state=self.deployed_state(["NIGHTLY BACKUP: last success 29h ago"]))
        self.assertEqual(len(self.emails), 1)
        self.assertIn("all clear", self.emails[0][1])
        self.assertIn("NIGHTLY BACKUP: last success 29h ago", self.emails[0][2])

    def test_deployed_state_changed_set_or_remind_still_mails(self):
        legacy = self.deployed_state(["NIGHTLY BACKUP: last success 29h ago"])
        self.run_main(fresh=self.backup(30), command_effect=self.disk(90), state=legacy)
        self.assertEqual(len(self.emails), 1)
        self.run_main(fresh=self.backup(30), state=self.deployed_state(
            ["NIGHTLY BACKUP: last success 29h ago"], alert_age_h=self.wd.ALERT_REMIND_H))
        self.assertEqual(len(self.emails), 1)

    def test_deployed_state_after_an_unknown_run_keeps_exact_text_dedupe(self):
        # v234 empties last_problems on an unknown/deferred run but keeps last_alert_sig: the alerted set
        # can't be recovered, so exact texts de-dupe as before and a moved reading mails once.
        legacy = self.deployed_state(["CONTAINER nexum-db-1: not running"]) | {"last_problems": []}
        self.run_main(stopped=("nexum-db-1",), state=legacy)
        self.assertEqual(self.emails, [])
        legacy = self.deployed_state(["NIGHTLY BACKUP: last success 29h ago"]) | {"last_problems": []}
        self.run_main(fresh=self.backup(30), state=legacy)
        self.assertEqual(len(self.emails), 1)
        self.run_main(fresh=self.backup(31))
        self.assertEqual(self.emails, [], "recorded from here on: the next reading is the same fault")


class TestRunBudget(unittest.TestCase):
    """Run real orchestration/helpers with virtual time and fake external I/O."""

    def setUp(self):
        self.wd = _load_watchdog()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tsv = os.path.join(self.tmp.name, "tenants.tsv")
        self.state_path = os.path.join(self.tmp.name, "state.json")
        self.sites = ["hq.nexumair.com", "sbl.nexumair.com", self.wd.DEMO_SITE,
                      "budget-test.nexumair.com"]
        self.wall_start = time.time()

    def run_main(self, slow=lambda args: False, state=None, http_timeout=False, stale=False):
        wd = self.wd
        with open(self.tsv, "w") as stream:
            for site in self.sites[1:]:
                stream.write(f"t\t{site}\towner@example.com\tbusiness\tactive\n")
        if state is not None:
            with open(self.state_path, "w") as stream:
                json.dump(state, stream)
        self.elapsed = 0
        self.commands, self.urls, self.emails, self.saves = [], [], [], []
        probes = {s: {"sched": True, "setup": True, "stuck": 0, "maint": False,
                      "jobs": [], "late": {"dormant": False, "jobs": []},
                      "billing": [], "reconcile": []} for s in self.sites}
        fake = _FakeRun(wd, probes)
        real_save = wd._save_state

        def advance(seconds):
            self.elapsed += seconds

        def command(args, **kwargs):
            self.commands.append((list(args), kwargs["timeout"], self.elapsed))
            if slow(args):
                advance(kwargs["timeout"])
                raise subprocess.TimeoutExpired(args, kwargs["timeout"])
            if args[0] == "rclone":
                output = json.dumps([{"ModTime": wd.datetime.now(wd.timezone.utc).isoformat()}])
            elif args[:2] == ["systemctl", "show"]:
                output = "Result=success\nExecMainStatus=0\n"
            elif args[0] == "curl":
                output = ('<link href="/assets/frappe.bundle.TEST.css">' if args[-1].endswith("/login")
                          else "404" if stale else "200")
            else:
                return fake(args, **kwargs)
            return types.SimpleNamespace(returncode=0, stdout=output, stderr="")

        def urlopen(request, **kwargs):
            self.urls.append((request.full_url, kwargs["timeout"], self.elapsed))
            if http_timeout:
                advance(kwargs["timeout"])
                raise TimeoutError("synthetic HTTP timeout")
            return types.SimpleNamespace(status=200)

        def email(*args):
            self.emails.append((self.elapsed, args))
            advance(90)  # SMTP connect/TLS/auth/send still have time after checks stop

        def save(state):
            self.saves.append(self.elapsed)
            real_save(state)

        with patch.object(wd, "TSV_PATH", self.tsv), patch.object(wd, "STATE_PATH", self.state_path), \
                patch.object(wd.subprocess, "run", command), \
                patch.object(wd.urllib.request, "urlopen", urlopen), \
                patch.object(wd, "log_fresh", lambda *a: (True, "ok (1h ago)")), \
                patch.object(wd, "load_config", lambda: {}), \
                patch.object(wd, "send_email", email), patch.object(wd, "_save_state", save), \
                patch.object(wd, "log", lambda *a: None), patch.object(wd, "FORCE_HEARTBEAT", True), \
                patch.object(wd.time, "monotonic", lambda: 123456.0 + self.elapsed), \
                patch.object(wd.time, "time", lambda: self.wall_start - self.elapsed), \
                patch.object(wd.time, "sleep", advance):
            wd.main()
        with open(self.state_path) as stream:
            return json.load(stream)

    def assert_finalized_in_budget(self, saved):
        self.assertEqual(len(self.emails), 1)
        self.assertLessEqual(self.emails[0][0], 20 * 60, "Checks spent the alert/state reserve")
        self.assertLess(self.saves[-1], 25 * 60, "State missed the systemd unit deadline")
        self.assertTrue(saved["last_alert_sig"])
        body = self.emails[0][1][2]
        self.assertIn("WATCHDOG BUDGET EXHAUSTED", body)
        self.assertIn("unknown", body.lower())
        self.assertNotIn("all green", self.emails[0][1][1])
        return body

    def test_sequential_timeouts_reserve_alert_and_state_and_name_skipped_checks(self):
        initial = {"maint_since": {self.sites[1]: self.wall_start - 3 * 3600},
                   "late_seen": [self.sites[1]], "billing_backlog_seen": ["event-1"],
                   "provisioning_seen": ["lead-1"], "approved_seen": ["lead-2"],
                   "last_problems": [f"EMAIL QUEUE {self.sites[1]}: 1 unsent/error emails older than 1h"]}
        saved = self.run_main(state=initial, slow=lambda args: args[0] == "rclone"
                             or args[:2] == ["docker", "ps"] or "console" in args)
        body = self.assert_finalized_in_budget(saved)
        self.assertEqual(len([c for c in self.commands if c[0][0] == "rclone"]), 6)
        probes = [c for c in self.commands if "console" in c[0]]
        self.assertEqual(len(probes), 1)
        self.assertEqual(probes[0][1], 90)  # 1080s rclone + 30s docker ps leaves 90s
        for label in (f"site health {self.sites[1]}", f"HTTP https://{self.sites[1]}",
                      "fallback map", "provisioning leads", f"assets {self.sites[1]}"):
            self.assertIn(label, body)
        for key in initial.keys() - {"last_problems"}:
            self.assertEqual(saved[key], initial[key], key)
        self.assertIn(initial["last_problems"][0], saved["last_problems"])
        self.assertEqual(self.urls, [], "No HTTP request may start after the check deadline")

    def test_budget_skips_keep_worker_and_asset_unknown_sightings_until_recovery(self):
        self.sites += [f"budget-{i}.nexumair.com" for i in range(3)]
        svc = "nexum-billing-worker.service"
        initial = {"failed_units_seen": [svc], "unknown_assets_seen": [self.sites[1]]}
        slow = lambda args: args[0] == "rclone"
        first = self.run_main(slow=slow, state=initial)
        body = self.assert_finalized_in_budget(first)
        self.assertIn(f"worker {svc}", body)
        self.assertIn("B2 host-state", body)
        self.assertEqual(first["failed_units_seen"], [svc])
        self.assertIn(svc, first["unknown_units_seen"])
        self.assertEqual(first["unknown_assets_seen"], sorted(self.sites))
        self.assertFalse(any(p.startswith("WORKER CHECK FAILED") for p in first["last_problems"]))
        self.assertIn(f"ASSET CHECK FAILED {self.sites[1]}: could not read the CSS bundle reference",
                      first["last_problems"])
        second = self.run_main(slow=slow)
        self.assertTrue(any(p.startswith(f"WORKER CHECK FAILED {svc}") for p in second["last_problems"]))
        third = self.run_main(slow=slow)
        self.assertEqual(third["last_problems"], second["last_problems"])
        self.assertEqual(self.emails, [], "Persistent budget exhaustion must de-duplicate")
        healthy = self.run_main()
        self.assertEqual(healthy["last_problems"], [])
        self.assertEqual(healthy["failed_units_seen"], [])
        self.assertEqual(healthy["unknown_units_seen"], [])
        self.assertEqual(healthy["unknown_assets_seen"], [])
        self.assertIn("all green", self.emails[0][1][1])

    def test_http_checks_share_the_remaining_command_budget(self):
        saved = self.run_main(http_timeout=True, slow=lambda args: args[0] == "rclone"
                             or args[:2] == ["docker", "ps"])
        self.assert_finalized_in_budget(saved)
        self.assertEqual(self.urls[-1][1], 10)
        self.assertFalse(any(c[0][0] == "curl" for c in self.commands))

    def test_budget_limits_asset_recovery_and_reserves_frontend_restart(self):
        saved = self.run_main(stale=True, slow=lambda args: args[:2] == ["docker", "restart"])
        self.assert_finalized_in_budget(saved)
        restarts = [c for c in self.commands if c[0][:2] == ["docker", "restart"]]
        self.assertEqual([c[0][2] for c in restarts], ["nexum-backend-1", "nexum-frontend-1"])
        self.assertLess(restarts[0][1], 600)
        self.assertEqual(restarts[1][1], 600)

        # With too little time left to guarantee cleanup, don't begin a heal or
        # spend its six-hour cooldown. The next run must be able to try again.
        saved = self.run_main(stale=True, slow=lambda args: args[0] == "rclone", state={"last_heal": 0})
        self.assert_finalized_in_budget(saved)
        self.assertFalse(any(c[0][:2] == ["docker", "restart"] for c in self.commands))
        self.assertEqual(saved["last_heal"], 0)


class TestCommandBounds(unittest.TestCase):
    def test_every_subprocess_has_a_timeout_and_unit_finishes_before_next_tick(self):
        wd = _load_watchdog()
        with open(wd.__file__) as stream:
            tree = ast.parse(stream.read())
        for call in ast.walk(tree):
            if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                    and isinstance(call.func.value, ast.Name) and call.func.value.id == "subprocess"
                    and call.func.attr == "run"):
                self.assertTrue(any(k.arg == "timeout" for k in call.keywords), f"line {call.lineno}")
        with open(os.path.join(os.path.dirname(wd.__file__), "nexum-watchdog.service")) as stream:
            unit = stream.read()
        import re
        match = re.search(r"^TimeoutStartSec=(\d+)([sm]?)$", unit, re.MULTILINE)
        self.assertIsNotNone(match)
        seconds = int(match[1]) * (60 if match[2] == "m" else 1)
        self.assertTrue(0 < seconds < 1800)
        self.assertTrue(0 < wd.CHECK_BUDGET_S <= seconds - 3 * 60)


class TestRoster(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wd = _load_watchdog()

    def roster(self, *rows):
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False) as fh:
            fh.write("".join(rows))
        try:
            return self.wd.read_roster(fh.name)
        finally:
            os.unlink(fh.name)

    def test_last_row_per_site_wins(self):
        self.assertEqual(self.roster("t\ta.example\tp\te\tpaid\n", "t\tb.example\tp\te\tdeleted\n",
                                     "t\ta.example\tp\te\tdeleted\n", "t\tb.example\tp\te\ttrial\n"),
                         {"a.example": "deleted", "b.example": "trial"})

    def test_short_rows_skipped_and_missing_file_empty(self):
        self.assertEqual(self.roster("t\ta.example\tp\tpaid\n", "\n"), {})
        self.assertEqual(self.wd.read_roster("/nonexistent/tenants.tsv"), {})

    def test_matches_deploy_sh_reading(self):
        # deploy.sh: awk -F'\t' 'NF >= 5 {last[$2] = $5}' — a sixth column doesn't change $5
        self.assertEqual(self.roster("t\ta.example\tp\te\tpaid\textra\n"), {"a.example": "paid"})


class TestLateJobs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wd = _load_watchdog()

    def late(self, *jobs, dormant=False):
        return [j[0] for j in self.wd.late_jobs({"dormant": dormant, "jobs": [list(j) for j in jobs]})]

    def test_grace_by_frequency(self):
        for freq, grace in (("All", 30), ("Cron", 30), ("Hourly", 90), ("Hourly Long", 90),
                            ("Hourly Maintenance", 90), ("Daily", 360), ("Daily Long", 360),
                            ("Weekly", 720), ("Monthly Long", 720), ("Yearly", 720)):
            self.assertEqual(self.late(("m", freq, grace)), [], freq)
            self.assertEqual(self.late(("m", freq, grace + 1)), ["m"], freq)

    def test_dormant_site_runs_jobs_daily(self):
        self.assertEqual(self.late(("m", "All", 600), dormant=True), [])
        self.assertEqual(self.late(("m", "All", 26 * 60 + 1), dormant=True), ["m"])

    def test_malformed_raises_not_healthy(self):
        for bad in (None, "ERR:(2013, 'Lost connection')", {"jobs": []}, {"dormant": False},
                    {"dormant": "no", "jobs": []}, {"dormant": False, "jobs": [["m", "All"]]},
                    {"dormant": False, "jobs": [["m", "All", "5"]]}):
            with self.assertRaises(ValueError, msg=str(bad)):
                self.wd.late_jobs(bad)

    def test_findings_texts_are_fixed(self):
        site = "hq.nexumair.com"
        texts = {tuple(self.wd.late_findings(site, {"sched": True, "late": err})[1])
                 for err in ("ERR:a", "ERR:b", None)}
        self.assertEqual(texts, {(f"OVERDUE CHECK FAILED {site}: can't read Scheduled Job Type "
                                  "(details in the summary)",)})
        late, problems, summary = self.wd.late_findings(
            site, {"sched": True, "late": {"dormant": False, "jobs": [["a.b", "All", 31], ["c.d", "All", 3]]}})
        self.assertEqual((late, problems), ([("a.b", "All", 31)], []))
        self.assertTrue(any("a.b" in s for s in summary))


class TestProbeSource(unittest.TestCase):
    def test_probe_compiles(self):
        # the probe is a string exec'd inside `bench console`; a syntax slip would only show
        # on the host as PROBE FAILED on every site
        wd = _load_watchdog()
        compile(wd.PROBE_SRC, "PROBE_SRC", "exec")
        for field in ('out["jobs"]', 'out["maint"]', 'out["reconcile"]', 'out["late"]'):
            self.assertIn(field, wd.PROBE_SRC)


if __name__ == "__main__":
    unittest.main()
