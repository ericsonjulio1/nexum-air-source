# v16-prod-238

Deployed on 28 December 2026 (Pacific/Port_Moresby, 21:57; 11:57 UTC, when the
cutover had committed; the deployment finished at 11:58:58 UTC). A framework
release built on the exact v237 image
(`sha256:3c18b0afd61c21495b6a3e0d47570396ce59c52f16265dcad5f1f947c956cb82`):
Frappe moves from 16.65.0 to **16.68.0**, ERPNext from 16.63.0 to **16.64.1**,
HRMS from 16.60.3 to **16.62.0**, CRM from 16.8.0 to **16.10.0**, Helpdesk from
16.3.0 to **16.4.0**, Drive from 0.4.5 to **0.4.6**, Insights from 3.52.1 to
**3.52.2** and Gameplan from 0.1.56 to **0.1.68**. Payments 16.0.2 and the Print
Designer and Telephony development heads keep their v237 pins and are
re-extracted and re-verified unchanged. No app is added or renamed.

As in v231 to v237, every bundled upstream application is rebuilt from its
pinned upstream source. No upstream application is retained from the base
image, so this recipe needs no `retained-pristine/` files.

This release also moves three Python packages (see *Python dependencies*) and
vendors the WhatsApp screen components that CRM and Helpdesk now build from
(see *Vendored WhatsApp components*).

Branding is `0435a29d34ad0849b1f7e0e897ed61a05ba4cb2a` (v237's `6bfe56590d40`
plus the changes listed under *Branding* below); the branding runtime package
at the top of this mirror is synced to it by the commit "Sync to branding
0435a29 (image v16-prod-238)" that follows this recipe. Private EAM is
`fcbed190c1a4ef00ef67922a3dcb48a447203dda` (v237's `e69e037f0b3e` plus one
test-only commit; see *Reproducing the build context*).

The deployed image is `ericsonjulio/erpnext:v16-prod-238`,
`sha256:43159c2ef5c9482a4f56a1b86e443f620d48a5385d5a6a3b1147aeb2bde9a269`.

## Licences

| Licence | Applications |
|---|---|
| AGPLv3 | CRM, Drive, Gameplan, Helpdesk, Insights, Print Designer, Telephony |
| GPLv3 | ERPNext, HRMS |
| MIT | Frappe, Payments, the vendored frappe/whatsapp `ui/` files, `my_branding` (ours), EAM (ours, private) |

`my_branding` links to and modifies AGPLv3 applications at runtime, so the
deployed combination is offered under AGPLv3 §13. `manifest.json` records every
application's repository, version, commit and the SHA-256 of the archive the
build used. The licences of the three Python wheels are listed under *Python
dependencies*.

## What changed upstream

- **Frappe 16.68.0** (`1e59ebb8121933131de8bea83d58e8e6c80ac43b`, the
  version-16 head). My Settings gains a "Connect AI" tab and System Settings an
  AI Agents help section, both about MCP, which is off here (see *Branding*). A
  new print format made with the print format builder now starts on the
  PlutoPrint renderer; ours starts on Chrome (modification below). Flow no
  longer uses LiteLLM: `pyproject.toml` drops that requirement and pins
  `frappe-flow==0.1.31`. The shared `@framework/ui` package now needs
  `jsbarcode` (see *Frontend locks*). The `set_value` standard-field guard
  (GHSA-2c6h-wv85-fxvj) is still not fixed upstream, so our backport stays.
- **ERPNext 16.64.1** (`3eb2a9435466b6b12667f37d0ef8318ba4f0ca35`). Three
  verify-only security guards were re-hashed after review
  (`asset_capitalization.py`, `request_for_quotation.py` and
  `stock/get_item_details.py`); each guarded check is still there.
- **HRMS 16.62.0** (`e1cfb4c16c6370ef857a32c7898effe4c5387c2d`). HRMS has a new
  `islands/` frontend build, which the Dockerfile installs from a frozen lock.
  The verify-only guard `salary_structure.py` was re-hashed: upstream adds
  permission checks above the salary-component search and keeps its input
  sanitising (GHSA-jfmr-9jv9-mrw4).
