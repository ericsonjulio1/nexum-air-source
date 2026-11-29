# v16-prod-231

Deployed and verified on 29 November 2026 (Pacific/Port_Moresby, 14:07; 04:07
UTC). Framework update built on the exact v230 image
(`sha256:73e358c303b228451787785beab5d73b97940e6d936621e2718ba8ee5ee57be8`):
Frappe 16.60.2, ERPNext 16.60.0, HRMS 16.60.0, CRM 16.3.0, Helpdesk 16.2.1,
Insights 3.50.3, Payments 16.0.1, Gameplan 0.1.36, the current Print Designer
and Telephony development heads, and Drive 0.4.4 (unchanged, re-extracted and
re-verified). No app is added or renamed.

This is the first release since v225 that replaces **every** bundled upstream
application. Insights, Gameplan, Payments, Print Designer and Telephony, which
v226 to v230 carried unchanged inside the base image, are now rebuilt from
their pinned upstream sources like the other six. No upstream application is
retained from the base image, so this recipe needs no `retained-pristine/`
files.

Branding is `5506837a84f504bdf1d5bdce582d0f9cc1a64e99` (v230's `9e8925c...`
plus: charts follow Frappe 16.60's own frappe-ui charts, with the Nexum Air
chart palette and sizing wrappers and `report-theme.js` removed while report
cards stay branded, a `use_frappe_ui_charts` migration patch that turns them
on for every site, and an idle screen lock that keys its records by the
stored session id). Private EAM is `63c51e3bc1cded08b4c403f5b20a43c6bf3d88e5`
(v230's `339920c...` plus report charts that keep Frappe's own colours).

The deployed image is `ericsonjulio/erpnext:v16-prod-231`,
`sha256:8d6d22d5857dc10abbf32353c4b095b922e6b2b299896088b7924a7391c7ee04`.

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

## Python dependencies

v231 moves the application environment from 243 to 267 pinned PyPI
distributions. Everything else stays byte-identical to v230:

- **24 added.** Frappe 16.60.2 requires litellm, json-repair, frappe-flow,
  onnxruntime, python-docx, rapidocr and sqlite-vec (its new Studio and Flow
  features); the other 17 (colorlog, fastapi, flatbuffers, h2, hpack,
  hyperframe, linkify-it-py, mdit-py-plugins, omegaconf, opentelemetry-api,
  platformdirs, pyclipper, pydantic-settings, python-multipart, shapely,
  starlette, textual) are their dependency closure.
- **3 changed.** nh3 0.3.6 -> 0.3.8 (required by Gameplan 0.1.36),
  setuptools 80.9.0 -> 84.2.1 (required by Payments 16.0.1; it also fixes
  GHSA-h35f-9h28-mq5c / PYSEC-2026-3447 and GHSA-xmj3-9gf7-h52w) and sqlglot
  30.17.0 -> 30.22.0 (required by Insights 3.50.3).
- **0 removed.** setuptools 84 no longer ships `pkg_resources`; the
  dependency check records that removal as reviewed.

The build installs the 27 wheels offline and hash-verified
(`uv pip install --require-hashes --no-index --find-links`) in the same layer
as the editable app installs, and `context/v231-tools/verify-dependencies.py`
proves before and after that this is the whole delta. A native import gate
then loads the new compiled extensions on Python 3.14. The Dockerfile sets
`ORT_DISABLE_TELEMETRY=1` (onnxruntime sends no telemetry) and
`LITELLM_LOCAL_MODEL_COST_MAP=True` (litellm reads its bundled model cost map
instead of downloading it).

These wheels are ordinary public PyPI packages. **They are not vendored in this
repository.** `prepare.py` downloads them from `files.pythonhosted.org` using
the exact URLs, sizes and SHA-256 hashes recorded in
`context/v231-tools/python-delta-wheels.json`, the same way it downloads the
eleven upstream application archives from GitHub's codeload. A PyPI file's bytes
at a given URL never change, so a hash mismatch here is fatal.

## Modifications

`context/v231-tools/source-overlays.json` lists all 49 guarded files with the
SHA-256 of the pinned upstream file and of our version; the patched files are
in `context/v231-tools/source-overlay/`. `apply-source.py` refuses to run unless
every target is exactly the upstream file or exactly our version, and verifies
the result again inside the image. 16 of the 49 rows are verify-only guards:
the pinned upstream file already contains a fix we used to backport, and the
build proves it is still there. The other 33 change the upstream file:

- **CRM** (AGPLv3): `frontend/index.html` maps the remote Frappe Pulse
  telemetry client to the local no-op module
  `frontend/public/nexum-pulse-client-noop.js` (new file);
  `Dashboard/DashboardItem.vue` adds the suite's report-card classes;
  `UserDropdown.vue` shows the suite's single ERP entry instead of "Desk".
- **Drive** (AGPLv3): `frontend/src/resources/permissions.js` shows the ERP
  entry instead of "Desk"; `package.json` builds with the pinned pnpm 10.34.9.
