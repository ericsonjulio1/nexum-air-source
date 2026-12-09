# v16-prod-236

Deployed and verified on 9 December 2026 (Pacific/Port_Moresby, 17:38; 07:38
UTC). A framework release built on the exact v235 image
(`sha256:e60002cf6793b6113ab51349a10ec57b7680cffa46eb447febe1c73774ca309d`):
Frappe moves from 16.63.1 to **16.63.2** and Gameplan from 0.1.41 to
**0.1.52**. ERPNext 16.62.0, HRMS 16.60.2, CRM 16.7.0, Helpdesk 16.3.0, Drive
0.4.5, Insights 3.51.0, Payments 16.0.2 and the Print Designer and Telephony
development heads keep their v235 pins and are re-extracted and re-verified
unchanged. No app is added or renamed.

As in v231 to v235, every bundled upstream application is rebuilt from its
pinned upstream source. No upstream application is retained from the base
image, so this recipe needs no `retained-pristine/` files.

Branding is `9790913b0fe8aa87b9c10e3916277b6ed31ddd55` (v235's `7e3d7f887100`
plus the changes listed under *Branding* below); the branding runtime package
at the top of this mirror is synced to that commit by the commit that follows
this recipe ("Sync to branding 9790913 (image v16-prod-236)"). Private EAM is
`df2478c88b79d2e96be355e4e6cd6ce2694d0d0e`, unchanged from v235.

The deployed image is `ericsonjulio/erpnext:v16-prod-236`,
`sha256:dd311c07f69f90fe4d6713358fa8287c63e7b1c89f4d87fd3ceab4e71ee998d6`.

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

- **Frappe 16.63.2** (`691443faab06a0f8743487fc80386f1755eb7cad`, the
  version-16 head). Upstream changes only its asset build tooling
  (`esbuild/assets_json.js`, `esbuild/esbuild.js`, the new
  `esbuild/cached_islands.js`, their tests, and `ui/vite/island/assets.js`),
  `.pre-commit-config.yaml` and `__version__`. `pyproject.toml`, `hooks.py`
  and `patches.txt` are byte-identical to 16.63.1, and none of the 26 Frappe
  overlay rows touches a changed path, so every one of them applies byte for
  byte. The `set_value` standard-field guard (GHSA-2c6h-wv85-fxvj) is still
  not fixed upstream (`client.py` is unchanged), so our backport stays.
- **Gameplan 0.1.52** (`49bb812a652512b2e4554f064c54a884a63bff04`, the commit
  the annotated tag `v0.1.52` points to, the develop head). We have no
  Gameplan overlay; the reviewed `frappe-ui` submodule pin and its reviewed
  frontend files are unchanged. Gameplan's new migration patch
  `drop_search_index_for_sort_columns` deletes the site's SQLite search-index
  file (Gameplan rebuilds it), and the same migration adds two GP Comment
  columns (`highlighted_by`, `highlighted_at`).

## Python dependencies

No Python dependency changes: the 267 pinned PyPI distributions are v235's.
`context/v236-tools/python-security-v236.lock` (the after-lock) is
byte-identical to `python-security-v235.lock` (v235's after-lock, filelock
4.3.3 included), `python-delta-wheels.lock` is empty and
`python-delta-wheels.json` lists no wheel, so the build installs no wheel and
`prepare.py` downloads none. Frappe 16.63.2 keeps 16.63.1's `pyproject.toml`
byte for byte. The editable app installs run offline with `--no-deps`, and
`verify-dependencies.py` proves before and after the build that the
environment equals the v235 lock (`expected-runtime-inventory.json` and
`runtime-wheels-v235.json` describe that base). The Dockerfile keeps
`ORT_DISABLE_TELEMETRY=1` and `LITELLM_LOCAL_MODEL_COST_MAP=True`.

## Modifications

`context/v236-tools/source-overlays.json` lists all 54 guarded files with the
SHA-256 of the pinned upstream file and of our version; the patched files are
in `context/v236-tools/source-overlay/`. `apply-source.py` refuses to run unless
every target is exactly the upstream file or exactly our version, and verifies
the result again inside the image. 16 of the 54 rows are verify-only guards:
the pinned upstream file already contains a fix we used to backport, and the
build proves it is still there. The other 38 change the upstream file.

Compared with v235's 54 rows, **all 54 are unchanged byte for byte**:
`source-overlays.json` and every file in `source-overlay/` are identical to
v235's. No row is new, rewritten or retired; no modification of a bundled
application changes in this release.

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
  `pyproject.toml` (`filelock~=4.3.3`, exact GitPython 3.2.1 and Pillow 13.0.0);
  `ui/yarn.lock` (frozen lock); `app.py` (a site in maintenance mode answers
  every request with "Session Stopped" (503) unless it explicitly sets
  `allow_reads_during_maintenance`).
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