- **CRM 16.10.0** (`3f710ff8f656032a52e9ba7a582d760d78df0d2a`). CRM's WhatsApp
  screens now come from the shared `@whatsapp/ui` package, which CRM clones
  during its build when the WhatsApp app is not beside it. CRM's MCP gateway
  connector now skips the site's own consent screen upstream; ours does not
  (modification below).
- **Helpdesk 16.4.0** (`251c77ee432d943c5bba371a517c7b3c858e8346`). Helpdesk
  builds its WhatsApp screens the same way.
- **Drive 0.4.6** (`08942ad069ce3289125109b20ddf5f1386a5e7d5`, the commit the
  annotated tag points to). Drive creates its full-text index through
  `frappe.db.sql_ddl` itself, so our change to `drive/install.py` is no longer
  applied; the file is now a verify-only guard.
- **Insights 3.52.2** (`92b117a039cf0fbb075f3c39661140f4d83474dc`). Our three
  menu and chart files apply byte for byte.
- **Gameplan 0.1.68** (`fe40ff737aa1db809477fe556eaa0b6c5d08f1c4`, the commit
  the annotated tag points to). Gameplan adds public spaces, which people can
  read without signing in once the server administrator sets
  `gameplan_public_access_enabled`. That switch is off on Nexum Air sites
  (modification below).

## Python dependencies

The Python environment keeps **268** pinned PyPI distributions; three move:

