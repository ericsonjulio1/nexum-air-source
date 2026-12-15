# v16-prod-237

Deployed and verified on 16 December 2026 (Pacific/Port_Moresby, 07:06; 15
December 21:06 UTC, when the cutover committed; the deployment finished by
21:08 UTC). A framework release built on the exact v236 image
(`sha256:dd311c07f69f90fe4d6713358fa8287c63e7b1c89f4d87fd3ceab4e71ee998d6`):
Frappe moves from 16.63.2 to **16.65.0**, ERPNext from 16.62.0 to
**16.63.0**, HRMS from 16.60.2 to **16.60.3**, CRM from 16.7.0 to **16.8.0**,
Insights from 3.51.0 to **3.52.1** and Gameplan from 0.1.52 to **0.1.56**.
Helpdesk 16.3.0, Drive 0.4.5, Payments 16.0.2 and the Print Designer and
Telephony development heads keep their v236 pins and are re-extracted and
re-verified unchanged. No app is added or renamed.

As in v231 to v236, every bundled upstream application is rebuilt from its
pinned upstream source. No upstream application is retained from the base
image, so this recipe needs no `retained-pristine/` files.

This release changes the Python environment: `orjson` is replaced by
`meteorjson` (see *Python dependencies* below).

Branding is `6bfe56590d4098a3c0e2b5a8ac4737ffd858f306` (v236's `9790913b0fe8`
plus the change listed under *Branding* below); the branding runtime package
at the top of this mirror is synced to that commit by the commit that follows
this recipe ("Sync to branding 6bfe565 (image v16-prod-237)"). Private EAM is
`e69e037f0b3e02978f01180fa1f67c01041f6267` (v236's `df2478c88b79` plus two
runtime fixes for ERPNext 16.63.0; see *Reproducing the build context*).

The deployed image is `ericsonjulio/erpnext:v16-prod-237`,
`sha256:3c18b0afd61c21495b6a3e0d47570396ce59c52f16265dcad5f1f947c956cb82`.

## Licences

| Licence | Applications |
|---|---|
| AGPLv3 | CRM, Drive, Gameplan, Helpdesk, Insights, Print Designer, Telephony |
| GPLv3 | ERPNext, HRMS |
| MIT | Frappe, Payments, `my_branding` (ours), EAM (ours, private) |

`my_branding` links to and modifies AGPLv3 applications at runtime, so the
deployed combination is offered under AGPLv3 §13. `manifest.json` records every
application's repository, version, commit and the SHA-256 of the archive the
build used. The licences of the three new Python wheels are listed under
*Python dependencies*.

## What changed upstream

- **Frappe 16.65.0** (`314dec450f578db4f4cd1987b152563648b32010`, the
  version-16 head). A Single DocType's `get_value` now returns only the fields
  the user may read; the Flow daemon accepts a socket-activation environment;
  `/.well-known/<name>` serves a file an installed app ships under
  `<app>/www/.well-known/` (none of our thirteen apps ships one); new
  scheduled-e-mail send/cancel endpoints. `pyproject.toml` now pins
  `frappe-flow==0.1.30` and states `filelock~=4.3.3` itself. Three of our 26
  Frappe rows were rebased by a clean three-way merge (`client.py`,
  `flow/daemon/lifecycle.py`, `pyproject.toml`) and the verify-only guard
  `integrations/oauth2.py` was re-hashed; the other 22 apply byte for byte.
  The `set_value` standard-field guard (GHSA-2c6h-wv85-fxvj) is still not
  fixed upstream, so our backport stays.
