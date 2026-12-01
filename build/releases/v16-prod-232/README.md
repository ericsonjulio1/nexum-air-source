# v16-prod-232

Deployed and verified on 1 December 2026 (Pacific/Port_Moresby, 16:38; 06:38
UTC). Framework update built on the exact v231 image
(`sha256:8d6d22d5857dc10abbf32353c4b095b922e6b2b299896088b7924a7391c7ee04`):
Frappe 16.61.0, ERPNext 16.61.0, HRMS 16.60.1, CRM 16.5.0, Helpdesk 16.2.2,
Insights 3.51.0 and Gameplan 0.1.41. Payments 16.0.1, the Print Designer and
Telephony development heads and Drive 0.4.4 keep their v231 pins and are
re-extracted and re-verified unchanged. No app is added or renamed.

As in v231, every bundled upstream application is rebuilt from its pinned
upstream source. No upstream application is retained from the base image, so
this recipe needs no `retained-pristine/` files.

Branding is `3e2e5fbfb90f1d5ae13386f19ddbcde0f933e229` (v231's `5506837...`
plus: CRM 16.5's morning digest e-mail starts off and the false "sample data"
card is healed, the Teams (Gameplan 0.1.41) rail menu carries the suite icon
and ERP entry, the apps screen shows one Helpdesk tile instead of two, new
hand-drawn launcher icons, and number/KPI cards without an accent stripe).
Private EAM is `979506ab0494ccdb51b8a9e715ae82db10a15160` (v231's `63c51e3...`
with the EAM Financial Overview removed, by the owner's decision).

The deployed image is `ericsonjulio/erpnext:v16-prod-232`,
`sha256:ad9439ca6e92035789cc7a037cc684d0762784dbed4419d2f144f72b1e77cf2c`.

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

v232 keeps 267 pinned PyPI distributions and changes exactly one:
**plutoprint 0.22.0 -> 0.23.0**, because Frappe 16.61.0 requires
`plutoprint~=0.23.0`. The 0.23.0 wheel has no runtime dependencies. Nothing is
added or removed, and everything else stays byte-identical to v231.

The build installs the wheel offline and hash-verified
(`uv pip install --require-hashes --no-index --find-links`) in the same layer
as the editable app installs, and `context/v232-tools/verify-dependencies.py`
proves before and after that this is the whole delta (the 0.22.0
`plutoprint.libs/` files that 0.23.0 no longer ships leave with the replaced
version). The native import gate also renders an HTML page to a one-page PDF
with plutoprint 0.23.0 during the build, with its font cache kept out of the
image. The `my_branding` PlutoPrint guard (modification 10 in `SOURCES.md`) is
unchanged: no document or render request may select PlutoPrint at runtime.
The Dockerfile keeps v231's `ORT_DISABLE_TELEMETRY=1` and
`LITELLM_LOCAL_MODEL_COST_MAP=True`.

The wheel is an ordinary public PyPI package. **It is not vendored in this
repository.** `prepare.py` downloads it from `files.pythonhosted.org` using the
exact URL, size and SHA-256 recorded in
`context/v232-tools/python-delta-wheels.json`, the same way it downloads the
eleven upstream application archives from GitHub's codeload. A PyPI file's bytes
at a given URL never change, so a hash mismatch here is fatal.

## Modifications

`context/v232-tools/source-overlays.json` lists all 53 guarded files with the
SHA-256 of the pinned upstream file and of our version; the patched files are
in `context/v232-tools/source-overlay/`. `apply-source.py` refuses to run unless
every target is exactly the upstream file or exactly our version, and verifies
the result again inside the image. 16 of the 53 rows are verify-only guards:
the pinned upstream file already contains a fix we used to backport, and the
build proves it is still there. The other 37 change the upstream file:

- **CRM** (AGPLv3): `frontend/index.html` maps the remote Frappe Pulse
  telemetry client to the local no-op module
  `frontend/public/nexum-pulse-client-noop.js` (new file);
  `Dashboard/DashboardItem.vue` adds the suite's report-card classes;
  `frontend/src/composables/appMenu.js` (new in v232) shows the suite's single
  ERP entry instead of "Desk": the Desk entry is hidden when ERPNext is
  installed, otherwise it is titled "ERP" with the suite's ERP icon. CRM 16.5.0
  turned `UserDropdown.vue` into a shell over this menu, so the v231
  `UserDropdown.vue` row is retired and its three edits now live here.
- **Drive** (AGPLv3): `frontend/src/resources/permissions.js` shows the ERP
  entry instead of "Desk"; `package.json` builds with the pinned pnpm 10.34.9;
  `drive/install.py` (new in v232) runs `after_install`'s full-text index
  `ALTER TABLE` through `frappe.db.sql_ddl` (commit first, same SQL). Frappe
  16.61.0 runs `after_install` before the install commit, so the bare DDL
  raised `ImplicitCommitError` and Drive could not be installed on a new site.
- **Helpdesk** (AGPLv3): `desk/src/composables/useApps.ts` shows the ERP entry
  instead of "Desk"; `desk/src/components/ChartCardBase.vue` adds the report-card
  classes; `desk/yarn.lock` is the frozen frontend lock.
- **Insights** (AGPLv3): `frontend/src2/components/UserDropdown.vue` adds the
  suite Apps menu and Appearance choice and, new in v232, shows the branded
  Insights icon in the sidebar (the stock logo is inlined by the build, so the
  branding stylesheet cannot swap it); `frontend/src2/charts/components/ChartChrome.vue`
  adds the report-card class and padding.
- **Print Designer** (AGPLv3): `pdf_generator/pdf.py` resolves the PDF
  generator with Frappe's own format/builder/site precedence, including POST
  parameters.
- **HRMS** (GPLv3): `roster/src/components/NavBar.vue` relabels "Switch to
  Desk" as "Switch to ERP".
- **ERPNext** (GPLv3): `stock/doctype/delivery_trip/delivery_trip.py` escapes
  Contact fields stored as HTML, requires write permission for the contact
  fallback and customer notification, and renders notification templates with
  restricted globals (the same four hunks, merged onto 16.61.0);
  `islands/yarn.lock` is a frozen frontend lock.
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
  `plutoprint~=0.23.0` kept); `ui/yarn.lock` (frozen lock). New in v232:
  - `app.py`: a site in maintenance mode answers every request with
    "Session Stopped" (503) unless it explicitly sets
    `allow_reads_during_maintenance`. Frappe 16.61 changed that default to
    allow reads; we keep the earlier behaviour, which suspended sites rely on.
  - `studio/doctype/studio_app/studio_app.py`: `get_vite_dev_server_port`
    treats a missing `webserver_port` as bench's 8000 (the same line as upstream
    develop `a123a441`, not yet on version-16). Production benches set no
    `webserver_port`, so Studio app pages such as Helpdesk's `/help` portal
    raised `TypeError` and answered 500 on every site. The value only builds
    the developer-mode dev-server address.