| Changed | Why | Licence (from the wheel's own metadata) |
|---|---|---|
| **frappe-flow 0.1.30 → 0.1.31** | Frappe 16.68.0 pins it | MIT |
| **pypdf 6.21.4 → 7.4.2** | fixes GHSA-vxwm-8m4v-3m2w; Frappe pins `==6.21.4`, so our `pyproject.toml` overlay states `==7.4.2` | BSD-3-Clause |
| **sqlparse 0.6.0 → 0.6.1** | fixes GHSA-xmww-55xg-h3vc | BSD (classifier "BSD License"; the licence file is the three-clause text) |

Nothing is added or removed. Frappe 16.68.0 and frappe-flow 0.1.31 no longer
require litellm; the image still contains the distribution v237 had. orjson
stays replaced by meteorjson 3.13.0 and its shim, as in v237; both are in the
base image.

The Dockerfile installs the three wheels offline and hash-verified
(`uv pip install --no-deps --no-index --find-links --require-hashes
--only-binary :all: --reinstall -r python-delta-wheels.lock`), installs the
editable apps, and runs the single `uv pip check`.
`context/v238-tools/python-security-v238.lock` is the after-lock,
`python-security-v237.lock` the before-lock, and `python-delta-wheels.lock` the
three-line install lock; `verify-dependencies.py` proves before and after the
build that the environment changes by exactly this delta. `prepare.py`
downloads the three wheels from files.pythonhosted.org and refuses on any size
or SHA-256 mismatch; the wheel bytes are not vendored in this repository.

## Vendored WhatsApp components

CRM 16.10.0 and Helpdesk 16.4.0 compile their WhatsApp screens from
`@whatsapp/ui`, the `ui/` directory of <https://github.com/frappe/whatsapp>, and
would clone that repository during the build. This recipe never clones it: it
vendors the directory from tag `v1.9.0`
(`6b4ff4975101b38e407907dd907a3decc2a03e61`), unmodified, once for each
application:

- `context/v238-tools/source-overlay/apps/crm/frontend/.cache/whatsapp/v1.9.0/ui/`
- `context/v238-tools/source-overlay/apps/helpdesk/desk/.cache/whatsapp/v1.9.0/ui/`

Each copy has 181 files and is upstream's Git tree
`d3c80280ae586d62378f1a4ea8bbfa837460d7fb`. The files are MIT-licensed, author
Frappe Technologies Pvt. Ltd. (as stated in the package's own `package.json`).
Upstream keeps the licence at the root of its repository, outside `ui/`, so it
is reproduced here verbatim as
[`licenses/frappe-whatsapp-v1.9.0-license.txt`](licenses/frappe-whatsapp-v1.9.0-license.txt)
and applies to both copies. Its copyright line is an unfilled template upstream
("[year] [fullname]"); we have not changed it.

The WhatsApp application itself is not installed on Nexum Air. CRM and Helpdesk
show these screens only on a site where it is, so they stay hidden.

## Modifications

`context/v238-tools/source-overlays.json` lists all 434 guarded files with the
SHA-256 of the pinned upstream file and of our version; the patched files are
in `context/v238-tools/source-overlay/`. `apply-source.py` refuses to run unless
every target is exactly the upstream file or exactly our version, and verifies
the result again inside the image. 362 of the 434 rows are the vendored
WhatsApp files above. Of the other 72, 17 are verify-only guards (the pinned
upstream file already contains a fix we used to apply, and the build proves it
is still there) and 55 change or add a file.

Compared with v237's 60 rows, **41 are unchanged byte for byte, 19 were rebased
or re-hashed onto the new upstream bytes, and 374 are new** (362 vendored, 12
others); none is retired:

- New (12): CRM `frontend/whatsapp-ui.js`; Helpdesk `desk/whatsapp-ui.js`;
  Gameplan `gameplan/www/robots.py`, `frontend/src/utils/visibility.ts` and
  `frontend/src/components/Settings/GeneralSettings.vue`; Frappe
  `print_format.py` and `print_format.js`; and five frontend locks (Frappe
  `flow/`, `island-toolchain/` and `studio/frontend/`; HRMS `islands/`; Insights
  `frontend/`).
- Rebased (14): Frappe `cache_manager.py`, `system_settings.json`,
  `flow/knowledge/ingest.py`, `flow/lib/model.py`, `patches.txt`,
  `utils/print_format.py`, `utils/user.py`, `pyproject.toml` and `ui/yarn.lock`;
  ERPNext `islands/yarn.lock`; CRM `crm/hooks.py` and `crm/api/connector.py`;
  Helpdesk `desk/yarn.lock`; Gameplan `data/changelog.ts`. Behaviour is unchanged
  except where the list below says so.
- Verify-only guards re-hashed after review (5): ERPNext
  `asset_capitalization.py`, `request_for_quotation.py` and
  `stock/get_item_details.py`; HRMS `salary_structure.py`; and Drive
  `drive/install.py`, which changed the file until v237.

All modifications, by application:

- **CRM** (AGPLv3): `crm/api/connector.py` gives the MCP gateway connector no
  default gateway: unless the server administrator sets `mcp_gateway_url` in
  site config, no OAuth client is created on install or migrate and
  `return_to_connector` refuses every address. New in v238, for a site that does
  set the key: the site's own consent screen stays on (upstream now skips it),
  and a migrate resets only the client's sign-in fields, so the name, scopes and
  consent setting an administrator chose are kept. `frontend/whatsapp-ui.js`
  (new) builds the WhatsApp screens from the vendored files and stops the build
  if they are missing, instead of cloning. `frontend/index.html` maps the remote
  Frappe Pulse telemetry client to the local no-op module
  `frontend/public/nexum-pulse-client-noop.js` (new file);
  `Dashboard/DashboardItem.vue` adds the suite's report-card classes;
  `frontend/src/composables/appMenu.js` shows the suite's single ERP entry
  instead of "Desk" (hidden when ERPNext is installed, otherwise titled "ERP"
  with the suite's ERP icon); `crm/hooks.py` declares its `app_logo_url`.
- **Gameplan** (AGPLv3): offline reading is off. `frontend/src/offline.ts`
  registers no service worker and removes one an earlier build registered;
  `src/data/offlineDownloads.ts` never downloads discussions;
  `Settings/OfflineSettingsPanel.vue` shows the switch disabled. New in v238,
  while public access is off: `src/utils/visibility.ts` does not offer the
  Public choice for a space, `Settings/GeneralSettings.vue` hides the "Public
  reading" row, and `gameplan/www/robots.py` serves the site's `/robots.txt`
  exactly as configured, without Gameplan's own rules. With
  `gameplan_public_access_enabled` set, all three behave as upstream.
  `src/data/changelog.ts` announces neither offline reading nor public spaces.
- **Drive** (AGPLv3): `frontend/src/resources/permissions.js` shows the ERP
  entry instead of "Desk"; `package.json` builds with the pinned pnpm 10.34.9.
- **Helpdesk** (AGPLv3): `desk/whatsapp-ui.js` (new) is CRM's change for
  Helpdesk; `desk/src/composables/useApps.ts` shows the ERP entry instead of
  "Desk"; `desk/src/components/ChartCardBase.vue` adds the report-card classes;
  `desk/yarn.lock` is the frozen frontend lock.
- **Insights** (AGPLv3): `frontend/src2/components/user_menu.ts` carries the
  suite Apps menu in place of "Switch to Desk" and, where the suite theme is
  loaded, the suite Appearance choice; `UserDropdown.vue` shows the branded
  Insights icon; `ChartChrome.vue` adds the report-card class and padding;
  `frontend/yarn.lock` (new) is a frozen frontend lock.
- **Print Designer** (AGPLv3): `pdf_generator/pdf.py` resolves the PDF
  generator with Frappe's own format/builder/site precedence, including POST
  parameters.
- **HRMS** (GPLv3): `roster/src/components/NavBar.vue` relabels "Switch to
  Desk" as "Switch to ERP"; `islands/yarn.lock` (new) is a frozen frontend lock.
- **ERPNext** (GPLv3): `stock/doctype/delivery_trip/delivery_trip.py` escapes
  Contact fields stored as HTML, requires write permission for the contact
  fallback and customer notification, and renders notification templates with
  restricted globals; `islands/yarn.lock` is a frozen frontend lock.
- **Frappe** (MIT): `printing/doctype/print_format/print_format.py` and
  `print_format.js` (new in v238) start a new print format on Chrome, as Frappe
  16.67 did: `my_branding` refuses to save or print a PlutoPrint format, so
  upstream's new default would have blocked creating one. `client.py` (the
  `set_value` standard-field guard, GHSA-2c6h-wv85-fxvj); `cache_manager.py`
  (sidebar links of untagged doctypes and pages stay visible to
  non-Administrator users); `desk/doctype/sidebar/sidebar.py` (code-only modules
  never collide with sidebar names);
  `public/js/frappe/widgets/chart_widget.js` (a replaced or empty-state chart is
  released); `utils/print_format.py` and `tests/test_bulk_pdf_limits.py`
  (bulk-PDF options are validated, and a PDF password only encrypts the merged
  file); `website/doctype/web_form/web_form.py` (an authorized Web Form
  attachment saves); `system_settings.json` and `patches.txt` (MCP stays off by
  default and after migration); `pyproject.toml` (`pypdf==7.4.2` instead of
  `==6.21.4`, `meteorjson[orjson]~=3.13.0` instead of `orjson~=3.11.5`, exact
  GitPython 3.2.1 and Pillow 13.0.0); `app.py` (a site in maintenance mode
  answers every request with "Session Stopped" (503) unless it explicitly sets
  `allow_reads_during_maintenance`); and four frozen frontend locks.
- **Frappe Flow and Studio are opt-in** (MIT): nine overlays
  (`flow/api/guest.py`, `flow/daemon/lifecycle.py`, `flow/knowledge/ingest.py`,
  `flow/launcher.py`, `flow/lib/model.py`, `utils/modules.py`, `utils/user.py`,
  `www/flow/index.py`, `www/studio.py`) keep them off unless a site sets
  `enable_flow`: no Flow server, secret, vector store, launcher, navigation
  entry, `/flow` or `/studio` page; the guest Flow chat API refuses every call;
  and `is_enabled()` reads False. Studio apps such as Helpdesk's `/help` portal
  still render.

### Frontend locks

Frappe's shared `@framework/ui` package now needs `jsbarcode`, and most of the
applications that link it do not list it in their own lock. Yarn's
`--frozen-lockfile` does not notice that and would fetch whatever version is
newest on the day of the build. Eight `yarn.lock` files (three from v237, five
new) therefore pin it at 3.11.6, the version in Frappe's own lock; the HRMS one
also pins the other packages its new build takes from `@framework/ui`.

Retired rows' old artifacts (v232 and earlier) stay in `source-overlay/`
because the build copied that directory whole; `apply-source.py` reads only the
listed rows.

Build-time patchers outside the overlays (unchanged from v237 byte for byte,
except that `patchers/security/manifest.json` records the v238 reviews of its
entries):

- `patch-installed-dependencies.py` with `patchers/patch-dependencies.py`
  gives each frappe-charts chart its own component configuration in the
  installed package (MIT), so the last chart drawn on a page no longer owns
  every other chart's callbacks. The reviewed package hashes are in
  `patchers/frappe-charts-reviewed.json`.
- `patchers/security/apply.py --verify` checks the security entries in
  `patchers/security/manifest.json` (advisories listed there).
- `patchers/crm-pulse/verify.py` checks CRM's built assets for the telemetry
  import map.
- `framework.png` replaces Frappe's image with the Nexum Air mark.

As in v232 to v237, after the frontend builds the asset indexes
(`assets.json`, `assets-rtl.json`) drop 8 reviewed stale keys the base image
inherited while they still name no file, and the build fails if any `/assets/`
value names a missing file.

## Branding

`my_branding` `0435a29` adds to v237's `6bfe565` (MIT, runtime package
published at the top of this mirror by the sync commit that follows this
recipe):

- A new owner lands on Home (`owner_landing.py`, `hooks.py`). A user who becomes
  a System Manager and has no default workspace gets Home as soon as the user is
  saved; until now that happened only at the next migrate. A workspace someone
  has already chosen is never changed.
- Frappe's "Connect AI" tab in My Settings is hidden while MCP is off (`boot.py`,
  `public/js/compatibility.js`), and so is the AI Agents help in System Settings
  (`public/js/system_settings.js`). The MCP switch itself stays visible, and
  turning it on brings both back.
