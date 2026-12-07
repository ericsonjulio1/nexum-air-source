# v16-prod-234

Deployed and verified on 4 December 2026 (Pacific/Port_Moresby, 01:59; 3 December
15:59 UTC). Replaced by v16-prod-235 on 7 December 2026 (10:31 UTC).

**This recipe was published late, on 7 December 2026, after v234 had been
replaced.** While v234 was live, the public offer and this mirror still named
v233. The recipe below is the exact one that built the v234 image; it is
published so that the Corresponding Source of every version we ran is on record.
The current release is [v16-prod-235](../v16-prod-235/README.md).

A framework release built on the exact v233 image
(`sha256:15f816d130f5c2101186d9f3bf874916f7ecdae7eaa26d1a085ecfc409bc06b5`):
Frappe moves from 16.61.0 to **16.62.0**. ERPNext 16.61.0, HRMS 16.60.1, CRM
16.5.1, Helpdesk 16.2.2, Insights 3.51.0, Gameplan 0.1.41, Drive 0.4.4, Payments
16.0.2 and the Print Designer and Telephony development heads keep their v233
pins and are re-extracted and re-verified unchanged. No app is added or renamed.

As in v231 to v233, every bundled upstream application is rebuilt from its
pinned upstream source. No upstream application is retained from the base
image, so this recipe needs no `retained-pristine/` files.

Branding is `3e2e5fbfb90f1d5ae13386f19ddbcde0f933e229`, unchanged from v232 and
v233; the branding runtime package at the top of this mirror was that commit
while v234 ran (sync `a708da6`). Private EAM is
`001c78817793208411a1979fb31798c1a755c2f4`, a test-only change on top of v233's
`979506ab0494` (its test stubs pass the new `tabMCP Access Role` table through);
no EAM runtime file changed.

The deployed image is `ericsonjulio/erpnext:v16-prod-234`,
`sha256:e7931526014e1bd0869aa4c1b4400775330857f0de125ee3f66e02c26540a543`.

## Licences

| Licence | Applications |
|---|---|
| AGPLv3 | CRM, Drive, Gameplan, Helpdesk, Insights, Print Designer, Telephony |
| GPLv3 | ERPNext, HRMS |
| MIT | Frappe, Payments, `my_branding` (ours), EAM (ours, private) |

`my_branding` links to and modifies AGPLv3 applications at runtime, so the
deployed combination is offered under AGPLv3 §13. `manifest.json` records every
application's repository, version, commit and the SHA-256 of the archive the
build used.

## What changed upstream

- **Frappe 16.62.0** (`3a3434b95006c233d69641258436151c1b7a244c`, the
  version-16 head). It adds the MCP Access Role child table (System Settings
  gains `additional_mcp_roles`), three migration patches, and a new
  requirement, `sqlglot~=30.16.0`, in its `pyproject.toml` (see *Python
  dependencies*). Twelve of our Frappe overlay rows were rebased onto the
  16.62.0 bytes, one verify-only guard was re-hashed and one row is new (below).

## Python dependencies

