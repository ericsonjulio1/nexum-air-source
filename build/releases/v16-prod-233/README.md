# v16-prod-233

Deployed and verified on 2 December 2026 (Pacific/Port_Moresby, 11:00; 01:00
UTC). A small release built on the exact v232 image
(`sha256:ad9439ca6e92035789cc7a037cc684d0762784dbed4419d2f144f72b1e77cf2c`):
CRM moves from 16.5.0 to **16.5.1** and Payments from 16.0.1 to **16.0.2**
(an upstream security fix for payment web form submissions). Frappe 16.61.0,
ERPNext 16.61.0, HRMS 16.60.1, Helpdesk 16.2.2, Insights 3.51.0, Gameplan
0.1.41, Drive 0.4.4 and the Print Designer and Telephony development heads keep
their v232 pins and are re-extracted and re-verified unchanged. No app is added
or renamed.

As in v231 and v232, every bundled upstream application is rebuilt from its
pinned upstream source. No upstream application is retained from the base
image, so this recipe needs no `retained-pristine/` files.

Branding is `3e2e5fbfb90f1d5ae13386f19ddbcde0f933e229` and private EAM is
`979506ab0494ccdb51b8a9e715ae82db10a15160`, both unchanged from v232. The
branding runtime package at the top of this mirror is already that commit (sync
`a708da6`).

The deployed image is `ericsonjulio/erpnext:v16-prod-233`,
`sha256:15f816d130f5c2101186d9f3bf874916f7ecdae7eaa26d1a085ecfc409bc06b5`.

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

- **CRM 16.5.1** (`111a788146d720f54c53ab311ff7b1d3f32844c1`, the version-16
  head): 19 commits and 17 files after 16.5.0. Its `pyproject.toml`,
  `crm/patches.txt`, frontend lockfiles and the reviewed `frappe-ui` submodule
  pin are unchanged.
- **Payments 16.0.2** (`b51f7a9887e1182d114598f0b8ab3ff06150ca0e`, the
  version-16 head): upstream commit `bdaeec6` "fix: secure payment web form
  submissions". 16.0.1's guest submit for payment web forms replaced Frappe's
  Web Form `accept` and skipped its request-key, publish and validation checks;
  16.0.2 hands the submission to Frappe's own `accept` and validates the payment
  on the server. Three files change (`payments/__init__.py`,
  `payments/overrides/payment_webform.py` and a new test). Its
  `pyproject.toml`, `hooks.py` and `patches.txt` are unchanged, and we apply no
  overlay to Payments.

## Python dependencies

v233 changes no Python dependency: the environment keeps the same 267 pinned
PyPI distributions as v232. `context/v233-tools/python-security-v233.lock` is
byte-identical to `python-security-v232.lock` (v232's after-lock),
`python-delta-wheels.json` lists no wheel and `python-delta-wheels.lock` is
empty. The Dockerfile therefore drops v232's offline wheel-install command; the
editable app installs run as before, and
`context/v233-tools/verify-dependencies.py` proves before and after the build
that the environment equals the lock. `prepare.py` downloads no wheel and writes
no `wheels/` directory, exactly like the real build context. The `my_branding`
PlutoPrint guard (modification 10 in `SOURCES.md`) is unchanged. The Dockerfile
keeps `ORT_DISABLE_TELEMETRY=1` and `LITELLM_LOCAL_MODEL_COST_MAP=True`.

## Modifications

`context/v233-tools/source-overlays.json` lists all 54 guarded files with the
SHA-256 of the pinned upstream file and of our version; the patched files are
in `context/v233-tools/source-overlay/`. `apply-source.py` refuses to run unless
every target is exactly the upstream file or exactly our version, and verifies
the result again inside the image. 16 of the 54 rows are verify-only guards:
the pinned upstream file already contains a fix we used to backport, and the
build proves it is still there. The other 38 change the upstream file.

Compared with v232's 53 rows, 53 are unchanged byte for byte (the four CRM
files they guard are unchanged in 16.5.1) and **1 is new**:

- **CRM** (AGPLv3) `crm/hooks.py`: CRM declares
  `app_logo_url = "/assets/crm/images/logo.svg"`, the launcher logo it already
  names in `add_to_apps_screen` and `app_icon_url`. Insights reads this hook for
  the avatar of an app's standard dashboards and workbooks; without it, CRM's
  dashboard showed the title initial "F" (from "Frappe CRM"). The change is three
  added lines (a two-line comment and the assignment) after
  `app_icon_route`; the apps screen, `get_apps` and `get_versions` read
  `add_to_apps_screen`'s logo first, so they are unaffected.

All modifications, by application:

