# v16-prod-235

Deployed and verified on 7 December 2026 (Pacific/Port_Moresby, 20:31; 10:31
UTC). A framework release built on the exact v234 image
(`sha256:e7931526014e1bd0869aa4c1b4400775330857f0de125ee3f66e02c26540a543`):
Frappe moves from 16.62.0 to **16.63.1**, ERPNext from 16.61.0 to **16.62.0**,
HRMS from 16.60.1 to **16.60.2**, CRM from 16.5.1 to **16.7.0**, Helpdesk from
16.2.2 to **16.3.0** and Drive from 0.4.4 to **0.4.5**. Insights 3.51.0,
Gameplan 0.1.41, Payments 16.0.2 and the Print Designer and Telephony
development heads keep their v234 pins and are re-extracted and re-verified
unchanged. No app is added or renamed.

As in v231 to v234, every bundled upstream application is rebuilt from its
pinned upstream source. No upstream application is retained from the base
image, so this recipe needs no `retained-pristine/` files.

Branding is `7e3d7f887100a1704ba6442aec21f36b5e1becbe` (v234's `3e2e5fbfb90f`
plus the changes listed under *Branding* below); the branding runtime package
at the top of this mirror is that commit (sync `9757239`). Private EAM is
`df2478c88b79d2e96be355e4e6cd6ce2694d0d0e`, a test-only change on top of v234's
`001c78817793` (two test assertions read Frappe 16.63.1's tuple of allowed HTTP
methods); no EAM runtime file changed.

The deployed image is `ericsonjulio/erpnext:v16-prod-235`,
`sha256:e60002cf6793b6113ab51349a10ec57b7680cffa46eb447febe1c73774ca309d`.

The previous release, v16-prod-234, ran from 3 to 7 December 2026; its recipe
was published late, together with this one (see
[v16-prod-234](../v16-prod-234/README.md)).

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

- **Frappe 16.63.1** (`042b58972f7c9292cbf629e4fbac336d29391195`, the
  version-16 head). It now states `sqlglot~=30.22.0` itself (the version the
  lock holds) and carries the Studio `webserver_port` default that we added in
  v232, so that overlay row is retired (modification 13 in `SOURCES.md`). The
  `set_value` standard-field guard (GHSA-2c6h-wv85-fxvj) is still not fixed
  upstream, so `client.py` keeps our backport. Eight Frappe overlay rows were
  rebased onto the 16.63.1 bytes.
- **ERPNext 16.62.0** (`76df2a3f07707d8741862b28f2dfa18078763580`): three of
  our verify-only security guards were re-reviewed and re-hashed on its bytes
  (`asset_capitalization.py` now checks the company before reading the Standard
  Cost rate; `request_for_quotation.py` no longer links an existing user as a
  supplier portal user unless that is allowed; `get_item_details.py` keeps the
  Item read check unchanged). `delivery_trip.py` and `islands/yarn.lock` apply
  byte for byte.
- **HRMS 16.60.2** (`81ab63c79fcbc8e0129dd24b9d25c75d9302bafd`),
  **Helpdesk 16.3.0** (`937f42f453c59e0ab4267360a50b687f6d5b3f45`) and
  **Drive 0.4.5** (`e45c9aae2b488e17f50bce6c322cd37eebd0733f`): every overlay
  row on these applications applies byte for byte.
- **CRM 16.7.0** (`8daa5cab2363f87a3de3be240b367eb75b3c61b0`): the Pulse,
  dashboard and app-menu rows apply byte for byte; `crm/hooks.py` is rebased
  (upstream's `setup_wizard_auto_complete` kept, our `app_logo_url` kept). The
  reviewed `frappe-ui` submodule pin is unchanged.

## Python dependencies

Exactly one of the 267 pinned PyPI distributions moves: **filelock 4.2.4 →
4.3.3**. OSV published 30 advisories against filelock 4.2.4 on 4 December 2026
and none against 4.3.3, so our Frappe `pyproject.toml` overlay states
`filelock~=4.3.3` over upstream's `~=4.2.4`. Nothing is added or removed;
everything else in the dependency set is byte-identical to v234. The wheel
(`filelock-4.3.3-py3-none-any.whl`, no runtime dependencies, no console script)
is installed offline from a hash-verified public wheel in the same build step
as the editable apps, before the single `uv pip check`.
`context/v235-tools/python-security-v235.lock` is the after-lock,
`python-security-v234.lock` the before-lock and `python-delta-wheels.lock` the
one-line install lock; `verify-dependencies.py` proves before and after the
build that the environment changes by exactly this delta. `prepare.py`
downloads the wheel from files.pythonhosted.org and refuses on any size or
SHA-256 mismatch; the wheel bytes are not vendored in this repository. Frappe
16.63.1 also drops `json_repair` from its requirements; the locked json-repair
0.64.9 stays installed and unused. The Dockerfile keeps
`ORT_DISABLE_TELEMETRY=1` and `LITELLM_LOCAL_MODEL_COST_MAP=True`.

## Modifications

`context/v235-tools/source-overlays.json` lists all 54 guarded files with the
SHA-256 of the pinned upstream file and of our version; the patched files are
in `context/v235-tools/source-overlay/`. `apply-source.py` refuses to run unless
every target is exactly the upstream file or exactly our version, and verifies
the result again inside the image. 16 of the 54 rows are verify-only guards:
the pinned upstream file already contains a fix we used to backport, and the
build proves it is still there. The other 38 change the upstream file.

Compared with v234's 55 rows, 42 are unchanged byte for byte, 12 are rewritten
and **1 is retired**; none is new:

- **Retired: Frappe** `studio/doctype/studio_app/studio_app.py` (modification
  13, added in v232): Frappe 16.63.1 contains the same line
  (`port_offset = (frappe.conf.webserver_port or 8000) - 8000`). Its overlay
  artifact was removed from `source-overlay/` before the build.
- **Changed: Frappe** `pyproject.toml`: `filelock~=4.3.3` instead of upstream's
  `~=4.2.4` (above). It keeps the exact `GitPython==3.2.1` and `Pillow==13.0.0`
  pins; the `sqlglot` line now equals upstream's.
- **Rebased onto Frappe 16.63.1, behaviour unchanged** (all merged cleanly with a
  three-way merge): `client.py`, `desk/doctype/sidebar/sidebar.py`,
  `patches.txt`, `public/js/frappe/widgets/chart_widget.js`,
  `utils/print_format.py`, `utils/user.py` and
  `website/doctype/web_form/web_form.py`.
- **Rebased onto CRM 16.7.0, behaviour unchanged:** `crm/hooks.py`
  (modification 15).
- **Verify-only guards re-hashed on ERPNext 16.62.0:**
  `assets/doctype/asset_capitalization/asset_capitalization.py`,
  `buying/doctype/request_for_quotation/request_for_quotation.py` and
  `stock/get_item_details.py`.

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

Build-time patchers outside the overlays (unchanged from v234 byte for byte,
except that `patchers/security/manifest.json` records the Frappe 16.63.1 and
ERPNext 16.62.0 reviews of its entries):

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

As in v232 to v234, after the frontend builds the asset indexes
(`assets.json`, `assets-rtl.json`) drop 8 reviewed stale keys the base image
inherited while they still name no file, and the build fails if any `/assets/`
value names a missing file.

## Branding

`my_branding` `7e3d7f8` adds to v234's `3e2e5fb` (all MIT, runtime package
published at the top of this mirror):