Build-time patchers outside the overlays (unchanged from v235 byte for byte,
except that `patchers/security/manifest.json` records the Frappe 16.63.2 review
of its entries: `oauth2.py` and `client.py` are byte-identical to 16.63.1, the
upstream fix still present in the first and still missing from the second):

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

As in v232 to v235, after the frontend builds the asset indexes
(`assets.json`, `assets-rtl.json`) drop 8 reviewed stale keys the base image
inherited while they still name no file, and the build fails if any `/assets/`
value names a missing file.

## Branding

`my_branding` `9790913` adds to v235's `7e3d7f8` (all MIT, runtime package
published at the top of this mirror by the sync commit that follows this
recipe):

- Storage quota counts Drive's file rows only (`storage_quota.py`,
  `storage.py`). Drive 0.4.5 keeps a running total of everything under a
  folder in the folder row's own `file_size`, so summing every Drive File row
  counted a file again for each folder above it (a 1 MiB file in Home counted
  2 MiB, one folder down 3 MiB). The one query that both the quota check and
  the displayed total run now adds `is_group = 0`. Trashed files still count;
  files deleted forever still do not.
- App-name metadata of the frontend apps (`spa_brand.py`). The existing SPA
  response hook rewrote only `<title>`, so iOS "Add to Home Screen" still
  offered "Frappe CRM" (from `apple-mobile-web-app-title`) and Drive's link
  previews read "Frappe Drive". Inside `<head>` only, the hook now sets
  `apple-mobile-web-app-title`, `application-name` and `og:site_name` to the
  same brand name as the tab title, replaces only the native "Frappe X" in
  `og:title` and `twitter:title` (a shared Drive file keeps its own title),
  and adds `apple-mobile-web-app-title` where the app ships none (Gameplan,
  Insights, Drive). It is idempotent and escaped, and a failure leaves the
  page as before (title, favicon and assets are still injected).
- Tests only: offline tests for both changes, and
  `tests/test_smoke_profile.py` for the private repository's host smoke
  scripts (not part of the runtime package).

`my_branding` also keeps its runtime guards (the Pulse import-map guard on every
branded frontend and the PlutoPrint PDF guard, both from v228).
`my_branding`'s `docs/` and `ops/` directories (design notes; host deploy,
backup and firewall scripts) are never read inside the image, so the build
context leaves them out. `prepare.py` archives the branding commit without
them (`excluded_paths` in `manifest.json`).

## Image form

`context/Dockerfile` is the exact file that built the stacked image on the v235
runtime (`docker build --platform linux/amd64` on the prepared context, tagged
locally as `nexum-stacked:v16-prod-236-rc1`, never pushed). Apart from the
base digest, the release names in its paths, lock names and labels, it is the
v235 Dockerfile without the delta-wheel install (v236 has no wheel: the RUN
installs only the editable apps). The deployed image is that stacked image
flattened into one data layer by `flatten.Dockerfile` (`FROM scratch` +
`COPY --from=<stacked image> / /`, restating the stacked image's
configuration), run with `--network none --pull=false`. A proof compared the
two: the flat image holds exactly the stacked image's filesystem (586,257
entries, 9.26 GB of regular files; only four directory modification times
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
upstream archives from GitHub, extracts the exact branding commit (without
`docs/` and `ops/`), applies the source overlays and compares every file, Git
blob, SHA-256 and permission with `context-files.json`. It refuses on any
difference. GitHub may recompress archives, so archive checksums there are
informational; the extracted files are what is verified. v236 pins no wheel,
so nothing is fetched from PyPI and no `wheels/` directory is written.

`--branding` takes a clone of the Nexum-Air repository at the pinned commit;
that repository also holds private host operations. The runtime application it
builds (`my_branding/`, `pyproject.toml`, `license.txt`) is published at the
top of this mirror, synced to the same commit.

EAM is MIT-licensed and private; it is not part of the AGPL Corresponding
Source offer, and a public reader cannot rebuild its layer from this mirror.
Without `--eam` the helper verifies the public context files (19,364) but
cannot produce a buildable context; `manifest.json` records EAM's commit and
Git tree. With both repositories the result was checked byte for byte and mode
for mode against the exact context that built the deployed image: 19,365
public files verified by `prepare.py`, and all 24,150 files, directories and
links (844 of them EAM's) compared by a separate script. The check ran from a
clean `git archive` of this mirror with fresh downloads and Python 3.14. A run
without `--eam` verified the 19,364 public files and reported the context as
not buildable, as expected. All runs found zero differences.

The final image is not claimed to be bit-for-bit reproducible: frontend
package downloads and file timestamps vary between builds.