- **ERPNext 16.63.0** (`316a03a7b660b672b40f23c75c920128a924669e`). Two
  verify-only security guards were re-hashed after review:
  `request_for_quotation.py` (a supplier row without an e-mail now gets the
  supplier's default contact; both restricted-globals markers are present) and
  `stock/get_item_details.py` (one line in `get_conversion_factor` narrows a
  template's UOM factor to a matching stock UOM; the Item read check is
  byte-identical). The other ten ERPNext rows apply byte for byte.
- **HRMS 16.60.3** (`5853ecbd9564134305cd8ea47323f2c273f4840a`). The
  verify-only guard `payroll/doctype/salary_structure/salary_structure.py` was
  re-hashed (upstream adds a repeated-component check; the sanitised
  salary-component search, GHSA-jfmr-9jv9-mrw4, is still there).
- **CRM 16.8.0** (`b625726a5a02a1610c8e4d79ddc907a5a7220638`). CRM 16.8 adds an
  MCP gateway connector for ChatGPT and Claude: on every install and migrate it
  registers Frappe's hosted gateway as a public OAuth client with full-access
  scope for every System User. Our new overlay keeps it off (modification
  below). CRM 16.8 also queues demo data the first time a System Manager opens
  `/crm` with CRM setup unfinished; `my_branding` stops that (see *Branding*).
  `crm/hooks.py` was rebased by a clean three-way merge (our `app_logo_url`
  kept); the other four CRM rows apply byte for byte.
- **Insights 3.52.1** (`bae35a929378a6ea4da41c010c2bf7133c503a06`). Upstream
  moved the user menu out of `UserDropdown.vue` into a new
  `components/user_menu.ts`, shared with a new phone "You" sheet, so our menu
  change moves with it (a new row) and `UserDropdown.vue` was rebased by hand
  (our branded logo kept, the script is upstream's). `ChartChrome.vue` applies
  byte for byte.
- **Gameplan 0.1.56** (`a750d499c2664bb771c1f8687321740c02895666`, the commit
  the annotated tag `v0.1.56` points to, the develop head). Gameplan 0.1.56 adds
  offline reading: a service worker (`/gameplan-sw.js`, scope `/g`) that serves
  the app from its own caches and keeps the last month of discussions in the
  browser. Four new overlay rows, Gameplan's first, turn it off (modification
  below). The reviewed `frappe-ui` submodule pin is unchanged.

## Python dependencies

The Python environment moves from 267 to **268** pinned PyPI distributions
(reviewed delta `recipe/deps/v237`, owner ruling 2026-12-14 for the orjson
swap):

| Change | Distribution | Licence (from the wheel's own `METADATA`) |
|---|---|---|
| changed | **frappe-flow 0.1.28 → 0.1.30** (Frappe 16.65.0 pins it; `py3-none-any`; same requirements as 0.1.28; console script `flow`) | MIT |
| removed | **orjson 3.11.9** (OSV lists PYSEC-2026-4403, PYSEC-2026-4405 and PYSEC-2026-4406 against it and against every release up to 3.13.0; no fixed orjson exists) | n/a (no longer installed) |
| added | **meteorjson 3.13.0** (Trail of Bits' drop-in fork of orjson with fixes for those advisories, <https://github.com/trailofbits/meteorjson>; `cp314` manylinux2014 x86_64 wheel; no runtime requirement) | `MPL-2.0 AND (Apache-2.0 OR MIT)` |
| added | **meteorjson-orjson 0.1.0** (the orjson compatibility shim; `py3-none-any`; requires `meteorjson>=3.12,<4`) | `MPL-2.0` |

The shim's `meteorjson_orjson_startup.pth` installs a meta-path finder, so every
`import orjson` in the image (Frappe's own modules, and the optional importers
clickhouse-connect, fastapi and litellm) loads meteorjson; no application source
is edited for the swap. Our Frappe `pyproject.toml` overlay states
`meteorjson[orjson]~=3.13.0` instead of upstream's `orjson~=3.11.5`, so Frappe's
own metadata names what is installed.

In one build step the Dockerfile uninstalls orjson, installs the three wheels
offline and hash-verified (`uv pip install --no-deps --no-index --find-links
--require-hashes --only-binary :all: --reinstall -r python-delta-wheels.lock`),
installs the editable apps, and runs the single `uv pip check`; the next step
asserts that `import orjson` is meteorjson 3.13.0, that no orjson distribution
remains, and that the PYSEC-2026-4403 colliding keys stay distinct.
`context/v237-tools/python-security-v237.lock` is the after-lock,
`python-security-v236.lock` the before-lock, `python-delta-wheels.lock` the
three-line install lock, and `removed-wheel-files.json` lists every installed
file of orjson 3.11.9; `verify-dependencies.py` proves before and after the
build that the environment changes by exactly this delta. `prepare.py`
downloads the three wheels from files.pythonhosted.org and refuses on any size
or SHA-256 mismatch; the wheel bytes are not vendored in this repository.
Everything else in the dependency set is byte-identical to v236. The
Dockerfile keeps `ORT_DISABLE_TELEMETRY=1` and
`LITELLM_LOCAL_MODEL_COST_MAP=True`.

## Modifications

`context/v237-tools/source-overlays.json` lists all 60 guarded files with the
SHA-256 of the pinned upstream file and of our version; the patched files are
in `context/v237-tools/source-overlay/`. `apply-source.py` refuses to run unless
every target is exactly the upstream file or exactly our version, and verifies
the result again inside the image. 16 of the 60 rows are verify-only guards:
the pinned upstream file already contains a fix we used to backport, and the
build proves it is still there. The other 44 change the upstream file.

Compared with v236's 54 rows, **45 are unchanged byte for byte, 9 were
rebased or re-hashed onto the new upstream bytes, and 6 are new**; none is
retired:

- New (6): `crm/crm/api/connector.py`;
  `gameplan/frontend/src/offline.ts`, `src/data/offlineDownloads.ts`,
  `src/components/Settings/OfflineSettingsPanel.vue` and `src/data/changelog.ts`;
  `insights/frontend/src2/components/user_menu.ts`.
- Rebased, behaviour unchanged (5): Frappe `client.py`,
  `flow/daemon/lifecycle.py` and `pyproject.toml` (which also carries the
  meteorjson line above); CRM `crm/hooks.py`; Insights `UserDropdown.vue`.
- Verify-only guards re-hashed after review (4): Frappe
  `integrations/oauth2.py`; ERPNext `request_for_quotation.py` and
  `stock/get_item_details.py`; HRMS `salary_structure.py`.

All modifications, by application:

- **CRM** (AGPLv3): `crm/api/connector.py` (new in v237) gives the MCP gateway
  connector no default gateway: unless the server administrator sets
  `mcp_gateway_url` in site config (the key upstream uses to point a test site
  elsewhere), no OAuth client is created on install or migrate and
  `return_to_connector` refuses every address; with the key, upstream's
  behaviour is unchanged. `frontend/index.html` maps the remote Frappe Pulse
  telemetry client to the local no-op module
  `frontend/public/nexum-pulse-client-noop.js` (new file);
  `Dashboard/DashboardItem.vue` adds the suite's report-card classes;
  `frontend/src/composables/appMenu.js` shows the suite's single ERP entry
  instead of "Desk" (hidden when ERPNext is installed, otherwise titled "ERP"
  with the suite's ERP icon); `crm/hooks.py` declares its `app_logo_url` (the
  CRM launcher logo), so Insights shows it on CRM's dashboards.
- **Gameplan** (AGPLv3, new in v237): offline reading is off on every Nexum Air
  site. `frontend/src/offline.ts` registers no service worker (the built
  `/gameplan-sw.js` file still ships but is never registered) and, in a browser
  where an earlier build registered the `/g` worker, unregisters it and deletes
  its caches and offline downloads; `src/data/offlineDownloads.ts` never
  downloads discussions (a sync removes what an earlier build downloaded);
  `Settings/OfflineSettingsPanel.vue` shows the "Save for offline reading"
  switch disabled ("Turned off for this site"); `src/data/changelog.ts` does
  not announce the offline-reading entry.
- **Drive** (AGPLv3): `frontend/src/resources/permissions.js` shows the ERP
  entry instead of "Desk"; `package.json` builds with the pinned pnpm 10.34.9;
  `drive/install.py` runs `after_install`'s full-text index `ALTER TABLE`
  through `frappe.db.sql_ddl` (commit first, same SQL).
- **Helpdesk** (AGPLv3): `desk/src/composables/useApps.ts` shows the ERP entry
  instead of "Desk"; `desk/src/components/ChartCardBase.vue` adds the report-card
  classes; `desk/yarn.lock` is the frozen frontend lock.
- **Insights** (AGPLv3): `frontend/src2/components/user_menu.ts` (new row in
  v237; Insights 3.52 moved the menu here) carries the suite Apps menu (ERP and
  the other installed apps) in place of "Switch to Desk", and, where the suite
  theme is loaded, the suite Appearance choice (light, dark, automatic) in place
  of the local light/dark toggle, for the sidebar menu and the phone "You"
  sheet;
  `frontend/src2/components/UserDropdown.vue` shows the branded Insights icon
  in the sidebar; `frontend/src2/charts/components/ChartChrome.vue` adds the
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
  `pyproject.toml` (`meteorjson[orjson]~=3.13.0` instead of `orjson~=3.11.5`,
  exact GitPython 3.2.1 and Pillow 13.0.0); `ui/yarn.lock` (frozen lock);
  `app.py` (a site in maintenance mode answers every request with "Session
  Stopped" (503) unless it explicitly sets `allow_reads_during_maintenance`).
- **Frappe Flow and Studio are opt-in** (MIT): nine overlays
  (`flow/api/guest.py`, `flow/daemon/lifecycle.py`, `flow/knowledge/ingest.py`,
  `flow/launcher.py`, `flow/lib/model.py`, `utils/modules.py`, `utils/user.py`,
  `www/flow/index.py`, `www/studio.py`) keep them off unless a site sets
  `enable_flow`: no Flow server, secret, vector store, launcher, navigation
  entry, `/flow` or `/studio` page; the guest Flow chat API (start, send,
  entries, can_stream) refuses every call; and `is_enabled()` reads False, so
  no client offers Flow. Studio apps such as Helpdesk's `/help` portal still
  render.

Retired rows' old artifacts (v232 and earlier) stay in `source-overlay/`
because the build copied that directory whole; `apply-source.py` reads only the
listed rows.

Build-time patchers outside the overlays (unchanged from v236 byte for byte,
except that `patchers/security/manifest.json` records the v237 reviews of its
entries: Frappe 16.65.0's `client.py` still lacks the fix and its `oauth2.py`
still carries the upstream one; ERPNext 16.63.0's `request_for_quotation.py`
and `get_item_details.py` and HRMS 16.60.3's `salary_structure.py` are appended
as reviewed upstream bytes):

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

As in v232 to v236, after the frontend builds the asset indexes
(`assets.json`, `assets-rtl.json`) drop 8 reviewed stale keys the base image
inherited while they still name no file, and the build fails if any `/assets/`
value names a missing file.

## Branding

`my_branding` `6bfe565` adds to v236's `9790913` (MIT, runtime package
published at the top of this mirror by the sync commit that follows this
recipe):

- CRM never seeds demo data by itself (`crm_defaults.py`, `hooks.py`). CRM 16.8
  queues demo data (`@example.com` users, leads and deals) when a System Manager
  opens `/crm` while CRM setup is unfinished, unless the site default
  `crm_demo_data_created` or `crm_demo_data_discarded` is set. `my_branding`
  already stored the "no demo data" value on sites that had CRM when they were
  created; it now stores it on every site with CRM where neither key is set:
  when CRM is installed later, when `my_branding` is installed, and on every
  migrate. A key that is already set is never changed, and a second run writes
  nothing.
- Tests only: offline and bench tests for that guard.

`my_branding` also keeps its runtime guards (the Pulse import-map guard on every
branded frontend and the PlutoPrint PDF guard, both from v228).
`my_branding`'s `docs/` and `ops/` directories (design notes; host deploy,
backup and firewall scripts) are never read inside the image, so the build
context leaves them out. `prepare.py` archives the branding commit without
them (`excluded_paths` in `manifest.json`).

## Image form

`context/Dockerfile` is the exact file that built the stacked image on the v236
runtime (`docker build --platform linux/amd64` on the prepared context, tagged
locally as `nexum-stacked:v16-prod-237-rc1`, never pushed). Apart from the
base digest, the release names in its paths, lock names and labels, it is the
v236 Dockerfile plus the dependency step described above (uninstall orjson,
the offline hash-checked install of the three delta wheels, then the editable
apps) and the native checks that frappe-flow 0.1.30 is installed and that
`import orjson` is meteorjson. The deployed image is that stacked image
flattened into one data layer by `flatten.Dockerfile` (`FROM scratch` +
`COPY --from=<stacked image> / /`, restating the stacked image's
configuration), run with `--network none --pull=false`. A proof compared the
two: the flat image holds exactly the stacked image's filesystem (584,659
entries, 9.25 GB of regular files; only four directory modification times
differ, and hardlink grouping is identical) with an identical configuration.
One Dockerfile step before the final checks removes three dead build caches
(`/home/frappe/.cache/yarn`, `/home/frappe/.cache/uv`,
`/home/frappe/.local/share/pnpm/store`).

## Reproducing the build context

```sh
python3 prepare.py NEW_DIRECTORY --branding PATH_TO_Nexum-Air [--eam PATH]
docker build --platform linux/amd64 NEW_DIRECTORY
```

Python 3.12+ and Git are required. The helper downloads the eleven pinned
upstream archives from GitHub and the three pinned wheels from PyPI, extracts
the exact branding commit (without `docs/` and `ops/`), applies the source
overlays and compares every file, Git blob, SHA-256 and permission with
`context-files.json`. It refuses on any difference. GitHub may recompress
archives, so archive checksums there are informational; the extracted files
are what is verified. Each wheel's size and SHA-256 must match exactly.

`--branding` takes a clone of the Nexum-Air repository at the pinned commit;
that repository also holds private host operations. The runtime application it
builds (`my_branding/`, `pyproject.toml`, `license.txt`) is published at the
top of this mirror, synced to the same commit.

EAM is MIT-licensed and private; it is not part of the AGPL Corresponding
Source offer, and a public reader cannot rebuild its layer from this mirror.
v237's EAM commit adds two runtime fixes for ERPNext 16.63.0 to v236's
(maintenance tasks with an EAM custom interval keep their own next due date
when ERPNext's new schedule-change check runs, and an Asset Repair repost
re-syncs the asset's value). Without `--eam` the helper verifies the public
context files (19,700) but cannot produce a buildable context; `manifest.json`
records EAM's commit and Git tree. With both repositories the result was
checked byte for byte and mode for mode against the exact context that built
the deployed image: 19,701 public files verified by `prepare.py`, and all
24,511 files, directories and links (845 of them EAM's) compared by a separate
script. The check ran from a clean `git archive` of this mirror with fresh
downloads and Python 3.14. A run without `--eam` verified the 19,700 public
files and reported the context as not buildable, as expected. All runs found
zero differences.

The final image is not claimed to be bit-for-bit reproducible: frontend
package downloads and file timestamps vary between builds.