- Tests only: offline, browser-script and bench tests for these, and a Helpdesk
  test follows Helpdesk 16.4.0's ticket `source` field.

`my_branding` also keeps its runtime guards (the Pulse import-map guard on every
branded frontend and the PlutoPrint PDF guard, both from v228).
`my_branding`'s `docs/` and `ops/` directories (design notes; host deploy,
backup and firewall scripts) are never read inside the image, so the build
context leaves them out. `prepare.py` archives the branding commit without
them (`excluded_paths` in `manifest.json`).

## Image form

`context/Dockerfile` is the exact file that built the stacked image on the v237
runtime (`docker build --platform linux/amd64` on the prepared context, tagged
locally as `nexum-stacked:v16-prod-238-rc3`, never pushed). Apart from the
base digest and the release names in its paths, lock names and labels, it
differs from the v237 Dockerfile in the dependency step described above (and
its checks of pypdf, sqlparse and frappe-flow) and in the frozen install of
HRMS's new `islands/` build. The deployed image is that stacked image flattened
into one data layer by `flatten.Dockerfile` (`FROM scratch` +
`COPY --from=<stacked image> / /`, restating the stacked image's
configuration), run with `--network none --pull=false`. A proof compared the
two: the flat image holds exactly the stacked image's filesystem (616,509
entries, 9.63 GB of regular files; only four directory modification times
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
overlays (the vendored WhatsApp files included) and compares every file, Git
blob, SHA-256 and permission with `context-files.json`. It refuses on any
difference. GitHub may recompress archives, so archive checksums there are
informational; the extracted files are what is verified. Each wheel's size and
SHA-256 must match exactly.

`--branding` takes a clone of the Nexum-Air repository at the pinned commit;
that repository also holds private host operations. The runtime application it
builds (`my_branding/`, `pyproject.toml`, `license.txt`) is published at the
top of this mirror; `SOURCES.md` states any difference from that commit.

EAM is MIT-licensed and private; it is not part of the AGPL Corresponding
Source offer, and a public reader cannot rebuild its layer from this mirror.
v238's EAM commit changes three test files only. Without `--eam` the helper
verifies the public context files (20,699) but cannot produce a buildable
context; `manifest.json` records EAM's commit and Git tree. With both
repositories the result was checked byte for byte and mode for mode against the
exact context that built the deployed image: 20,700 public files verified by
`prepare.py`, and all 25,650 files, directories and links (845 of them
EAM's) compared by a separate script, with fresh downloads and Python 3.14. It
found zero differences.

The final image is not claimed to be bit-for-bit reproducible: frontend
package downloads and file timestamps vary between builds.
