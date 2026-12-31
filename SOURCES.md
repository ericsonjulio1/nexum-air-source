# Nexum Air — Source Code & Licensing

Nexum Air is a hosted (SaaS) service operated by **Nordstern Engineering Design
Services** (Philippines). It is built on the [Frappe](https://frappeframework.com)
framework and a number of Frappe/ERPNext applications, several of which are
licensed under the **GNU Affero General Public License v3 (AGPLv3)**.

AGPLv3 §13 requires that anyone interacting with these programs over a network be
offered the **Corresponding Source** of the version running, at no charge. This
file is that offer. It lists every bundled application, its license, the exact
upstream commit we run, and our modifications.

> This is a developer/compliance document, not legal advice.

## How to obtain the Corresponding Source

- **Upstream apps** (the 11 Frappe/ERPNext apps below): the exact source we run is
  the upstream repository at the pinned commit listed in the table. These are
  public.
- **Our modifications** — the `my_branding` application (this repository) and the
  patches we apply to bundled apps at build time (see *Modifications* below). The
  complete source and build instructions for the AGPL-covered applications and
  our published modifications are available at
  **<https://github.com/ericsonjulio1/nexum-air-source>** (also available at no charge
  by emailing **hello@nexumair.com**; offer page: <https://nexumair.com/source.html>).

## v239 applications, licenses, and pinned commits

| App | License | Upstream | Version | Pinned commit |
|-----|---------|----------|---------|---------------|
| frappe (framework) | MIT | https://github.com/frappe/frappe | 16.68.0 | `1e59ebb81219` |
| erpnext | GPLv3 | https://github.com/frappe/erpnext | 16.64.1 | `3eb2a9435466` |
| hrms | GPLv3 | https://github.com/frappe/hrms | 16.62.0 | `e1cfb4c16c63` |
| payments | MIT | https://github.com/frappe/payments | 16.0.2 | `b51f7a9887e1` |
| **print_designer** | **AGPLv3** | https://github.com/frappe/print_designer | 1.6.5 (develop) | `0054c6f11c15` |
| **insights** | **AGPLv3** | https://github.com/frappe/insights | 3.52.2 | `92b117a039cf` |
| **helpdesk** | **AGPLv3** | https://github.com/frappe/helpdesk | 16.4.0 | `251c77ee432d` |
| **crm** | **AGPLv3** | https://github.com/frappe/crm | 16.10.0 | `3f710ff8f656` |
| **gameplan** | **AGPLv3** | https://github.com/frappe/gameplan | 0.1.69 | `f2ece7f8c983` |
| **drive** | **AGPLv3** | https://github.com/frappe/drive | 0.4.6 | `08942ad069ce` |
| **telephony** | **AGPLv3** | https://github.com/frappe/telephony | develop | `ce3eed5283b4` |
| my_branding | MIT* | https://github.com/ericsonjulio1/nexum-air-source | | `314d6be42512` |

Like v238, the build also vendors the `ui/` directory of https://github.com/frappe/whatsapp at
tag v1.9.0 (`6b4ff4975101`, MIT) inside CRM and Helpdesk (modification 26); the WhatsApp
application itself is not installed.

v16-prod-238 (28–31 December 2026) ran Gameplan 0.1.68 (`fe40ff737aa1`), Print Designer
`70e40eae9d4c`, Telephony `99c0c3b2cbd7` and my_branding `0435a29d34ad`, with every other pin as
above. v16-prod-237 (16–28 December 2026) ran Frappe 16.65.0 (`314dec450f57`), ERPNext 16.63.0
(`316a03a7b660`), HRMS 16.60.3 (`5853ecbd9564`), CRM 16.8.0 (`b625726a5a02`), Helpdesk 16.3.0
(`937f42f453c5`), Drive 0.4.5 (`e45c9aae2b48`), Insights 3.52.1 (`bae35a929378`), Gameplan
0.1.56 (`a750d499c266`) and my_branding `6bfe56590d40`, with every other pin as in v238.
v16-prod-236 (9–16 December 2026) ran Frappe 16.63.2 (`691443faab06`), ERPNext 16.62.0
(`76df2a3f0770`), HRMS 16.60.2 (`81ab63c79fcb`), CRM 16.7.0 (`8daa5cab2363`), Insights
3.51.0 (`4684507f5dcb`), Gameplan 0.1.52 (`49bb812a6525`) and my_branding `9790913b0fe8`,
with every other pin as in v237. v16-prod-235 (7–9 December 2026) ran Frappe 16.63.1
(`042b58972f7c`), Gameplan 0.1.41 (`43afa2b058fd`) and my_branding `7e3d7f887100`, with
every other pin as in v236. Each recipe holds its exact pins.

\* `my_branding` files are MIT-licensed, but because the application links to and
modifies AGPLv3 apps at runtime, the deployed combination is governed by AGPLv3
and `my_branding`'s source is offered accordingly.

## Current production release: v16-prod-239

Deployed on 31 December 2026 (Pacific/Port_Moresby, 20:54; the cutover had committed by
10:54:48 UTC); the deployment had finished by 10:57:03 UTC.
The [v239 recipe](build/releases/v16-prod-239/README.md) is a small release on the exact v238
image. Its main change is a repair: PDFs with a letterhead print again (modification 32 below).
Gameplan moves from 0.1.68 to 0.1.69, and Print Designer and Telephony move to newer commits of
their development branches. Frappe 16.68.0, ERPNext 16.64.1, HRMS 16.62.0, CRM 16.10.0, Helpdesk
16.4.0, Drive 0.4.6, Insights 3.52.2 and Payments 16.0.2 keep their v238 pins and are
re-extracted and re-verified unchanged (pinned commits in the table above). As in v231 to v238,
every bundled upstream application is rebuilt from its pinned source; none is retained from the
base image.

No Python dependency changes: the 268 pinned PyPI distributions and their lock are byte-identical
to v238, and the build installs no wheel.

The recipe guards 438 files with upstream and patched SHA-256 (421 changed or added, 17
verify-only guards). Compared with v238, 433 are unchanged byte for byte, one is rewritten and
four are new: the letterhead repair (modification 32) and the upstream licence text beside each
copy of the vendored WhatsApp files (modification 26). None is retired.

Branding is `314d6be42512`: v238's `0435a29d34ad` with two comments reworded, no code change. The
branding runtime package at the top of this mirror is that commit's, byte for byte; v238's
published copy already had the present wording, so no sync commit was needed. Private EAM is
`fcbed190c1a4`, unchanged; it is not part of this offer and cannot be rebuilt from this mirror.
The build context still leaves out `my_branding`'s `docs/` and `ops/` directories, which the
image never reads. The image is a single flat layer, proven identical in filesystem and
configuration to the stacked build it was flattened from.

## Previous release: v16-prod-238

Deployed on 28 December 2026 (Pacific/Port_Moresby, 21:57; 11:57 UTC, when the cutover had
committed); replaced by v16-prod-239 on 31 December 2026.
The [v238 recipe](build/releases/v16-prod-238/README.md) updates eight upstream applications on
the exact v237 image: Frappe 16.68.0, ERPNext 16.64.1, HRMS 16.62.0, CRM 16.10.0, Helpdesk
16.4.0, Drive 0.4.6, Insights 3.52.2 and Gameplan 0.1.68. Payments 16.0.2 and the Print Designer
and Telephony development heads keep their v237 pins and are re-extracted and re-verified
unchanged (pinned commits in the v238 recipe manifest). As in v231 to v237, every bundled upstream
application is rebuilt from its pinned source; none is retained from the base image.

The Python environment keeps 268 pinned PyPI distributions; three move, installed offline from
hash-verified public wheels: frappe-flow 0.1.30 → 0.1.31 (MIT; Frappe 16.68.0 pins it), pypdf
6.21.4 → 7.4.2 (BSD-3-Clause; fixes GHSA-vxwm-8m4v-3m2w) and sqlparse 0.6.0 → 0.6.1 (BSD; fixes
GHSA-xmww-55xg-h3vc). The licences are those stated in each wheel's own metadata. Everything else
in the dependency set is v237's.

The recipe guards 434 files with upstream and patched SHA-256. 362 of them are the user-interface
files of frappe/whatsapp v1.9.0 (MIT), which CRM and Helpdesk now build from: 181 files, vendored
unmodified once for each of the two applications, with the upstream licence text in the recipe
(modification 26 below). Of the other 72 (55 changed, 17 verify-only guards), 41 are unchanged
byte for byte from v237, 19 were rebased onto the new upstream bytes or re-hashed (modifications
14, 17, 18 and 21) and 12 are new (modifications 26, 27, 28 and 31). No row is removed; Drive's
installer row now only checks that upstream still carries the fix (modification 14).

Branding is `0435a29d34ad` (v237's `6bfe56590d40` plus two runtime changes, modifications 29 and
30 below), published in this mirror by sync `6e23907`.
The published copy differs from that commit in two comment lines only
(`my_branding/owner_landing.py` and its test), where a customer's name is replaced by "a tenant".
Private EAM is `fcbed190c1a4` (v237's `e69e037f0b3e` plus one test-only commit); it is not part
of this offer and cannot be rebuilt from this mirror. The build context still leaves out
`my_branding`'s `docs/` and `ops/` directories, which the image never reads. The image is a
single flat layer, proven identical in filesystem and configuration to the stacked build it was
flattened from.

## Previous release: v16-prod-237

Deployed on 16 December 2026 (Pacific/Port_Moresby, 07:06; 15 December 21:06 UTC, when the
cutover committed); replaced by v16-prod-238 on 28 December 2026.
The [v237 recipe](build/releases/v16-prod-237/README.md) updates six upstream applications on
the exact v236 image: Frappe 16.65.0, ERPNext 16.63.0, HRMS 16.60.3, CRM 16.8.0, Insights
3.52.1 and Gameplan 0.1.56. Helpdesk 16.3.0, Drive 0.4.5, Payments 16.0.2 and the Print
Designer and Telephony development heads keep their v236 pins and are re-extracted and
re-verified unchanged (pinned commits in the v237 recipe manifest). As in v231 to v236, every bundled
upstream application is rebuilt from its pinned source; none is retained from the base image.

The Python environment moves from 267 to 268 pinned PyPI distributions, installed offline from
hash-verified public wheels: frappe-flow 0.1.28 → 0.1.30 (MIT; Frappe 16.65.0 pins it); orjson
3.11.9 is removed (OSV lists PYSEC-2026-4403, PYSEC-2026-4405 and PYSEC-2026-4406 against it
and against every release up to 3.13.0, so no fixed orjson exists); and Trail of Bits' drop-in
fork meteorjson 3.13.0 (`MPL-2.0 AND (Apache-2.0 OR MIT)`) is added together with its orjson
compatibility shim meteorjson-orjson 0.1.0 (`MPL-2.0`), so every `import orjson` in the image
loads meteorjson (modification 25 below). The licences are those stated in each wheel's own
metadata. Everything else in the dependency set is byte-identical to v236.

The recipe guards 60 files with upstream and patched SHA-256 (44 changed, 16 verify-only
guards). Compared with v236, 45 are unchanged byte for byte, 9 were rebased onto the new
upstream bytes or re-hashed (modifications 17 and 18 below) and 6 are new: CRM 16.8's MCP
gateway connector stays off unless the server administrator configures a gateway
(modification 21), Gameplan 0.1.56's offline reading is off and its service worker is never
registered (modification 22), and the Insights suite menu moves with Insights 3.52.1's menu
into its new `user_menu.ts` (modification 23). None is retired.

Branding is `6bfe56590d40` (v236's `9790913b0fe8` plus one runtime change: CRM 16.8 never
seeds its demo data by itself, modification 24 below); the branding runtime package at the top
of this mirror is that commit (sync `8e1520c`). Private EAM is `e69e037f0b3e` (v236's
`df2478c88b79` plus two runtime fixes for ERPNext 16.63.0); it is not part of this offer and
cannot be rebuilt from this mirror. The build context still leaves out `my_branding`'s `docs/`
and `ops/` directories, which the image never reads. The image is a single flat layer, proven
identical in filesystem and configuration to the stacked build it was flattened from.

## Previous release: v16-prod-236

Deployed and verified on 9 December 2026 (Pacific/Port_Moresby, 17:38; 07:38 UTC); replaced
by v16-prod-237 on 16 December 2026.
The [v236 recipe](build/releases/v16-prod-236/README.md) updates two upstream applications on
the exact v235 image: Frappe 16.63.2 (only its asset build tooling and version change; its
`pyproject.toml`, hooks and patches are 16.63.1's) and Gameplan 0.1.52. ERPNext 16.62.0, HRMS
16.60.2, CRM 16.7.0, Helpdesk 16.3.0, Drive 0.4.5, Insights 3.51.0, Payments 16.0.2 and the
Print Designer and Telephony development heads keep their v235 pins and are re-extracted and
re-verified unchanged (pinned commits in the table above). As in v231 to v235, every bundled
upstream application is rebuilt from its pinned source; none is retained from the base image.

No Python dependency changes: the 267 pinned PyPI distributions and their lock are
byte-identical to v235 (filelock 4.3.3 included), and the build installs no wheel.

The recipe guards 54 files with upstream and patched SHA-256 (38 changed, 16 verify-only
guards), all 54 unchanged byte for byte from v235: no overlay row is new, rewritten or retired,
so the modifications of bundled applications listed below are v235's. None of the 26 Frappe rows
touches a file Frappe 16.63.2 changed, and Gameplan has no overlay row.

Branding is `9790913b0fe8` (v235's `7e3d7f887100` plus two runtime changes that concern AGPLv3
applications, modifications 19 and 20 below: storage quota counts only Drive's file rows, and
the frontend apps' app-name metadata reads the Nexum Air app name), published in this mirror by
sync `7d6d7fb`. Private EAM is `df2478c88b79`,
unchanged. The build context still leaves out `my_branding`'s `docs/` and `ops/` directories,
which the image never reads. The image is a single flat layer, proven identical in filesystem
and configuration to the stacked build it was flattened from.

## Previous release: v16-prod-235

Deployed and verified on 7 December 2026 (Pacific/Port_Moresby, 20:31; 10:31 UTC); replaced
by v16-prod-236 on 9 December 2026.
The [v235 recipe](build/releases/v16-prod-235/README.md) updates the framework on the exact
v234 image: Frappe 16.63.1, ERPNext 16.62.0, HRMS 16.60.2, CRM 16.7.0, Helpdesk 16.3.0 and
Drive 0.4.5. Insights 3.51.0, Gameplan 0.1.41, Payments 16.0.2 and the Print Designer and
Telephony development heads keep their v234 pins and are re-extracted and re-verified unchanged
(pinned commits in the v235 recipe manifest). As in v231 to v234, every bundled upstream
application is rebuilt from its pinned source; none is retained from the base image.

Exactly one of the 267 pinned PyPI distributions moves: filelock 4.2.4 → 4.3.3. OSV published
30 advisories against filelock 4.2.4 on 4 December 2026 and none against 4.3.3; our Frappe
`pyproject.toml` overlay states `filelock~=4.3.3` over upstream's `~=4.2.4` (modification 17
below), and the wheel is installed offline from a hash-verified public wheel. Nothing is added
or removed; everything else in the dependency set is byte-identical to v234.

The recipe guards 54 files with upstream and patched SHA-256 (38 changed, 16 verify-only
guards). Compared with v234, 42 are unchanged byte for byte, 12 were rebased onto the new
upstream bytes or re-hashed (modifications 17 and 18 below) and 1 is retired: Frappe 16.63.1
carries the Studio `webserver_port` default itself, so modification 13 is no longer applied.
None is new.

Branding is `7e3d7f887100` (v234's `3e2e5fbfb90f` plus: ERPNext 16.62's desk sidebar banners
never become an external frappe.io promotion, CRM's dropdown items are normalised after every
migrate, and Drive files deleted forever stop counting against the storage quota at once);
private EAM is `df2478c88b79` (a test-only change). The build context still leaves out
`my_branding`'s `docs/` and `ops/` directories, which the image never reads. The image is a
single flat layer, proven identical in filesystem and configuration to the stacked build it was
flattened from.

## Previous release: v16-prod-234 (offer published late)

Deployed and verified on 4 December 2026 (Pacific/Port_Moresby, 01:59; 3 December 15:59 UTC);
replaced by v16-prod-235 on 7 December 2026. **Its source offer was published late, on
7 December 2026, after v234 had been replaced:** while v234 ran, this mirror and the offer page
still named v233. The [v234 recipe](build/releases/v16-prod-234/README.md) is the exact recipe
that built it.

v234 updates Frappe from 16.61.0 to 16.62.0 on the exact v233 image; every other upstream pin
is v233's. No Python dependency changes: Frappe 16.62.0 asks for `sqlglot~=30.16.0`, and our
Frappe `pyproject.toml` overlay states `sqlglot~=30.22.0`, the version the lock already holds
and Insights 3.51.0 requires (modification 17 below). The recipe guards 55 files (39 changed,
16 verify-only guards). Compared with v233, 41 are unchanged, 13 were rebased onto Frappe
16.62.0 or re-hashed (modification 18 below) and 1 is new: Flow's `is_enabled()` reads False
unless a site sets `enable_flow` (modification 16 below). Branding is `3e2e5fbfb90f`,
unchanged; private EAM is `001c78817793` (a test-only change on top of v233's `979506ab0494`).

## Previous release: v16-prod-233

Deployed and verified on 2 December 2026 (Pacific/Port_Moresby, 11:00; 01:00 UTC).
The [v233 recipe](build/releases/v16-prod-233/README.md) is a small release on the exact v232
image: CRM moves from 16.5.0 to 16.5.1, and Payments from 16.0.1 to 16.0.2, which carries an
upstream security fix (`bdaeec6`, "secure payment web form submissions": a payment web form's
guest submission now goes through Frappe's own Web Form `accept`, with its request-key, publish
and validation checks, and the payment is validated on the server). Frappe 16.61.0, ERPNext
16.61.0, HRMS 16.60.1, Helpdesk 16.2.2, Insights 3.51.0, Gameplan 0.1.41, Drive 0.4.4 and the
Print Designer and Telephony development heads keep their v232 pins and are re-extracted and
re-verified unchanged (pinned commits in the v233 recipe manifest). As in v231 and v232, every bundled
upstream application is rebuilt from its pinned source; none is retained from the base image.

No Python dependency changes: the 267 pinned PyPI distributions and their lock are
byte-identical to v232, and the build installs no wheel.

The recipe guards 54 files with upstream and patched SHA-256 (38 changed, 16 verify-only
guards). Compared with v232, 53 are unchanged byte for byte (the four CRM files they guard did
not change in 16.5.1) and 1 is new: CRM's `crm/hooks.py` declares the CRM launcher logo as its
`app_logo_url`, so Insights shows the CRM logo instead of a title initial on CRM's dashboards
(modification 15 below). Payments has no overlay.

Branding is `3e2e5fbfb90f` and private EAM is `979506ab0494`, both unchanged from v232. The
build context still leaves out `my_branding`'s `docs/` and `ops/` directories, which the image
never reads. The image is a single flat layer, proven identical in filesystem and configuration
to the stacked build it was flattened from.

## Previous release: v16-prod-232

Deployed and verified on 1 December 2026 (Pacific/Port_Moresby; 06:38 UTC).
The [v232 recipe](build/releases/v16-prod-232/README.md) updates the framework on the exact
v231 image: Frappe 16.61.0, ERPNext 16.61.0, HRMS 16.60.1, CRM 16.5.0, Helpdesk 16.2.2,
Insights 3.51.0 and Gameplan 0.1.41. Payments 16.0.1, the Print Designer and Telephony
development heads and Drive 0.4.4 keep their v231 pins and are re-extracted and re-verified
unchanged (pinned commits in the v232 recipe manifest). As in v231, every bundled upstream application
is rebuilt from its pinned source; none is retained from the base image.

Exactly one of the 267 pinned PyPI distributions moves: plutoprint 0.22.0 → 0.23.0, which
Frappe 16.61.0 requires, installed offline from a hash-verified public wheel. Nothing is added
or removed; everything else in the dependency set is byte-identical to v231. Modification 10
below (no document may render with PlutoPrint) is unchanged.

The recipe guards 53 files with upstream and patched SHA-256 (37 changed, 16 verify-only
guards). Compared with v231, 36 are unchanged, 12 were rebased onto the new upstream bytes or
rewritten, 5 are new and 1 is retired. The new rows keep Frappe 16.61's guest Flow chat API
off unless a site opts in (modification 11 below), keep maintenance mode closed to reads unless
a site allows them (modification 12), fix the Studio portal pages such as Helpdesk's `/help`
on production benches (modification 13), let Drive install on new sites under Frappe 16.61
(modification 14), and carry CRM's single ERP entry to the app menu that CRM 16.5 moved it to.
The retired row is CRM's `UserDropdown.vue`, which CRM 16.5 reduced to a shell over that menu.
Insights' sidebar now shows the branded Insights icon. The build also drops 8 reviewed stale
keys from the asset indexes the base image inherited (bundles removed upstream, and apps never
installed here), and fails if any indexed asset is missing.

Branding is `3e2e5fbfb90f` (v231's `5506837a84f5` plus: CRM 16.5's morning digest e-mail
starts off and a false "sample data" card is healed, the Teams rail menu carries the suite icon
and ERP entry, the apps screen shows one Helpdesk tile, new launcher icons, and number/KPI
cards without an accent stripe); private EAM is `979506ab0494` (v231's `63c51e3bc1cd` with the
EAM Financial Overview removed). The build context still leaves out `my_branding`'s `docs/` and
`ops/` directories, which the image never reads. The image is a single flat layer, proven
identical in filesystem and configuration to the stacked build it was flattened from.

## Previous release: v16-prod-231

Deployed and verified on 29 November 2026 (Pacific/Port_Moresby; 04:07 UTC).
The [v231 recipe](build/releases/v16-prod-231/README.md) updates the framework on the exact
v230 image and replaces every bundled upstream application with its pinned upstream source:
Frappe 16.60.2, ERPNext 16.60.0, HRMS 16.60.0, CRM 16.3.0, Helpdesk 16.2.1, Insights 3.50.3,
Payments 16.0.1, Gameplan 0.1.36 and the Print Designer and Telephony development heads; Drive
stays at 0.4.4, re-extracted and re-verified unchanged (pinned commits in the v231 recipe manifest).
Insights, Gameplan, Payments, Print Designer and Telephony had kept their v225 sources inside
the base image until v230; no application is retained from the base image any more.

The Python environment grows from 243 to 267 pinned PyPI distributions, installed offline from
hash-verified public wheels: 24 added (Frappe 16.60.2's Studio and Flow requirements litellm,
json-repair, frappe-flow, onnxruntime, python-docx, rapidocr and sqlite-vec, plus their
dependency closure) and 3 changed (nh3 0.3.8 for Gameplan, setuptools 84.2.1 for Payments,
which also fixes GHSA-h35f-9h28-mq5c, PYSEC-2026-3447 and GHSA-xmj3-9gf7-h52w, and sqlglot
30.22.0 for Insights). Everything else is byte-identical to v230. The image sets
`ORT_DISABLE_TELEMETRY=1` and `LITELLM_LOCAL_MODEL_COST_MAP=True`, so the new libraries send no
telemetry and fetch no model price list.

The recipe guards 49 files with upstream and patched SHA-256 (33 changed, 16 verify-only
guards on fixes that are now upstream). Compared with v230, 25 are unchanged, 15 were rebased
onto the new upstream bytes, 9 are new and 9 are retired. The new rows keep Frappe 16.60's Flow
and Studio off unless a site opts in (modification 11 below), freeze ERPNext's
`islands/yarn.lock`, and carry the Insights report-card styling to its new chart component.
The retired rows are the Helpdesk and Insights chart colour and size forcing (the suite now
keeps Frappe's and frappe-ui's own chart colours and sizing), Insights' v2 interface files
(removed upstream in 3.50) and Telephony's `pyproject.toml` (upstream now requires the same
bleach version). Gameplan 0.1.36 targets Frappe 16 and needs no patch, so modification 1 below
no longer applies.

Branding is `5506837a84f5` (v230's `9e8925c6a2ba` plus charts that follow Frappe 16.60's own
frappe-ui charts on every site, branded report cards, and an idle screen lock keyed by the
stored session id); private EAM is `63c51e3bc1cd` (report charts keep Frappe's own colours).
The build context still leaves out `my_branding`'s `docs/` and `ops/` directories, which the
image never reads. The image is a single flat layer, proven identical in filesystem and
configuration to the stacked build it was flattened from.

## Previous release: v16-prod-230

Deployed and verified on 22 November 2026 (Pacific/Port_Moresby; 13:30 UTC).
The [v230 recipe](build/releases/v16-prod-230/README.md) is an app-only release on the exact
v229 image: only `my_branding` and private EAM change. Every bundled upstream application, all
49 source overlays, the hashed Python locks and the frontend locks are v229's, unchanged
(pinned commits in the v229 recipe manifest). The build re-ran the v229 recipe on the v229 image,
re-copying the identical upstream trees and rebuilding their frontend assets, and was then
flattened into one layer as v229 was. A file-by-file comparison of the two images finds no
differing source file in any AGPLv3 application, only regenerated build files (listed in the
recipe), so the AGPL-covered sources and every published modification are v229's.

Branding is `9e8925c6a2ba` (v229's `8cf99edd4da1` plus performance fixes: versioned, smaller
brand images and splash mark, Home widgets that reuse the page's boot data, and a fixed SPA
favicon link); private EAM is `339920ce7dd6` (Workbench, work-order and Asset meter
performance fixes on top of v229's `97ebff6032d6`). As in v229, the build context leaves out
`my_branding`'s `docs/` and `ops/` directories, which the image never reads.

## Previous release: v16-prod-229

Deployed and verified on 17 November 2026 (Pacific/Port_Moresby; 16 November 22:28 UTC).
The [v229 recipe](build/releases/v16-prod-229/README.md) updates the framework on the exact
v228 image: Frappe 16.56.0, ERPNext 16.55.0, HRMS 16.53.2 and CRM 16.0.3 (CRM's version-16
line). Helpdesk stays at 16.1.0 and Drive at 0.4.4, both re-extracted and re-verified
unchanged (pinned commits in the v229 recipe manifest). Insights, Telephony, Print Designer, Payments
and Gameplan keep their v225 sources. The release carries nine new upstream migration
patches (Frappe 1, ERPNext 7, CRM 1).

Exactly two of the 243 pinned PyPI distributions move: soupsieve 2.9.2 → 4.1.1 (fixing
GHSA-4j63-6c4x-wfg4, GHSA-6655-6qjp-jx7x, GHSA-7g44-g9rc-x53w and GHSA-mmhr-3c5m-f64f) and
tornado 6.6 → 6.6.1 (fixing GHSA-5cjw-f85j-cv6r), installed offline from hash-verified
public PyPI wheels. The v228 changes (filelock 4.2.4, fonttools 4.68.0, oauthlib 4.0.1,
plutoprint 0.22.0) remain; everything else in the dependency set is byte-identical to v228.

The published image is a single flat layer: the exact stacked build on top of the v228
runtime, flattened into one layer with its configuration restated and proven to hold the
same filesystem, plus one added step that removes three dead build caches (see the recipe).

All 49 source overlays are carried forward: 39 are byte-identical to v228, and 10 were
rebased onto the new upstream bytes (5 Frappe entries three-way merged onto Frappe 16.56.0;
5 ERPNext verify-only guards re-hashed on ERPNext 16.55.0). No overlay was added or
removed. Modifications 9 and 10 below continue unchanged. Branding is `8cf99edd4da1`
(unchanged since v228); private EAM is `97ebff6032d6` (a test-file-only change on top of
v228's `3146e4f524df`). The build context leaves out `my_branding`'s `docs/` and `ops/`
directories, which the image never reads.

## Previous release: v16-prod-228

Deployed and verified on 9 November 2026 (Pacific/Port_Moresby).
The [v228 recipe](build/releases/v16-prod-228/README.md) updates the framework on the exact
v227 image: Frappe 16.55.2, ERPNext 16.54.0, HRMS 16.53.1, CRM 16.0.2 (the version-16
renumbering of the 1.91.x line) and Helpdesk 16.1.0. Drive stays at 0.4.4, re-extracted and
re-verified unchanged (pinned commits in the v228 recipe manifest). Insights, Telephony, Print Designer,
Payments and Gameplan keep their v225 sources.

This is the first release since v225 to change a Python dependency: exactly four of the 242
pinned PyPI distributions move (filelock 3.20.4 → 4.2.4, fixing six filelock advisories;
fonttools 4.63.0 → 4.68.0; oauthlib 4.0.0 → 4.0.1, fixing GHSA-3jp2-3mrg-2vxc; plutoprint
0.22.0, new), installed offline from hash-verified public PyPI wheels. Everything else in the
dependency set is byte-identical to v225/v226/v227.

The v225/v227 modifications are carried forward (rebased onto the new upstream bytes where
needed; see the v228 recipe), and two branding-layer guards are added: the Frappe Pulse
telemetry import-map guard now covers every branded frappe-ui SPA, not just CRM (modification 9
below), and a guard refuses to let the new PlutoPrint dependency actually render a PDF, because
it vendors its own bundled, older libcurl/openssl (modification 10 below). Branding is
`8cf99edd4da1`; private EAM is `3146e4f524df`.

## Previous release: v16-prod-227

Deployed and verified on 7 November 2026 (Pacific/Port_Moresby).
The [v227 recipe](build/releases/v16-prod-227/README.md) updates the framework on the exact
v226 image: Frappe 16.54.0, ERPNext 16.53.0, HRMS 16.53.0, CRM 1.91.1, Helpdesk 1.31.1 and
Drive 0.4.4. Insights, Telephony, Print Designer, Payments
and Gameplan keep their v225 sources, and the hashed Python dependency locks are unchanged.
The v225 modifications are carried forward, and CRM's remote Frappe Pulse telemetry client is
replaced by a local no-op module (modification 8 below). Branding is `66897f3a946e`; private
EAM is `c65980f7fbd9`.

## Previous release: v16-prod-226

Deployed and verified on 3 November 2026 (Pacific/Port_Moresby).
The [v226 recipe](build/releases/v16-prod-226/README.md) builds on the exact v225 image; every
bundled upstream application, dependency lock and retained patch of the v225 recipe is inherited
unchanged. Branding is `d45d82c0cc30` (host-operations reliability and Settings workspace
fixes); private EAM is `da5720a43ef8` (migration isolation, lifecycle, stock and report fixes).

## Previous release: v16-prod-225

Deployed and verified on 28 October 2026 (Pacific/Port_Moresby).
The [v225 recipe](build/releases/v16-prod-225/README.md) pins the exact upstream
sources, dependencies and reviewed modifications. Branding is `127f4934b1f4`;
EAM remains `9de5ada9a7e5`. MCP remains opt-in for both migrations and new sites.

## Previous release: v16-prod-224

The [v224 recipe and immutable manifest](build/releases/v16-prod-224/README.md)
inherit v223. Branding is pinned to `206eb4b4835d`; private EAM remains
`9de5ada9a7e5`. Migration branding changes only Workspace content that still
matches an installed public standard definition, preserving tenant edits, and
updates shortcut references atomically. Host operations hold every tenant deletion
and verify deletion backups by encrypted offsite read-back. No schema, provider,
framework or EAM change; all 415,538 paths outside the custom apps remain unchanged.

## Previous release: v16-prod-223

The [v223 recipe and immutable manifest](build/releases/v16-prod-223/README.md)
inherit v222. Branding is pinned to `e734e49d054b`; private EAM remains
`9de5ada9a7e5`. Tenant identity fences delayed payments and detached plan jobs;
checkout activation/deletion retain durable cleanup, and financial alerts and
welcome/CRM handover recover independently. New billing schema and site identity
configuration are covered by database, configuration and file recovery. All
415,538 paths outside the custom apps remain unchanged. Bank feeds and provider
activation are separate work.

## Previous release: v16-prod-222

The [v222 recipe and immutable manifest](build/releases/v16-prod-222/README.md)
inherit v221 and replace only the custom application source trees. Branding is
pinned to `1f76ae4154eb`; private EAM is pinned to `9de5ada9a7e5`.
This release strengthens billing retry scheduling, payment entitlement protection,
webhook validation, welcome-message recovery, SPA branding and EAM calendar history.
It adds a nullable billing attempt timestamp and an index; upstream dependencies
and all 415,538 other bench paths remain unchanged.

## Previous release: v16-prod-221

The [v221 recipe and immutable manifest](build/releases/v16-prod-221/README.md)
inherit v220 and replace only the `my_branding` and private `eam` source trees.
`my_branding` is pinned to `d3aab28c735a`; EAM is pinned to `50725b23392f`.
Plan policy, transaction-scoped upload quota checks and browser compatibility now
have dedicated modules. Financial views share their query helpers without changing
the calculations. All 415,538 other bench paths remain identical to v220; upstream
versions, dependencies and the published third-party modifications are unchanged.

The runtime branding application and package metadata in this mirror match the
committed image source. EAM remains private and is not included in this mirror;
see the recipe for the exact commits and that reproduction limit.

## Previous release: v16-prod-220

The [v220 recipe and immutable manifest](build/releases/v16-prod-220/README.md)
inherit the exact v219 runtime and replace only the private MIT-licensed `eam`
source tree, from `05c867e650ea` to `f806e3d7ccae`. Start Work now requires recorded
isolation (lockout/tagout) when a job needs it. Schedule Conformance measures
whether work finishes by the end of the planned day, and next week's plan is
frozen automatically every Friday at 17:00 site time. Moving a job's Scheduled
Date preserves its original date, requires a reason and records the change.
Maintenance permissions are set up as soon as the app is installed.

`my_branding` stays at `16fae11ed4ba`; the AGPL-covered sources and every published
modification are unchanged from v219. EAM is not part of the AGPL Corresponding
Source offer, and a public reader cannot rebuild its private layer from this
mirror. Everything outside `apps/eam` is byte-identical to v219 (416,034 entries
verified). The framework release remains v16-prod-216 (Frappe 16.52.0, ERPNext
16.51.1, HRMS 16.51.0); upstream dependencies and pins remained at the historical v216 manifest.

## Previous release: v16-prod-219

The [v219 recipe and immutable manifest](build/releases/v16-prod-219/README.md)
inherit the exact v218 runtime and replace only the `my_branding` source tree.
Chart bars are sized by frappe-charts itself at most 56 px wide from the first
frame, so few-column charts no longer snap narrower after the entry animation.
Upstream versions, dependencies, EAM and the compiled standalone apps are v216's;
the historical v216 manifest supplies its pins.

## Previous release: v16-prod-218

The [v218 recipe and immutable manifest](build/releases/v16-prod-218/README.md)
inherit the exact v217 runtime and replace only the `my_branding` source tree.
A `/<doctype>/<name>` path whose doctype matches only without regard to letter
case now receives the 404 page instead of the print view's server error.
Upstream versions, dependencies, EAM and the compiled standalone apps are v216's;
the historical v216 manifest supplies its pins.

## Previous release: v16-prod-217

The [v217 recipe and immutable manifest](build/releases/v16-prod-217/README.md)
inherit the exact v216 runtime and replace only the `my_branding` source tree.
The demo site's after-migrate check follows the Frappe 16.50+ navigation model
instead of rewriting archived sidebar rows. Upstream versions, dependencies, EAM
and the compiled standalone apps are v216's; the historical v216 manifest supplies its pins.

## Previous release: v16-prod-216

The [v216 recipe and immutable manifest](build/releases/v16-prod-216/README.md)
upgrade Frappe to 16.52.0, ERPNext to 16.51.1, HRMS to 16.51.0, CRM to 1.88.0,
Helpdesk to 1.31.0 and Insights to 3.15.0 (the historical v216 pins). The other
application runtimes and the v215 Nexum branding are retained.

## Previous release: v16-prod-215

The [v215 recipe and immutable manifest](build/releases/v16-prod-215/README.md)
inherit the exact v214 runtime and replace the complete custom-app source trees.
This release makes the login animation smaller and fixes maintenance provenance,
report permissions, invoice presentation, setup completion and theme persistence.
It preserves upstream versions, dependencies and the compiled standalone apps.

The [v214 recipe](build/releases/v16-prod-214/README.md) records native page styling,
the ERP app identity, and the exact rebuilt standalone frontend sources. The
[v213 manifest](build/releases/v16-prod-213/manifest.json) records the preceding
Maintenance navigation and native-layout changes. Follow the manifest chain for
all retained modifications and immutable base digests.

## Previous release: v16-prod-212

The [v212 recipe and immutable manifest](build/releases/v16-prod-212/README.txt)
extend chart cleanup to empty-state placeholders. The widget releases a previous
placeholder on redraw, data arrival, refresh and removal. Native chart component
defaults no longer retain an instance's callback after destruction. The exact
Framework/dependency patch and unit/browser checks are included. All v211 fixes remain.

## Previous release: v16-prod-211

The [v211 recipe and immutable manifest](build/releases/v16-prod-211/README.txt)
release Teams resources when their owning components leave, avoid a duplicate
initial discussion request while preserving tab freshness, and destroy replaced
dashboard charts and their label observers. Hash-guarded upstream patches and
lifecycle/browser regression checks are included. Upstream versions, schemas,
accounting calculations and the v210 navigation remain unchanged.

## Previous release: v16-prod-210

The [v210 recipe and immutable manifest](build/releases/v16-prod-210/README.txt)
remove Drive's duplicate Desk entry before rendering and add Teams' accessible
Apps menu to its top-left header. The release also removes Financial Overview
links from Maintenance and keeps every financial view under Accounts. The full
Teams component and pinned source adapter are included in the release directory.
All shared theme and chart changes from v209 remain in place.

## Previous release: v16-prod-209

The [v209 recipe and immutable manifest](build/releases/v16-prod-209/README.txt)
unify report cards and chart presentation, share the user's Nexum Air theme
across the suite, remove duplicate Desk entries from CRM and Helpdesk, and add
Insights' native top-left Apps menu. Financial Overview belongs to Accounts;
Maintenance retains a dedicated Maintenance Costs entry. Chart types, report
data and accounting calculations are preserved. Upstream versions are unchanged.

## Previous release: v16-prod-208

The [v208 recipe and immutable manifest](build/releases/v16-prod-208/README.txt)
place Maintenance beside Asset Reports and Setup and keep the Nexum Air module
rail visible throughout Maintenance. It uses Framework's native companion-app
mount and preserves the card row when Framework adds its custom-card placeholders.
Upstream versions are unchanged. The [v207 release](build/releases/v16-prod-207/README.txt)
provides the retained Mac icon, app branding and Helpdesk launcher corrections.

## Base release: v16-prod-206

The exact incremental build recipe and immutable source manifest are in
[`build/releases/v16-prod-206`](build/releases/v16-prod-206/README.txt) in the public
source mirror. It updates Framework to 16.51.1, ERPNext and HRMS to 16.50.0, CRM to 1.87.0,
Helpdesk to 1.30.2, Insights to 3.14.2, and Print Designer to the pinned v16-compatible
main commit. Insights preserves its v2 interface and existing queries alongside v3.

That recipe retains Payments, Telephony, Drive and Gameplan from the immutable205
base image. Drive-to-Suite is a separate product/data migration and is not included.
The release compatibility scripts cover the new Sidebar model, archived sidebars
for absent apps, authorized Web Form attachments, Gameplan's structured SQL aggregates,
and concurrent service startup. The Framework standard-field and domain-cache
protections remain; the old Workspace Sidebar return patch and Insights SSL patch
are superseded by the new upstream implementations. HRMS's security fix is native.

EAM is a separately maintained custom application, pinned in the release manifest.
Its private repository is not copied into this public mirror.

## Modifications we make to bundled apps

Items 1–8 describe modifications already present as of v227; each release recipe above
identifies the retained and superseded patches. The current v239 recipe lists all 438 guarded
files with upstream and patched SHA-256 in
`build/releases/v16-prod-239/context/v239-tools/source-overlays.json`, and its README describes
them (433 unchanged from v238, 1 rewritten, 4 new, none retired). The v238 recipe
(`build/releases/v16-prod-238/context/v238-tools/source-overlays.json`) holds the 434 files that
v238 applied (41 unchanged from v237, 19 rebased or re-hashed, 374 new, of which 362 are the
vendored WhatsApp files of modification 26). The v237 recipe
(`build/releases/v16-prod-237/context/v237-tools/source-overlays.json`) holds the 60 files that
v237 applied (45 unchanged from v236, 9 rebased or re-hashed, 6 new). The v236 recipe
(`build/releases/v16-prod-236/context/v236-tools/source-overlays.json`) holds the 54 files that
v236 applied, all unchanged from v235. The v235 recipe
(`build/releases/v16-prod-235/context/v235-tools/source-overlays.json`) holds the same 54 files
(42 unchanged from v234, 12 rebased or rewritten, 1 retired). The v234 recipe
(`build/releases/v16-prod-234/context/v234-tools/source-overlays.json`) holds the 55 files that
v234 applied (41 unchanged from v233, 13 rebased or rewritten, 1 new). The v233 recipe
(`build/releases/v16-prod-233/context/v233-tools/source-overlays.json`) holds the 54 files that
v233 applied (53 unchanged from v232, 1 new). The v232 recipe
(`build/releases/v16-prod-232/context/v232-tools/source-overlays.json`) holds the 53 files that
v232 applied (36 unchanged from v231, 12 rebased or rewritten, 5 new, 1 retired). The v231 recipe
(`build/releases/v16-prod-231/context/v231-tools/source-overlays.json`) holds the 49 files that
v231 applied (25 unchanged from v230, 15 rebased, 9 new, 9 retired). The v229 recipe (`build/releases/v16-prod-229/context/v229-tools/source-overlays.json`) holds
the 49 files that v229 and v230 applied.

1. **gameplan** (AGPLv3) — `gameplan/api.py`: guard a `from frappe.config import
   get_modules_from_all_apps_for_user` import that was removed in Frappe v16, so
   the uncaught `ImportError` no longer 500s the desk launcher. Falls through to
   the existing role check. *Retired in v16-prod-231:* Gameplan 0.1.36 is the
   Frappe 16 line and runs unmodified.
2. **Branding / runtime relabeling** — the `my_branding` application relabels app titles,
   workspace labels, icons, and post-processes the served HTML of the standalone
   frappe-ui SPAs (CRM, Helpdesk, Insights, Drive, Gameplan) to apply Nexum Air
   branding. No business logic of the AGPL apps is changed.
3. **Static asset override** — a Nexum Air image replaces Frappe's `framework.png` (MIT).
4. **Service-worker neutralizer** — `my_branding` unregisters any root-scope service
   worker left in a browser (Slides, bundled until August 2026, registered one) on the
   desk/SPAs; a stale-asset fix.
5. **insights** (AGPLv3) — `insights/.../sources/frappe_db.py`: drop the
   hardcoded `ssl_verify_cert=True` (SiteDB) / make it follow `use_ssl` (external
   FrappeDB), so connecting to the trusted local MariaDB over the private Docker
   network no longer fails cert verification against our self-signed cert.
   See `patches/insights_ssl_patch.py`.
6. **frappe** (MIT) — `frappe/cache_manager.py` and
   `frappe/desk/doctype/workspace_sidebar/workspace_sidebar.py`: two upstream bugs hid
   every DocType/Page link in the workspace sidebars from non-Administrator users
   (untagged doctypes missing from the domain cache; a missing `return`). See
   `patches/frappe_sidebar_visibility.py`.
7. **Security backports** — upstream security fixes applied to the pinned versions
   before a release that includes them:
   - **frappe** (MIT) `frappe/client.py`: the `set_value` standard-field guard
     (GHSA-2c6h-wv85-fxvj).
   - **hrms** (GPLv3) `hrms/payroll/doctype/salary_structure/salary_structure.py`: the
     sanitised salary-component search (GHSA-jfmr-9jv9-mrw4).

   Each patched file is the pinned upstream file plus exactly the upstream security
   hunks. See `patches/security-2026-08-22.md` and `patches/security-2026-08-22/`.

8. **crm** (AGPLv3) — `frontend/index.html`: an import map resolves CRM's remote Frappe
   Pulse analytics client (`https://pulse.m.frappe.cloud/assets/pulse/js/pulse_client.js`)
   to `frontend/public/nexum-pulse-client-noop.js`, a local module whose methods do
   nothing, so the browser makes no telemetry request. Added in v16-prod-227; see
   `build/releases/v16-prod-227/context/v227-tools/patchers/crm-pulse/verify.py`.

9. **Branding / telemetry import-map guard, all SPAs** — `my_branding`'s existing SPA
   response hook (`spa_brand.inject_brand_assets`) now injects or merges an import map
   resolving the same remote Frappe Pulse client URL to a local no-op module
   (`my_branding/public/js/nexum-pulse-noop.js`) on every branded frappe-ui SPA route
   (Helpdesk, Insights, CRM, Drive, Gameplan, and any other app in
   `brand_config.spa_brand()`), not only CRM. CRM's own modification 8 import map is
   recognized as equivalent and left untouched. Added in v16-prod-228.
10. **Branding / PlutoPrint PDF guard** — v228 adds the `plutoprint` Python dependency
    (see *Reproducing the build* below), but PlutoPrint vendors its own bundled, older
    libcurl/openssl. `my_branding` validates Print Settings/Print Format so no document
    may select PlutoPrint, refuses any render request (including the Print Designer
    overlay's own resolution path) that would resolve to PlutoPrint, and heals stored
    PlutoPrint values back to the default on migrate. wkhtmltopdf, Chrome and Typst are
    unaffected. Added in v16-prod-228.
11. **frappe** (MIT) — **Flow and Studio opt-in**: Frappe 16.60 adds Flow (an AI agent
    service with its own server and knowledge store) and the Studio app editor. Seven
    overlays (`frappe/flow/daemon/lifecycle.py`, `frappe/flow/knowledge/ingest.py`,
    `frappe/flow/launcher.py`, `frappe/utils/modules.py`, `frappe/utils/user.py`,
    `frappe/www/flow/index.py`, `frappe/www/studio.py`) keep both off unless a site sets
    `enable_flow`: no Flow server, secret, vector store, launcher or navigation entry is
    created, and `/flow` and `/studio` are not found. Studio apps such as Helpdesk's `/help`
    portal still render. Added in v16-prod-231. v16-prod-232 adds an eighth overlay,
    `frappe/flow/api/guest.py`: Frappe 16.61's guest Flow chat API (`start`, `send`,
    `entries`, `can_stream`) refuses every call unless the site sets `enable_flow`.
    v16-prod-234 adds a ninth, `frappe/flow/lib/model.py` (modification 16).
12. **frappe** (MIT) — `frappe/app.py`: a site in maintenance mode answers every request with
    "Session Stopped" (HTTP 503) unless it explicitly sets `allow_reads_during_maintenance`.
    Frappe 16.61 changed that default to allow reads; we keep the earlier behaviour, which
    suspended sites rely on. Added in v16-prod-232.
13. **frappe** (MIT) — `frappe/studio/doctype/studio_app/studio_app.py`:
    `get_vite_dev_server_port` treats a missing `webserver_port` as bench's default 8000 (the
    same line as upstream develop commit `a123a441`, not yet released on version-16).
    Production benches set no `webserver_port`, so Studio app pages such as Helpdesk's `/help`
    portal failed with a server error. Added in v16-prod-232. *Retired in v16-prod-235:*
    Frappe 16.63.1 contains the same line, so the file runs unmodified.
14. **drive** (AGPLv3) — `drive/install.py`: `after_install` creates Drive's full-text title
    index through `frappe.db.sql_ddl` (which commits first) instead of a bare `ALTER TABLE`.
    Frappe 16.61 runs `after_install` before its install commit, so the bare DDL raised
    `ImplicitCommitError` and Drive could not be installed on a new site. Added in
    v16-prod-232. *Retired in v16-prod-238:* Drive 0.4.6 creates the index through
    `frappe.db.sql_ddl` itself, so the file runs unmodified; the recipe keeps a check that the fix
    is still there.
15. **crm** (AGPLv3) — `crm/hooks.py`: CRM declares `app_logo_url =
    "/assets/crm/images/logo.svg"`, the launcher logo it already names in
    `add_to_apps_screen` and `app_icon_url`. Insights uses this hook as the avatar of an app's
    standard dashboards and workbooks, so CRM's dashboard showed the initial "F" (from "Frappe
    CRM") instead of the CRM logo. Three lines are added (a comment and the assignment); the
    apps screen and Frappe's app listings read `add_to_apps_screen`'s logo first and are
    unaffected. Added in v16-prod-233; rebased onto CRM 16.7.0 in v16-prod-235 (upstream's new
    `setup_wizard_auto_complete` is kept; our three lines are unchanged) and onto CRM 16.8.0 in
    v16-prod-237 (upstream's new MCP gateway and trial-feedback hooks are kept; our three lines
    are unchanged), and onto CRM 16.10.0 in v16-prod-238 (our three lines are unchanged).
16. **frappe** (MIT) — `frappe/flow/lib/model.py`: Flow's `is_enabled()` returns False unless the
    site sets `enable_flow`. Without it, the desk boot's `flow_enabled`, the
    `frappe.flow.api.is_enabled` API and CRM 16.5's "Ask Flow" (which calls
    `frappe.flow.is_enabled`) could treat Flow as available on sites that never opted in. Part
    of the Flow opt-in (modification 11, now nine overlays). Added in v16-prod-234.
17. **frappe** (MIT) — `pyproject.toml` dependency pins. Our version keeps upstream's file and
    changes only these requirement lines: the exact pins `GitPython==3.2.1` and
    `Pillow==13.0.0` (upstream: `~=`); in v16-prod-234, `sqlglot~=30.22.0` instead of upstream's
    `~=30.16.0` (the version the lock holds and Insights 3.51.0 requires; Frappe 16.63.1 states
    `~=30.22.0` itself, so v16-prod-235 no longer changes that line); and from v16-prod-235,
    `filelock~=4.3.3` instead of upstream's `~=4.2.4` (OSV lists 30 advisories against filelock
    4.2.4 and none against 4.3.3). Frappe 16.65.0 states `filelock~=4.3.3` itself, so from
    v16-prod-237 our version no longer changes that line. From v16-prod-237,
    `meteorjson[orjson]~=3.13.0` instead of upstream's `orjson~=3.11.5` (modification 25), so
    Frappe's own metadata names what is installed. From v16-prod-238, `pypdf==7.4.2` instead of
    upstream's `==6.21.4` (GHSA-vxwm-8m4v-3m2w). Changed in v16-prod-234, v16-prod-235,
    v16-prod-237 and v16-prod-238.
18. **Rebased overlays, behaviour unchanged** (v16-prod-234, 235, 237 and 238) — when upstream
    changes a file we modify, our version is rebased onto the new upstream bytes (a clean
    three-way merge unless noted) and the recipe records both SHA-256 values; verify-only
    guards are re-reviewed and re-hashed. Since v233:
    - **v16-prod-234, Frappe 16.62.0:** `frappe/app.py` (12), `frappe/cache_manager.py` (6),
      `frappe/client.py` (7; GHSA-2c6h-wv85-fxvj is still not fixed upstream),
      `frappe/core/doctype/system_settings/system_settings.json` and `frappe/patches.txt` (MCP
      stays off by default and after migration), `frappe/flow/knowledge/ingest.py` and
      `frappe/www/studio.py` (11), and, rebased by hand, `frappe/flow/launcher.py` (11: our
      `enable_flow` guard stays first, before upstream's new `is_enabled()`/`can_connect()`
      check), `frappe/desk/doctype/sidebar/sidebar.py` (rebased by hand: upstream's new
      case-insensitive Module Def check kept, our code-only-module clause re-applied as its own
      early return), `frappe/utils/print_format.py` (bulk-PDF option checks),
      `frappe/website/doctype/web_form/web_form.py` (authorized Web Form attachments) and
      `pyproject.toml` (17); the verify-only guard `frappe/integrations/oauth2.py` re-hashed
      (upstream changed it only for MCP; the security markers hold).
    - **v16-prod-235, Frappe 16.63.1:** `frappe/client.py` (7; still not fixed upstream),
      `frappe/desk/doctype/sidebar/sidebar.py`, `frappe/patches.txt`,
      `frappe/public/js/frappe/widgets/chart_widget.js` (a replaced or empty-state chart is
      released), `frappe/utils/print_format.py`, `frappe/utils/user.py` (11),
      `frappe/website/doctype/web_form/web_form.py` and `pyproject.toml` (17).
    - **v16-prod-235, CRM 16.7.0:** `crm/hooks.py` (15).
    - **v16-prod-235, ERPNext 16.62.0:** the verify-only security guards
      `assets/doctype/asset_capitalization/asset_capitalization.py`,
      `buying/doctype/request_for_quotation/request_for_quotation.py` and
      `stock/get_item_details.py` re-hashed after review (upstream's changes skip no check and
      read no new document; two of them add a company or portal-user check).

    v16-prod-236 rebases nothing: Frappe 16.63.2 changes no file we modify, and every overlay
    row is v235's byte for byte. Rebased or re-hashed in v16-prod-237:
    - **v16-prod-237, Frappe 16.65.0:** `frappe/client.py` (7; still not fixed upstream),
      `frappe/flow/daemon/lifecycle.py` (11) and `pyproject.toml` (17), each a clean three-way
      merge; the verify-only guard `frappe/integrations/oauth2.py` re-hashed (upstream now serves
      a file an installed app ships under `<app>/www/.well-known/`, and none of our apps ships
      one; the security markers hold).
    - **v16-prod-237, CRM 16.8.0:** `crm/hooks.py` (15).
    - **v16-prod-237, Insights 3.52.1:** `frontend/src2/components/UserDropdown.vue`, rebased by
      hand: Insights moved the menu script into `user_menu.ts` (modification 23), and the branded
      Insights icon stays here.
    - **v16-prod-237, ERPNext 16.63.0 and HRMS 16.60.3:** the verify-only security guards
      `buying/doctype/request_for_quotation/request_for_quotation.py`,
      `stock/get_item_details.py` and `hrms/payroll/doctype/salary_structure/salary_structure.py`
      (7) re-hashed after review (upstream's changes skip no check; one narrows a read).
    - **v16-prod-238, Frappe 16.68.0:** `frappe/cache_manager.py` (6), `system_settings.json` and
      `frappe/patches.txt` (MCP stays off), `frappe/flow/lib/model.py` (16), `frappe/utils/user.py`
      (11), `frappe/utils/print_format.py` (bulk-PDF option checks) and `pyproject.toml` (17), each
      a clean three-way merge, and `frappe/flow/knowledge/ingest.py` (11), rebased by hand.
      `frappe/client.py` (7) applies unchanged and is still not fixed upstream.
    - **v16-prod-238, CRM 16.10.0 and Gameplan 0.1.68:** `crm/hooks.py` (15), `crm/api/connector.py`
      (21, extended) and `frontend/src/data/changelog.ts` (22, extended by 27).
    - **v16-prod-238, ERPNext 16.64.1 and HRMS 16.62.0:** the verify-only security guards
      `asset_capitalization.py`, `request_for_quotation.py`, `stock/get_item_details.py` and
      `salary_structure.py` (7) re-hashed after review; every guarded check is still there.
19. **Branding / Drive storage quota counts file rows only** — `my_branding`'s storage quota
    (`my_branding/storage_quota.py`, used by the upload check and by the displayed usage in
    `my_branding/storage.py`) reads Drive's (AGPLv3) `Drive File` table. Drive 0.4.5 also keeps
    a running total of everything under a folder in the folder row's own `file_size`, so summing
    every row counted a file once more for each folder above it (a 1 MiB file in Home counted
    2 MiB). The query now counts file rows only (`is_group = 0`); trashed files still count and
    files deleted forever still do not. Drive itself is not modified. Added in v16-prod-236.
20. **Branding / SPA app-name metadata** — `my_branding`'s SPA response hook
    (`spa_brand.inject_brand_assets`, modification 2), which rewrote only the served HTML's
    `<title>`, now also rewrites the app-name `<meta>` tags in its `<head>` on every branded
    frappe-ui SPA (the apps in `brand_config.spa_brand()`, as in modification 9):
    `apple-mobile-web-app-title`, `application-name` and `og:site_name` are set to the app's
    Nexum Air name (the same as the tab title), only the native "Frappe X" in `og:title` and
    `twitter:title` is replaced (a shared Drive file keeps its own title), and an
    `apple-mobile-web-app-title` is added where the app ships none. So an iOS home-screen icon or
    a link preview no longer reads "Frappe CRM" or "Frappe Drive". No business logic of the AGPL
    apps is changed. Added in v16-prod-236.
21. **crm** (AGPLv3) — `crm/api/connector.py`: CRM 16.8 adds an MCP gateway connector for
    ChatGPT and Claude. On every install and every migrate, upstream registers Frappe's hosted
    gateway (`https://mcp.bom.frappe.cloud`) as a public OAuth client with the `all` scope for
    every System User, so any desk user could authorise that third party to hold full-access
    tokens. Our version has no default gateway: unless the server administrator sets
    `mcp_gateway_url` in site config (the key upstream uses to point a test site elsewhere), no
    OAuth client is created and `return_to_connector` refuses every address; with the key,
    upstream's behaviour is unchanged. Added in v16-prod-237. CRM 16.10 makes that client skip the
    site's own consent screen; from v16-prod-238 our version keeps the consent screen even where a
    gateway is configured, and a migrate resets only the client's sign-in fields, so the name,
    scopes and consent setting an administrator chose are kept.
22. **gameplan** (AGPLv3) — offline reading is off. Gameplan 0.1.56 adds a service worker
    (`/gameplan-sw.js`, scope `/g`) that serves the app from its own caches and keeps the past
    month's discussions in the browser. Four files change: `frontend/src/offline.ts` registers no
    service worker (the built file still ships but is never registered) and, in a browser where
    an earlier build registered it, unregisters it and deletes its caches and offline downloads;
    `frontend/src/data/offlineDownloads.ts` never downloads discussions;
    `frontend/src/components/Settings/OfflineSettingsPanel.vue` shows the "Save for offline
    reading" switch disabled ("Turned off for this site"); and `frontend/src/data/changelog.ts`
    does not announce the feature. Added in v16-prod-237 (Gameplan's first modification since
    modification 1 was retired).
23. **insights** (AGPLv3) — the suite user menu. `frontend/src2/components/user_menu.ts`: the
    Insights user menu offers the suite Apps menu (ERP and the other installed apps) instead of
    "Switch to Desk" and, where the suite theme is loaded, the suite Appearance choice (light,
    dark, automatic) instead of the local light/dark toggle; `UserDropdown.vue` shows the branded
    Insights icon. Earlier releases made these changes in `UserDropdown.vue` (see the v231 and
    v232 recipes) without a numbered item here. Insights 3.52.1 moved the menu into the new
    `user_menu.ts`, shared with its new phone "You" sheet, so from v16-prod-237 that file carries
    them, and the Apps and Appearance entries also act when tapped in the phone sheet.
24. **Branding / CRM never seeds demo data by itself** — CRM 16.8 (AGPLv3) queues demo data
    (`@example.com` users, leads and deals) the first time a System Manager opens `/crm` while
    CRM setup is unfinished, unless the site default `crm_demo_data_created` or
    `crm_demo_data_discarded` is set. `my_branding` (`my_branding/crm_defaults.py`, registered in
    `my_branding/hooks.py`) stores the "no demo data" value on every site with CRM where neither
    is set: when CRM is installed after `my_branding`, when `my_branding` is installed, and on
    every migrate. A value that is already set is never changed. CRM itself is not modified.
    Added in v16-prod-237.
25. **Python runtime: orjson replaced by meteorjson** — the image no longer installs orjson
    3.11.9 (OSV lists PYSEC-2026-4403, PYSEC-2026-4405 and PYSEC-2026-4406 against it and every
    release up to 3.13.0). It installs Trail of Bits' drop-in fork meteorjson 3.13.0 and its shim
    meteorjson-orjson 0.1.0, whose startup `.pth` file adds an import hook so that every
    `import orjson` (Frappe, and optional importers such as clickhouse-connect, fastapi and
    litellm) loads meteorjson. No application source file is edited for the swap apart from
    Frappe's `pyproject.toml` requirement line (modification 17). Added in v16-prod-237.

26. **crm, helpdesk** (AGPLv3) — vendored WhatsApp components. CRM 16.10 and Helpdesk 16.4 build
    their WhatsApp screens from `@whatsapp/ui`, the `ui/` directory of
    https://github.com/frappe/whatsapp, and clone that repository during the build. Our build never
    does: `frontend/whatsapp-ui.js` (CRM) and `desk/whatsapp-ui.js` (Helpdesk) use a copy of that
    directory carried in the recipe and stop the build if it is missing. The copy is upstream's tag
    v1.9.0 (`6b4ff4975101`), unmodified, 181 files for each application. It is MIT-licensed (Frappe
    Technologies Pvt. Ltd.); the upstream licence text is in
    `build/releases/v16-prod-238/licenses/frappe-whatsapp-v1.9.0-license.txt`. The WhatsApp
    application is not installed, and both apps show these screens only where it is, so they stay
    hidden. Added in v16-prod-238; from v16-prod-239 the licence text (`license.txt`) also stands
    beside each copy, in the recipe and in the image.
27. **gameplan** (AGPLv3) — public access stays out of sight while it is off. Gameplan 0.1.68 can
    make a space readable without signing in, once the server administrator sets
    `gameplan_public_access_enabled`; it is off on Nexum Air sites. While it is off,
    `frontend/src/utils/visibility.ts` does not offer the Public choice,
    `frontend/src/components/Settings/GeneralSettings.vue` hides the "Public reading" row,
    `gameplan/www/robots.py` serves the site's `/robots.txt` exactly as configured, without
    Gameplan's own rules, and `frontend/src/data/changelog.ts` does not announce the feature. With
    the switch on, the first three behave as upstream. Added in v16-prod-238.
28. **frappe** (MIT) — new print formats start on Chrome.
    `frappe/printing/doctype/print_format/print_format.py` and `print_format.js`: Frappe 16.68
    gives a new print format made with the print format builder the PlutoPrint renderer, which
    modification 10 refuses to save or print, so nobody could have created one. Ours starts on
    Chrome, as before Frappe 16.68. Added in v16-prod-238.
29. **Branding / a new owner lands on Home** — when a user becomes a System Manager and has no
    default workspace, `my_branding` (`my_branding/owner_landing.py`, a `User` hook in
    `my_branding/hooks.py`) sets Home in the same save; before, this happened only at the next
    migrate. A workspace that is already set is never changed. Added in v16-prod-238.
30. **Branding / AI-connection help hidden while MCP is off** — Frappe 16.67 adds a "Connect AI"
    tab to My Settings and an AI Agents help section to System Settings. MCP is off on Nexum Air
    sites, so `my_branding` (`my_branding/boot.py`, `public/js/compatibility.js`,
    `public/js/system_settings.js`) hides both while it is off. The MCP switch itself stays visible,
    and turning it on brings both back. Added in v16-prod-238.
31. **Frontend locks** (frappe, erpnext, hrms, helpdesk, insights) — Frappe's shared
    `@framework/ui` package now needs `jsbarcode`, which most of the applications that link it do
    not list in their own `yarn.lock`, so a build would take whatever version is newest that day.
    Eight lock files pin 3.11.6, the version in Frappe's own lock: `frappe/ui`, ERPNext `islands/`
    and Helpdesk `desk/` (frozen locks we already carried), and, new in v16-prod-238, Frappe
    `flow/`, `island-toolchain/` and `studio/frontend/`, HRMS `islands/` and Insights `frontend/`.
    No application source changes.
32. **frappe** (MIT) — PDFs with a letterhead print again. v16-prod-238 moved pypdf to 7.4.2, which
    changes a page only when the page belongs to the document being written. Frappe 16.68.0 still
    edited pages of the document it had just read, so a PDF made by the Chrome renderer with a
    letterhead header or footer failed in v16-prod-238. `frappe/utils/pdf_generator/pdf_merge.py`
    now merges copies of the header, body and footer, and `frappe/utils/print_format.py` creates
    the bookmarks of a bulk PDF with named arguments, as pypdf 7 requires;
    `frappe/tests/test_pdf.py` follows the new pypdf interface. This is a port of Frappe's own fix
    on its development branch (`cfbf70dc5`). Print Designer has its own copy of the merge code,
    and its new pin carries the same fix. Added in v16-prod-239.

No modification is retired in v16-prod-239; modification 14 was retired in v16-prod-238.

Earlier modifications that are now part of the pinned upstream versions (the patch
scripts in `patches/` detect this and change nothing): the erpnext Growth-view fix for
columnar financial reports, the frappe Package Import TarSlip fix (GHSA-58w2-4cjg-hvp6),
and the other 2026-08-22 frappe/erpnext security backports.

## Reproducing the build

The current release is v16-prod-239. Its recipe, `build/releases/v16-prod-239/manifest.json`,
pins the exact v238 base, all eleven upstream archives, the vendored frappe/whatsapp files, the
branding runtime commit and the private EAM commit; it has no wheel to fetch.
`context/Dockerfile` is the exact file that built the deployed image, and `flatten.Dockerfile`
the step that flattened it. Its `prepare.py` downloads the pinned upstream sources from GitHub,
applies the published overlays and verifies every file and permission of the build context
against `context-files.json`. Run from a clean copy of this repository with fresh downloads, it
reproduced the context that built the deployed image byte for byte and mode for mode; so did the
v238, v237, v236 and v235 recipes' `prepare.py` for their images (a recipe with wheels fetches
them from PyPI by URL, size and SHA-256, and a mismatch is fatal). The base's dependency locks
and system layers come from the v225 recipe (`build/releases/v16-prod-225/`) through the
v226–v238 recipes: both Python interpreters use hashed package locks and complete installed-file
inventories; intermediate layers are not claimed to be byte-for-byte reproducible.

A public reader cannot rebuild the private EAM layer without repository access.
The branding runtime and package metadata are published in this mirror. Follow
the inherited v224 and earlier manifests for the retained base's provenance.
Historical `build/Containerfile`, `saas/image/Containerfile` and old patchers alone
do not reproduce v239; the v239 release capsule is the canonical recipe.