- **Frappe Flow and Studio are opt-in** (MIT): eight overlays
  (`flow/api/guest.py`, `flow/daemon/lifecycle.py`, `flow/knowledge/ingest.py`,
  `flow/launcher.py`, `utils/modules.py`, `utils/user.py`, `www/flow/index.py`,
  `www/studio.py`) keep them off unless a site sets `enable_flow`: no Flow
  server, secret, vector store, launcher, navigation entry, `/flow` or
  `/studio` page. New in v232, `flow/api/guest.py` makes Frappe 16.61's guest
  Flow chat API (start, send, entries, can_stream) refuse every call while Flow
  is off. Studio apps such as Helpdesk's `/help` portal still render.

Compared with v231's 49 rows: 36 are unchanged, 12 were rebased onto the new
upstream bytes or rewritten (seven Frappe rows: `flow/daemon/lifecycle.py`,
`patches.txt`, `utils/print_format.py`, `utils/user.py`, `web_form.py`,
`www/flow/index.py` and `pyproject.toml`; ERPNext's `delivery_trip.py` and
three verify-only guards re-hashed on 16.61.0, `payment_request.py`,
`request_for_quotation.py` and `get_item_details.py`; and Insights'
`UserDropdown.vue`), 5 are new (Frappe `app.py`, `flow/api/guest.py` and
`studio_app.py`, CRM `appMenu.js`, Drive `install.py`) and 1 is retired (CRM
`UserDropdown.vue`). Retired rows' old artifacts stay in `source-overlay/`
because the build copied that directory whole; `apply-source.py` reads only the
listed rows.