- ERPNext 16.62's desk sidebar banners: a banner for an app that is not
  installed becomes an external frappe.io promotion, so only the internal
  banners stay ("Switch to CRM" or "Switch to Helpdesk", opening our own app,
  with the tooltip "Open CRM" or "Open Helpdesk").
- After every migrate, CRM's own dropdown-item sync runs once more, so a
  migrate always ends with the normalised rows (`crm_defaults.py`).
- Storage quota: Drive files deleted forever stop counting at once (Drive
  0.4.5 keeps them for 30 days before purging); trashed files still count.
- Host operations only (the private watchdog, not part of the runtime package):
  one alert mail per fault per six hours, an all-clear when it resolves, and
  disk severity levels are part of the alert identity.

`my_branding` also keeps its runtime guards (the Pulse import-map guard on every
branded frontend and the PlutoPrint PDF guard, both from v228).
`my_branding`'s `docs/` and `ops/` directories (design notes; host deploy,
backup and firewall scripts) are never read inside the image, so the build
context leaves them out. `prepare.py` archives the branding commit without
them (`excluded_paths` in `manifest.json`).

## Image form

`context/Dockerfile` is the exact file that built the stacked image on the v234
runtime (`docker build --platform linux/amd64` on the prepared context, tagged
locally as `nexum-stacked:v16-prod-235-rc2`, never pushed). Apart from the
base digest, the release names in its paths, lock names and labels, it is the
v234 Dockerfile plus the offline, hash-checked install of the one delta wheel
(as in v232) and the native check that filelock 4.3.3 is installed. The
deployed image is that stacked image flattened into one data layer by
`flatten.Dockerfile` (`FROM scratch` + `COPY --from=<stacked image> / /`,
restating the stacked image's configuration), run with `--network none
--pull=false`. A proof compared the two: the flat image holds exactly the
stacked image's filesystem (586,028 entries, 9.25 GB of regular files; only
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
upstream archives from GitHub and the one pinned wheel from PyPI, extracts the
exact branding commit (without `docs/` and `ops/`), applies the source overlays
and compares every file, Git blob, SHA-256 and permission with
`context-files.json`. It refuses on any difference. GitHub may recompress
archives, so archive checksums there are informational; the extracted files
are what is verified. The wheel's size and SHA-256 must match exactly.

`--branding` takes a clone of the Nexum-Air repository at the pinned commit;
that repository also holds private host operations. The runtime application it
builds (`my_branding/`, `pyproject.toml`, `license.txt`) is published at the
top of this mirror, synced to the same commit.

EAM is MIT-licensed and private; it is not part of the AGPL Corresponding
Source offer, and a public reader cannot rebuild its layer from this mirror.
Without `--eam` the helper verifies the public context files (19,346) but
cannot produce a buildable context; `manifest.json` records EAM's commit and
Git tree. With both repositories the result was checked byte for byte and mode
for mode against the exact context that built the deployed image: 19,347
public files verified by `prepare.py`, and all 24,132 files, directories and
links (844 of them EAM's) compared by a separate script. The check ran from a
clean `git archive` of this mirror with fresh downloads and Python 3.14. A run
without `--eam` verified the 19,346 public files and reported the context as
not buildable, as expected. All runs found zero differences.

The final image is not claimed to be bit-for-bit reproducible: frontend
package downloads and file timestamps vary between builds.