- **Helpdesk** (AGPLv3): `desk/src/composables/useApps.ts` shows the ERP entry
  instead of "Desk"; `desk/src/components/ChartCardBase.vue` adds the report-card
  classes; `desk/yarn.lock` is the frozen frontend lock.
- **Insights** (AGPLv3): `frontend/src2/components/UserDropdown.vue` adds the
  suite Apps menu and Appearance choice; `frontend/src2/charts/components/ChartChrome.vue`
  adds the report-card class and padding.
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
  `pyproject.toml` (exact GitPython 3.2.1 and Pillow 13.0.0); `ui/yarn.lock`
  (frozen lock).
- **Frappe Flow and Studio are opt-in** (MIT, new in v231): Frappe 16.60 adds
  Flow (an AI agent service with its own server and knowledge store) and the
  Studio app editor. Seven overlays
  (`flow/daemon/lifecycle.py`, `flow/knowledge/ingest.py`, `flow/launcher.py`,
  `utils/modules.py`, `utils/user.py`, `www/flow/index.py`, `www/studio.py`)
  keep them off unless a site sets `enable_flow`: no Flow server, secret,
  vector store, launcher, navigation entry, `/flow` or `/studio` page. Studio
  apps such as Helpdesk's `/help` portal still render.

Compared with v230's 49 rows: 25 are unchanged, 15 were rebased onto the new
upstream bytes, 9 are new (the seven Flow/Studio rows, ERPNext's
`islands/yarn.lock` and Insights' `ChartChrome.vue`) and 9 are retired. The
retired rows are Helpdesk's `BarChartCard.vue` and seven Insights rows (the
chart colour and size forcing, dropped by the owner's decision to keep Frappe's
and frappe-ui's own chart colours and sizing, and the v2 interface files that
Insights 3.50 removed), plus Telephony's `pyproject.toml` (upstream now
requires the bleach version we pinned). Their old artifacts stay in
`source-overlay/` because the build copied that directory whole;
`apply-source.py` reads only the listed rows. The previous Gameplan import
guard is gone too: Gameplan 0.1.36 targets Frappe 16 and needs no patch.

Build-time patchers outside the overlays:

- `patch-installed-dependencies.py` with `patchers/patch-dependencies.py`
  gives each frappe-charts chart its own component configuration in the
  installed package (MIT), so the last chart drawn on a page no longer owns
  every other chart's callbacks. The reviewed package hashes are in
  `patchers/frappe-charts-reviewed.json`. The former Nexum Air ECharts
  presentation wrapper is retired, and the patcher refuses a rebuilt frontend
  that still carries it.
- `patchers/security/apply.py --verify` checks the 17 security entries in
  `patchers/security/manifest.json` (advisories listed there).
- `patchers/crm-pulse/verify.py` checks CRM's built assets for the telemetry
  import map.
- `framework.png` replaces Frappe's image with the Nexum Air mark.

`my_branding` also keeps its runtime guards (the Pulse import-map guard on every
branded frontend and the PlutoPrint PDF guard, both from v228).
`my_branding`'s `docs/` and `ops/` directories (design notes; host deploy,
backup and firewall scripts) are never read inside the image, so the build
context leaves them out. `prepare.py` archives the branding commit without
them (`excluded_paths` in `manifest.json`).

## Image form

`context/Dockerfile` is the exact file that built the stacked image on the v230
runtime (`docker build --platform linux/amd64` on the prepared context, tagged
locally as `nexum-stacked:v16-prod-231-rc3`, never pushed). The deployed image
is that stacked image flattened into one layer by `flatten.Dockerfile`
(`FROM scratch` + `COPY --from=<stacked image> / /`, restating the stacked
image's configuration), run with `--network none --pull=false`. A proof
compared the two: the flat image holds exactly the stacked image's filesystem
(585,407 entries, 9.15 GB of regular files; only four directory modification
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
`docs/` and `ops/`), downloads and hash-verifies the 27 pinned dependency
wheels from PyPI, applies the source overlays and compares every file, Git
blob, SHA-256 and permission with `context-files.json`. It refuses on any
difference. GitHub may recompress archives, so archive checksums there are
informational; the extracted files are what is verified.

`--branding` takes a clone of the Nexum-Air repository at the pinned commit;
that repository also holds private host operations. The runtime application it
builds (`my_branding/`, `pyproject.toml`, `license.txt`) is published at the
top of this mirror, synced to the same commit.

EAM is MIT-licensed and private; it is not part of the AGPL Corresponding
Source offer, and a public reader cannot rebuild its layer from this mirror.
Without `--eam` the helper verifies the public context files (19,045) but
cannot produce a buildable context; `manifest.json` records EAM's commit and
Git tree. With both repositories the result was checked byte for byte and mode
for mode against the exact context that built the deployed image: 19,046
public files verified by `prepare.py`, and all 23,815 files, directories and
links (875 of them EAM's) compared by a separate script. The check ran from a
clean `git archive` of this commit with fresh downloads and Python 3.14. A run
without `--eam` verified the 19,045 public files and reported the context as
not buildable, as expected. All runs found zero differences.

The final image is not claimed to be bit-for-bit reproducible: frontend
package downloads and file timestamps vary between builds.
