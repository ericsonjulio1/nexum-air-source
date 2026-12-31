# v16-prod-239

Deployed on 31 December 2026 (Pacific/Port_Moresby, 20:54; the cutover had
committed by 10:54:48 UTC and the deployment had finished by 10:57:03 UTC). A
small release built on the exact v238 image
(`sha256:43159c2ef5c9482a4f56a1b86e443f620d48a5385d5a6a3b1147aeb2bde9a269`).
Its main change is a repair: PDFs with a letterhead print again (see *The
letterhead repair*). Gameplan moves from 0.1.68 to **0.1.69**, and Print Designer
and Telephony move to newer commits of their development branches. Frappe
16.68.0, ERPNext 16.64.1, HRMS 16.62.0, CRM 16.10.0, Helpdesk 16.4.0, Drive
0.4.6, Insights 3.52.2 and Payments 16.0.2 keep their v238 pins and are
re-extracted and re-verified unchanged. No app is added or renamed, and no
Python dependency changes.

As in v231 to v238, every bundled upstream application is rebuilt from its
pinned upstream source. No upstream application is retained from the base
image, so this recipe needs no `retained-pristine/` files.

Branding is `314d6be42512daf53cc7c813149d617807de0cc6`; the branding runtime
package at the top of this mirror is that commit's, byte for byte (see
*Branding*). Private EAM is `fcbed190c1a4ef00ef67922a3dcb48a447203dda`, unchanged
from v238 (see *Reproducing the build context*).

The deployed image is `ericsonjulio/erpnext:v16-prod-239`,
`sha256:4f974eda841c2347ca506206f5d2159d35fd7693186e1d34d0003732ce0393b4`.

## Licences

| Licence | Applications |
|---|---|
| AGPLv3 | CRM, Drive, Gameplan, Helpdesk, Insights, Print Designer, Telephony |
| GPLv3 | ERPNext, HRMS |
| MIT | Frappe, Payments, the vendored frappe/whatsapp `ui/` files, `my_branding` (ours), EAM (ours, private) |

`my_branding` links to and modifies AGPLv3 applications at runtime, so the
deployed combination is offered under AGPLv3 §13. `manifest.json` records every
application's repository, version, commit and the SHA-256 of the archive the
build used.

## The letterhead repair

v238 moved the pypdf library to 7.4.2. pypdf 7 changes a page only when the page
belongs to the document being written, and Frappe 16.68.0 still edits pages of
the document it has just read when it adds a header or a footer. In v238, a PDF
made by the Chrome renderer with a letterhead header or footer therefore failed;
the same PDF without a letterhead, and formats that use wkhtmltopdf, were not
affected.

- `frappe/utils/pdf_generator/pdf_merge.py` (new overlay): the header, the body
  and the footer are copied into documents of their own before they are merged.
- `frappe/utils/print_format.py` (an overlay we already carried): the bookmarks
  of a bulk PDF are created with named arguments, which pypdf 7 requires.
- `frappe/tests/test_pdf.py` (new overlay, a test file): two tests add a script
  to a PDF in the way pypdf 7 offers.

The change is a port of Frappe's own fix on its development branch
(`cfbf70dc5`) onto 16.68.0. That commit also changes
`frappe/utils/print_format_generator.py`; this part is not needed on 16.68.0,
which only reads from the page in question. Print Designer has its own copy of
the merge code, and its new pin carries the same fix.

## What changed upstream

- **Gameplan 0.1.69** (`f2ece7f8c983bbc604614fb224c3bcd9f04292d1`, the commit
  the annotated tag points to). The endpoints that answer without signing in
  declare which HTTP methods they accept. No patch, DocType, frontend or
  dependency change.
- **Print Designer** (`0054c6f11c152168b300bff6ec680dde32da8312`, the head of
  `develop`, three commits). The pypdf 7 fix of its header merge, and toolbar
  icon names for Frappe 15 (no effect on Frappe 16).
- **Telephony** (`ce3eed5283b4145c4d9fd9e79f3fc24aff0a5896`, the head of
  `develop`, ten commits). The Exotel webhook token is stored as a password
  field (one patch converts an existing token); call events go only to the agent
  on the call; callback addresses use the site's own host name; and the webhooks
  declare which HTTP methods they accept.