- **CRM** (AGPLv3): `frontend/index.html` maps the remote Frappe Pulse
  telemetry client to the local no-op module
  `frontend/public/nexum-pulse-client-noop.js` (new file);
  `Dashboard/DashboardItem.vue` adds the suite's report-card classes;
  `frontend/src/composables/appMenu.js` shows the suite's single ERP entry
  instead of "Desk" (hidden when ERPNext is installed, otherwise titled "ERP"
  with the suite's ERP icon); new in v233, `crm/hooks.py` declares its
  `app_logo_url` (above).
- **Drive** (AGPLv3): `frontend/src/resources/permissions.js` shows the ERP
  entry instead of "Desk"; `package.json` builds with the pinned pnpm 10.34.9;
  `drive/install.py` runs `after_install`'s full-text index `ALTER TABLE`
  through `frappe.db.sql_ddl` (commit first, same SQL), because Frappe 16.61
  runs `after_install` before the install commit and the bare DDL raised
  `ImplicitCommitError`.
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
  `pyproject.toml` (exact GitPython 3.2.1 and Pillow 13.0.0; upstream's
  `plutoprint~=0.23.0` kept); `ui/yarn.lock` (frozen lock); `app.py` (a site in
  maintenance mode answers every request with "Session Stopped" (503) unless it
  explicitly sets `allow_reads_during_maintenance`);
  `studio/doctype/studio_app/studio_app.py` (`get_vite_dev_server_port` treats a
  missing `webserver_port` as bench's 8000, so Studio app pages such as
  Helpdesk's `/help` portal render on production benches).
- **Frappe Flow and Studio are opt-in** (MIT): eight overlays
  (`flow/api/guest.py`, `flow/daemon/lifecycle.py`, `flow/knowledge/ingest.py`,
  `flow/launcher.py`, `utils/modules.py`, `utils/user.py`, `www/flow/index.py`,
  `www/studio.py`) keep them off unless a site sets `enable_flow`: no Flow
  server, secret, vector store, launcher, navigation entry, `/flow` or
  `/studio` page, and the guest Flow chat API (start, send, entries,
  can_stream) refuses every call. Studio apps such as Helpdesk's `/help` portal
  still render.

Retired rows' old artifacts (v232 and earlier) stay in `source-overlay/`
because the build copied that directory whole; `apply-source.py` reads only the
listed rows.

Build-time patchers outside the overlays (unchanged from v232, byte for byte):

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

As in v232, after the frontend builds the asset indexes (`assets.json`,
`assets-rtl.json`) drop 8 reviewed stale keys the base image inherited while
they still name no file, and the build fails if any `/assets/` value names a
missing file.

`my_branding` also keeps its runtime guards (the Pulse import-map guard on every
branded frontend and the PlutoPrint PDF guard, both from v228).
`my_branding`'s `docs/` and `ops/` directories (design notes; host deploy,
backup and firewall scripts) are never read inside the image, so the build
context leaves them out. `prepare.py` archives the branding commit without
them (`excluded_paths` in `manifest.json`).

## Image form

`context/Dockerfile` is the exact file that built the stacked image on the v232
runtime (`docker build --platform linux/amd64` on the prepared context, tagged
locally as `nexum-stacked:v16-prod-233-rc1`, never pushed). Apart from the
base digest, the release names in its paths, lock names and labels, and the
dropped wheel-install command, it is the v232 Dockerfile (two comment lines
still describe v232's plutoprint delta, which the v232 base already contains).
The deployed image is that stacked image flattened into one data layer by
`flatten.Dockerfile` (`FROM scratch` + `COPY --from=<stacked image> / /`,
restating the stacked image's configuration), run with `--network none
--pull=false`. A proof compared the two: the flat image holds exactly the
stacked image's filesystem (585,470 entries, 9.27 GB of regular files; only
four directory modification times differ, and hardlink grouping is identical)
with an identical configuration. One Dockerfile step before the final checks
removes three dead build caches (`/home/frappe/.cache/yarn`,
`/home/frappe/.cache/uv`, `/home/frappe/.local/share/pnpm/store`).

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
informational; the extracted files are what is verified. v233 pins no wheel, so
nothing is downloaded from PyPI.

`--branding` takes a clone of the Nexum-Air repository at the pinned commit;
that repository also holds private host operations. The runtime application it
builds (`my_branding/`, `pyproject.toml`, `license.txt`) is published at the
top of this mirror, synced to the same commit.

EAM is MIT-licensed and private; it is not part of the AGPL Corresponding
Source offer, and a public reader cannot rebuild its layer from this mirror.
Without `--eam` the helper verifies the public context files (19,201) but
cannot produce a buildable context; `manifest.json` records EAM's commit and
Git tree. With both repositories the result was checked byte for byte and mode
for mode against the exact context that built the deployed image: 19,202
public files verified by `prepare.py`, and all 23,956 files, directories and
links (844 of them EAM's) compared by a separate script. The check ran from a
clean `git archive` of this commit with fresh downloads and Python 3.14. A run
without `--eam` verified the 19,201 public files and reported the context as
not buildable, as expected. All runs found zero differences.

The final image is not claimed to be bit-for-bit reproducible: frontend
package downloads and file timestamps vary between builds.