Build-time patchers outside the overlays (unchanged from v231):

- `patch-installed-dependencies.py` with `patchers/patch-dependencies.py`
  gives each frappe-charts chart its own component configuration in the
  installed package (MIT), so the last chart drawn on a page no longer owns
  every other chart's callbacks. The reviewed package hashes are in
  `patchers/frappe-charts-reviewed.json`.
- `patchers/security/apply.py --verify` checks the 17 security entries in
  `patchers/security/manifest.json` (advisories listed there; v232 records the
  reviewed 16.61.0 bytes).
- `patchers/crm-pulse/verify.py` checks CRM's built assets for the telemetry
  import map.
- `framework.png` replaces Frappe's image with the Nexum Air mark.

New Dockerfile step in v232: after the frontend builds, the asset indexes
(`assets.json`, `assets-rtl.json`) drop 8 reviewed stale keys the base image
inherited (bundles removed upstream: ERPNext `bom_configurator`, Frappe
`user_onboarding`, HRMS `hierarchy-chart`, Insights `insights_nudge`; and apps
never installed here: Lending, Webshop) while they still name no file; the
build then fails if any `/assets/` value names a missing file.

`my_branding` also keeps its runtime guards (the Pulse import-map guard on every
branded frontend and the PlutoPrint PDF guard, both from v228).
`my_branding`'s `docs/` and `ops/` directories (design notes; host deploy,
backup and firewall scripts) are never read inside the image, so the build
context leaves them out. `prepare.py` archives the branding commit without
them (`excluded_paths` in `manifest.json`).

## Image form

`context/Dockerfile` is the exact file that built the stacked image on the v231
runtime (`docker build --platform linux/amd64` on the prepared context, tagged
locally as `nexum-stacked:v16-prod-232-rc12`, never pushed). The deployed image
is that stacked image flattened into one data layer by `flatten.Dockerfile`
(`FROM scratch` + `COPY --from=<stacked image> / /`, restating the stacked
image's configuration), run with `--network none --pull=false`. A proof
compared the two: the flat image holds exactly the stacked image's filesystem
(585,259 entries, 9.27 GB of regular files; only four directory modification
times differ, and hardlink grouping is identical) with an identical
configuration. As in v231, one Dockerfile step before the final checks removes
three dead build caches (`/home/frappe/.cache/yarn`, `/home/frappe/.cache/uv`,
`/home/frappe/.local/share/pnpm/store`).

## Reproducing the build context

```sh
python3 prepare.py NEW_DIRECTORY --branding PATH_TO_Nexum-Air [--eam PATH]
docker build --platform linux/amd64 NEW_DIRECTORY
```

Python 3.12+ and Git are required. The helper downloads the eleven pinned
upstream archives from GitHub, extracts the exact branding commit (without
`docs/` and `ops/`), downloads and hash-verifies the pinned dependency wheel
from PyPI, applies the source overlays and compares every file, Git blob,
SHA-256 and permission with `context-files.json`. It refuses on any difference.
GitHub may recompress archives, so archive checksums there are informational;
the extracted files are what is verified.

`--branding` takes a clone of the Nexum-Air repository at the pinned commit;
that repository also holds private host operations. The runtime application it
builds (`my_branding/`, `pyproject.toml`, `license.txt`) is published at the
top of this mirror, synced to the same commit.

EAM is MIT-licensed and private; it is not part of the AGPL Corresponding
Source offer, and a public reader cannot rebuild its layer from this mirror.
Without `--eam` the helper verifies the public context files (19,198) but
cannot produce a buildable context; `manifest.json` records EAM's commit and
Git tree. With both repositories the result was checked byte for byte and mode
for mode against the exact context that built the deployed image: 19,199
public files verified by `prepare.py`, and all 23,953 files, directories and
links (844 of them EAM's) compared by a separate script. The check ran from a
clean `git archive` of this commit with fresh downloads and Python 3.14. A run
without `--eam` verified the 19,198 public files and reported the context as
not buildable, as expected. All runs found zero differences.

The final image is not claimed to be bit-for-bit reproducible: frontend
package downloads and file timestamps vary between builds.