## Python dependencies

No Python dependency changes: the **268** pinned PyPI distributions are v238's.
`context/v239-tools/python-security-v239.lock` (the after-lock) is byte-identical
to `python-security-v238.lock` (v238's after-lock), `python-delta-wheels.lock` is
empty and `python-delta-wheels.json` lists no wheel, so the build installs no
wheel and `prepare.py` downloads none. The editable app installs run offline with
`--no-deps`, and `verify-dependencies.py` proves before and after the build that
the environment equals the v238 lock (`expected-runtime-inventory.json` and
`runtime-wheels-v238.json` describe that base).

## Vendored WhatsApp components

As in v238, CRM and Helpdesk compile their WhatsApp screens from `@whatsapp/ui`,
the `ui/` directory of <https://github.com/frappe/whatsapp> at tag `v1.9.0`
(`6b4ff4975101b38e407907dd907a3decc2a03e61`), and this recipe carries that
directory, unmodified, once for each application instead of cloning the
repository:

- `context/v239-tools/source-overlay/apps/crm/frontend/.cache/whatsapp/v1.9.0/`
- `context/v239-tools/source-overlay/apps/helpdesk/desk/.cache/whatsapp/v1.9.0/`

Each `ui/` copy has 181 files and is upstream's Git tree
`d3c80280ae586d62378f1a4ea8bbfa837460d7fb`. The files are MIT-licensed, author
Frappe Technologies Pvt. Ltd. (as stated in the package's own `package.json`).
Upstream keeps the licence at the root of its repository, outside `ui/`. New in
v239: that file, `license.txt`, is reproduced verbatim beside each `ui/` copy, so
the licence text is also in the image (v238's recipe had it in its `licenses/`
directory). Its copyright line is an unfilled template upstream
("[year] [fullname]"); we have not changed it.

The WhatsApp application itself is not installed on Nexum Air. CRM and Helpdesk
show these screens only on a site where it is, so they stay hidden.

## Modifications

`context/v239-tools/source-overlays.json` lists all 438 guarded files with the
SHA-256 of the pinned upstream file and of our version; the patched files are
in `context/v239-tools/source-overlay/`. `apply-source.py` refuses to run unless
every target is exactly the upstream file or exactly our version, and verifies
the result again inside the image. 364 of the 438 rows are the vendored WhatsApp
files above (362 interface files and the two licence files). Of the other 74, 17
are verify-only guards (the pinned upstream file already contains a fix we used
to apply, and the build proves it is still there) and 57 change or add a file.

Compared with v238's 434 rows, **433 are unchanged byte for byte, one is
rewritten and four are new**; none is retired:

- Rewritten (1): Frappe `utils/print_format.py`.
- New (4): Frappe `utils/pdf_generator/pdf_merge.py` and `tests/test_pdf.py`, and
  the WhatsApp `license.txt` for CRM and for Helpdesk.

All modifications, by application:

- **CRM** (AGPLv3): `crm/api/connector.py` gives the MCP gateway connector no
  default gateway: unless the server administrator sets `mcp_gateway_url` in
  site config, no OAuth client is created on install or migrate and
  `return_to_connector` refuses every address. For a site that does set the key,
  the site's own consent screen stays on, and a migrate resets only the client's
  sign-in fields, so the name, scopes and consent setting an administrator chose
  are kept. `frontend/whatsapp-ui.js` builds the WhatsApp screens from the
  vendored files and stops the build if they are missing, instead of cloning.
  `frontend/index.html` maps the remote Frappe Pulse telemetry client to the
  local no-op module `frontend/public/nexum-pulse-client-noop.js` (a file we
  add); `Dashboard/DashboardItem.vue` adds the suite's report-card classes;
  `frontend/src/composables/appMenu.js` shows the suite's single ERP entry
  instead of "Desk" (hidden when ERPNext is installed, otherwise titled "ERP"
  with the suite's ERP icon); `crm/hooks.py` declares its `app_logo_url`.
- **Gameplan** (AGPLv3): offline reading is off. `frontend/src/offline.ts`
  registers no service worker and removes one an earlier build registered;
  `src/data/offlineDownloads.ts` never downloads discussions;
  `Settings/OfflineSettingsPanel.vue` shows the switch disabled. While public
  access is off: `src/utils/visibility.ts` does not offer the Public choice for a
  space, `Settings/GeneralSettings.vue` hides the "Public reading" row, and
  `gameplan/www/robots.py` serves the site's `/robots.txt` exactly as configured,
  without Gameplan's own rules. With `gameplan_public_access_enabled` set, all
  three behave as upstream. `src/data/changelog.ts` announces neither offline
  reading nor public spaces.
- **Drive** (AGPLv3): `frontend/src/resources/permissions.js` shows the ERP
  entry instead of "Desk"; `package.json` builds with the pinned pnpm 10.34.9.
- **Helpdesk** (AGPLv3): `desk/whatsapp-ui.js` is CRM's change for Helpdesk;
  `desk/src/composables/useApps.ts` shows the ERP entry instead of "Desk";
  `desk/src/components/ChartCardBase.vue` adds the report-card classes;
  `desk/yarn.lock` is the frozen frontend lock.
- **Insights** (AGPLv3): `frontend/src2/components/user_menu.ts` carries the
  suite Apps menu in place of "Switch to Desk" and, where the suite theme is
  loaded, the suite Appearance choice; `UserDropdown.vue` shows the branded
  Insights icon; `ChartChrome.vue` adds the report-card class and padding;
  `frontend/yarn.lock` is a frozen frontend lock.
- **Print Designer** (AGPLv3): `pdf_generator/pdf.py` resolves the PDF
  generator with Frappe's own format/builder/site precedence, including POST
  parameters.
- **HRMS** (GPLv3): `roster/src/components/NavBar.vue` relabels "Switch to
  Desk" as "Switch to ERP"; `islands/yarn.lock` is a frozen frontend lock.
- **ERPNext** (GPLv3): `stock/doctype/delivery_trip/delivery_trip.py` escapes
  Contact fields stored as HTML, requires write permission for the contact
  fallback and customer notification, and renders notification templates with
  restricted globals; `islands/yarn.lock` is a frozen frontend lock.
- **Frappe** (MIT): `utils/pdf_generator/pdf_merge.py`, `utils/print_format.py`
  and `tests/test_pdf.py` are the letterhead repair above. `print_format.py`
  also, with `tests/test_bulk_pdf_limits.py`, validates bulk-PDF options, and a
  PDF password only encrypts the merged file.
  `printing/doctype/print_format/print_format.py` and `print_format.js` start a
  new print format on Chrome: `my_branding` refuses to save or print a PlutoPrint
  format, so upstream's default would block creating one. `client.py` guards
  standard fields in `set_value`; `cache_manager.py` keeps sidebar links of
  untagged doctypes and pages visible to non-Administrator users;
  `desk/doctype/sidebar/sidebar.py` makes code-only modules never collide with
  sidebar names; `public/js/frappe/widgets/chart_widget.js` releases a replaced or
  empty-state chart; `website/doctype/web_form/web_form.py` lets an authorized Web
  Form attachment save; `system_settings.json` and `patches.txt` keep MCP off by
  default and after migration; `pyproject.toml` states the versions the image
  installs (`pypdf==7.4.2`, `meteorjson[orjson]~=3.13.0` instead of orjson, exact
  GitPython 3.2.1 and Pillow 13.0.0); `app.py` answers every request of a site in
  maintenance mode with "Session Stopped" (503) unless the site explicitly sets
  `allow_reads_during_maintenance`; and four `yarn.lock` files are frozen frontend
  locks.
- **Frappe Flow and Studio are opt-in** (MIT): nine overlays
  (`flow/api/guest.py`, `flow/daemon/lifecycle.py`, `flow/knowledge/ingest.py`,
  `flow/launcher.py`, `flow/lib/model.py`, `utils/modules.py`, `utils/user.py`,
  `www/flow/index.py`, `www/studio.py`) keep them off unless a site sets
  `enable_flow`: no Flow server, secret, vector store, launcher, navigation
  entry, `/flow` or `/studio` page; the guest Flow chat API refuses every call;
  and `is_enabled()` reads False. Studio apps such as Helpdesk's `/help` portal
  still render.

The eight frozen `yarn.lock` files (Frappe `ui/`, `flow/`, `island-toolchain/`
and `studio/frontend/`; ERPNext and HRMS `islands/`; Helpdesk `desk/`; Insights
`frontend/`) are v238's; the [v238 recipe](../v16-prod-238/README.md) explains
them. Retired rows' old artifacts (v232 and earlier) stay in `source-overlay/`
because the build copied that directory whole; `apply-source.py` reads only the
listed rows.

Build-time patchers outside the overlays (unchanged from v238 byte for byte):

- `patch-installed-dependencies.py` with `patchers/patch-dependencies.py`
  gives each frappe-charts chart its own component configuration in the
  installed package (MIT), so the last chart drawn on a page no longer owns
  every other chart's callbacks. The reviewed package hashes are in
  `patchers/frappe-charts-reviewed.json`.
- `patchers/security/apply.py --verify` checks that the patches listed in
  `patchers/security/manifest.json` are in place.
- `patchers/crm-pulse/verify.py` checks CRM's built assets for the telemetry
  import map.
- `framework.png` replaces Frappe's image with the Nexum Air mark.

As in v232 to v238, after the frontend builds the asset indexes
(`assets.json`, `assets-rtl.json`) drop 8 reviewed stale keys the base image
inherited while they still name no file, and the build fails if any `/assets/`
value names a missing file.

## Branding

`my_branding` `314d6be` changes only the wording of two comments of v238's
`0435a29` (`owner_landing.py` and its test); no code differs. v238's published
copy already had the present wording, so the runtime package at the top of this
mirror needed no new sync: `my_branding/` is Git tree
`bb7a76f3c1443ba77e317abbedd7ee9aa5ff7c2d`, the deployed commit's own.

`my_branding`'s `docs/` and `ops/` directories (design notes; host deploy,
backup and firewall scripts) are never read inside the image, so the build
context leaves them out. `prepare.py` archives the branding commit without
them (`excluded_paths` in `manifest.json`).

## Image form

`context/Dockerfile` is the exact file that built the stacked image on the v238
runtime (`docker build --platform linux/amd64` on the prepared context, tagged
locally as `nexum-stacked:v16-prod-239-rc1`, never pushed). Apart from the
base digest, the source commits in its labels and the release names in its
paths, lock names, labels and comments, it differs from the v238 Dockerfile in
one command only: no wheel is installed. The deployed image is that stacked
image flattened into one data layer by `flatten.Dockerfile` (`FROM scratch` +
`COPY --from=<stacked image> / /`, restating the stacked image's
configuration), run with `--network none --pull=false`. A proof compared the
two: the flat image holds exactly the stacked image's filesystem (617,176
entries, 9.64 GB of regular files; only four directory modification times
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
`docs/` and `ops/`), applies the source overlays (the vendored WhatsApp files
included) and compares every file, Git blob, SHA-256 and permission with
`context-files.json`. It refuses on any difference. GitHub may recompress
archives, so archive checksums there are informational; the extracted files are
what is verified.

`--branding` takes a clone of the Nexum-Air repository at the pinned commit;
that repository also holds private host operations. The runtime application it
builds (`my_branding/`, `pyproject.toml`, `license.txt`) is published at the
top of this mirror, byte for byte.

EAM is MIT-licensed and private; it is not part of the AGPL Corresponding
Source offer, and a public reader cannot rebuild its layer from this mirror.
Without `--eam` the helper verifies the public context files (20,708) but cannot
produce a buildable context; `manifest.json` records EAM's commit and Git tree.
With both repositories the result was checked byte for byte and mode for mode
against the exact context that built the deployed image: 20,709 public files
verified by `prepare.py`, and all 25,661 files, directories and links (845 of
them EAM's) compared by a separate script, with fresh downloads and Python
3.14. It found zero differences.

The final image is not claimed to be bit-for-bit reproducible: frontend
package downloads and file timestamps vary between builds.