v234 changes no Python dependency: the environment keeps the same 267 pinned
PyPI distributions as v233. Frappe 16.62.0 asks for `sqlglot~=30.16.0`, but
Insights 3.51.0 requires `sqlglot~=30.22.0` and the lock already holds sqlglot
30.22.0, so our Frappe `pyproject.toml` overlay states `sqlglot~=30.22.0` (Frappe
imports sqlglot only in its SQLite backend). That keeps the single `uv pip check`
in the build passing without a new wheel.
`context/v234-tools/python-security-v234.lock` is byte-identical to
`python-security-v233.lock` (v233's after-lock), `python-delta-wheels.json` lists
no wheel and `python-delta-wheels.lock` is empty. The editable app installs run
offline with `--no-deps`, and `context/v234-tools/verify-dependencies.py` proves
before and after the build that the environment equals the lock. `prepare.py`
downloads no wheel and writes no `wheels/` directory, exactly like the real build
context. The Dockerfile keeps `ORT_DISABLE_TELEMETRY=1` and
`LITELLM_LOCAL_MODEL_COST_MAP=True`.

## Modifications

`context/v234-tools/source-overlays.json` lists all 55 guarded files with the
SHA-256 of the pinned upstream file and of our version; the patched files are
in `context/v234-tools/source-overlay/`. `apply-source.py` refuses to run unless
every target is exactly the upstream file or exactly our version, and verifies
the result again inside the image. 16 of the 55 rows are verify-only guards:
the pinned upstream file already contains a fix we used to backport, and the
build proves it is still there. The other 39 change the upstream file.

Compared with v233's 54 rows, 41 are unchanged byte for byte, 13 are rewritten
and **1 is new**:

- **New: Frappe** (MIT) `frappe/flow/lib/model.py`: Flow's `is_enabled()` returns
  False while the site does not set `enable_flow`. Without it, the desk boot's
  `flow_enabled`, the `frappe.flow.api.is_enabled` API and CRM 16.5.1's "Ask
  Flow" (which calls `frappe.flow.is_enabled`) could read Flow as available on
  sites that never opted in. This extends the Flow opt-in (modification 11 in
  `SOURCES.md`; modification 16 is this row).
- **Rebased onto Frappe 16.62.0, behaviour unchanged** (ten merged cleanly with a
  three-way merge): `app.py`, `cache_manager.py`, `client.py`,
  `core/doctype/system_settings/system_settings.json`,
  `flow/knowledge/ingest.py`, `patches.txt`, `utils/print_format.py`,
  `website/doctype/web_form/web_form.py`, `www/studio.py` and `pyproject.toml`
  (which now also states `sqlglot~=30.22.0`, above). Two were rebased by hand:
  `desk/doctype/sidebar/sidebar.py` keeps upstream's new case-insensitive
  Module Def check and re-applies our code-only-module clause as its own early
  return; `flow/launcher.py` keeps upstream's new `is_enabled()`/`can_connect()`
  condition with our `enable_flow` guard still first.
- **Verify-only guard re-hashed:** `integrations/oauth2.py` changed upstream only
  for MCP (a client may not mix the `mcp` scope with others, and the
  protected-resource metadata names the MCP resource); the security markers
  still hold.

The `set_value` standard-field guard (GHSA-2c6h-wv85-fxvj) is still not fixed
upstream in 16.62.0, so `client.py` keeps our backport.

All modifications, by application:

- **CRM** (AGPLv3): `frontend/index.html` maps the remote Frappe Pulse
  telemetry client to the local no-op module
  `frontend/public/nexum-pulse-client-noop.js` (new file);
  `Dashboard/DashboardItem.vue` adds the suite's report-card classes;
  `frontend/src/composables/appMenu.js` shows the suite's single ERP entry
  instead of "Desk" (hidden when ERPNext is installed, otherwise titled "ERP"
  with the suite's ERP icon); `crm/hooks.py` declares its `app_logo_url` (the
  CRM launcher logo), so Insights shows it on CRM's dashboards.
- **Drive** (AGPLv3): `frontend/src/resources/permissions.js` shows the ERP
  entry instead of "Desk"; `package.json` builds with the pinned pnpm 10.34.9;
  `drive/install.py` runs `after_install`'s full-text index `ALTER TABLE`
  through `frappe.db.sql_ddl` (commit first, same SQL).
- **Helpdesk** (AGPLv3): `desk/src/composables/useApps.ts` shows the ERP entry
  instead of "Desk"; `desk/src/components/ChartCardBase.vue` adds the report-card
  classes; `desk/yarn.lock` is the frozen frontend lock.
- **Insights** (AGPLv3): `frontend/src2/components/UserDropdown.vue` adds the
  suite Apps menu and Appearance choice and shows the branded Insights icon in
  the sidebar; `frontend/src2/charts/components/ChartChrome.vue` adds the
  report-card class and padding.
- **Print Designer** (AGPLv3): `pdf_generator/pdf.py` resolves the PDF
  generator with Frappe's own format/builder/site precedence, including POST
  parameters.
- **HRMS** (GPLv3): `roster/src/components/NavBar.vue` relabels "Switch to
  Desk" as "Switch to ERP".
- **ERPNext** (GPLv3): `stock/doctype/delivery_trip/delivery_trip.py` escapes
  Contact fields stored as HTML, requires write permission for the contact
  fallback and customer notification, and renders notification templates with
  restricted globals; `islands/yarn.lock` is a frozen frontend lock.
- **Frappe** (MIT): `client.py` (the `set_value` standard-field guard,
  GHSA-2c6h-wv85-fxvj); `cache_manager.py` (sidebar links of untagged
  doctypes and pages stay visible to non-Administrator users);
  `desk/doctype/sidebar/sidebar.py` (code-only modules never collide with
  sidebar names); `public/js/frappe/widgets/chart_widget.js` (a replaced or
  empty-state chart is released); `utils/print_format.py` and
  `tests/test_bulk_pdf_limits.py` (bulk-PDF options are validated, and a PDF
  password only encrypts the merged file); `website/doctype/web_form/web_form.py`
  (an authorized Web Form attachment saves); `system_settings.json` and
  `patches.txt` (MCP stays off by default and after migration);
  `pyproject.toml` (exact GitPython 3.2.1 and Pillow 13.0.0, and
  `sqlglot~=30.22.0` instead of upstream's `~=30.16.0`; upstream's
  `plutoprint~=0.23.0` kept); `ui/yarn.lock` (frozen lock); `app.py` (a site in
  maintenance mode answers every request with "Session Stopped" (503) unless it
  explicitly sets `allow_reads_during_maintenance`);
  `studio/doctype/studio_app/studio_app.py` (`get_vite_dev_server_port` treats a
  missing `webserver_port` as bench's 8000, so Studio app pages such as
  Helpdesk's `/help` portal render on production benches).
- **Frappe Flow and Studio are opt-in** (MIT): nine overlays
  (`flow/api/guest.py`, `flow/daemon/lifecycle.py`, `flow/knowledge/ingest.py`,
  `flow/launcher.py`, new in v234 `flow/lib/model.py`, `utils/modules.py`,
  `utils/user.py`, `www/flow/index.py`, `www/studio.py`) keep them off unless a
  site sets `enable_flow`: no Flow server, secret, vector store, launcher,
  navigation entry, `/flow` or `/studio` page; the guest Flow chat API (start,
  send, entries, can_stream) refuses every call; and `is_enabled()` reads False,
  so no client offers Flow. Studio apps such as Helpdesk's `/help` portal still
  render.

Retired rows' old artifacts (v232 and earlier) stay in `source-overlay/`
because the build copied that directory whole; `apply-source.py` reads only the
listed rows.

Build-time patchers outside the overlays (unchanged from v233 byte for byte,
except that `patchers/security/manifest.json` records the 16.62.0 review of the
`oauth2.py` and `client.py` entries):

- `patch-installed-dependencies.py` with `patchers/patch-dependencies.py`
  gives each frappe-charts chart its own component configuration in the
  installed package (MIT), so the last chart drawn on a page no longer owns
  every other chart's callbacks. The reviewed package hashes are in
  `patchers/frappe-charts-reviewed.json`.
- `patchers/security/apply.py --verify` checks the 17 security entries in
  `patchers/security/manifest.json` (advisories listed there).
- `patchers/crm-pulse/verify.py` checks CRM's built assets for the telemetry
  import map.
- `framework.png` replaces Frappe's image with the Nexum Air mark.

As in v232 and v233, after the frontend builds the asset indexes
(`assets.json`, `assets-rtl.json`) drop 8 reviewed stale keys the base image
inherited while they still name no file, and the build fails if any `/assets/`
value names a missing file.

`my_branding` also keeps its runtime guards (the Pulse import-map guard on every
branded frontend and the PlutoPrint PDF guard, both from v228).
`my_branding`'s `docs/` and `ops/` directories (design notes; host deploy,
backup and firewall scripts) are never read inside the image, so the build
context leaves them out. `prepare.py` archives the branding commit without
them (`excluded_paths` in `manifest.json`).

## Image form

`context/Dockerfile` is the exact file that built the stacked image on the v233
runtime (`docker build --platform linux/amd64` on the prepared context, tagged
locally as `nexum-stacked:v16-prod-234-rc2`, never pushed). Apart from the
base digest, the release names in its paths, lock names and labels, and the
comment on the dependency delta, it is the v233 Dockerfile. The deployed image
is that stacked image flattened into one data layer by `flatten.Dockerfile`
(`FROM scratch` + `COPY --from=<stacked image> / /`, restating the stacked
image's configuration), run with `--network none --pull=false`. A proof
compared the two: the flat image holds exactly the stacked image's filesystem
(585,741 entries, 9.26 GB of regular files; only four directory modification
times differ, and hardlink grouping is identical) with an identical
configuration. One Dockerfile step before the final checks removes three dead
build caches (`/home/frappe/.cache/yarn`, `/home/frappe/.cache/uv`,
`/home/frappe/.local/share/pnpm/store`).

## Reproducing the build context

```sh
python3 prepare.py NEW_DIRECTORY --branding PATH_TO_Nexum-Air [--eam PATH]
docker build --platform linux/amd64 NEW_DIRECTORY
```

Python 3.12+ and Git are required. The helper downloads the eleven pinned
upstream archives from GitHub, extracts the exact branding commit (without
`docs/` and `ops/`), applies the source overlays and compares every file, Git
blob, SHA-256 and permission with `context-files.json`. It refuses on any
difference. GitHub may recompress archives, so archive checksums there are
informational; the extracted files are what is verified. v234 pins no wheel, so
nothing is downloaded from PyPI.

`--branding` takes a clone of the Nexum-Air repository at the pinned commit;
that repository also holds private host operations. The runtime application it
builds (`my_branding/`, `pyproject.toml`, `license.txt`) was published at the
top of this mirror at the same commit while v234 ran (sync `a708da6`); later
syncs replace it, so read it from that commit.

EAM is MIT-licensed and private; it is not part of the AGPL Corresponding
Source offer, and a public reader cannot rebuild its layer from this mirror.
Without `--eam` the helper verifies the public context files (19,274) but
cannot produce a buildable context; `manifest.json` records EAM's commit and
Git tree. With both repositories the result was checked byte for byte and mode
for mode against the exact context that built the deployed image: 19,275
public files verified by `prepare.py`, and all 24,046 files, directories and
links (844 of them EAM's) compared by a separate script. The check ran from a
clean `git archive` of this mirror with fresh downloads and Python 3.14. A run
without `--eam` verified the 19,274 public files and reported the context as
not buildable, as expected. All runs found zero differences.

The final image is not claimed to be bit-for-bit reproducible: frontend
package downloads and file timestamps vary between builds.
