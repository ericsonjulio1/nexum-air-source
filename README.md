# Nexum Air — Corresponding Source

This repository is the **Corresponding Source** for the open-source software that
powers [Nexum Air](https://nexumair.com), published to satisfy the **GNU Affero
General Public License v3 (AGPLv3) §13** for the AGPL-licensed applications we run.

Nexum Air is a hosted (SaaS) ERP service operated by **Nordstern Engineering
Design Services** (Philippines), built on the [Frappe](https://frappeframework.com)
framework and a number of Frappe / ERPNext applications.

## What's here

| Path | Contents |
|------|----------|
| `my_branding/` | Our application — branding, naming, role profiles, storage quotas, and the runtime customisations layered on top of the apps below. This is the work that links to and modifies the AGPL apps. |
| `build/releases/` | Release-specific image recipes, exact source manifests, frontend locks and retained patches. |
| `build/Containerfile`, `build/build.sh` | Historical build tooling; use the relevant release capsule for current images. |
| `build/apps.json`, `build/apps.pinned.json` | Historical manifests; current source identities are in `SOURCES.md` and the release capsule. |
| `patches/` | Human-readable description of our modifications to bundled apps. |
| `SOURCES.md` | The full manifest: every bundled app, its license, and its pinned commit. |

## Bundled applications

The bundled Frappe / ERPNext apps are **not** copied here — their source is their
public upstream repository at the commit pinned in the release manifest. See
`SOURCES.md` for the complete list of eleven upstream apps and licenses. Seven
are AGPLv3 (crm, drive, gameplan, helpdesk, insights, print_designer, telephony);
the rest are GPLv3 or MIT. Historical manifests also include apps no longer installed.

## Reproducing the running image

Use the [v239 release recipe](build/releases/v16-prod-239/README.md). On the exact v238 image it
repairs PDFs with a letterhead, updates Gameplan to 0.1.69 and moves Print Designer and Telephony
to newer commits of their development branches. It rebuilds all eleven bundled upstream
applications from their pinned sources, changes no Python dependency, and ships the exact
Dockerfile, the published source overlays (with the MIT-licensed frappe/whatsapp v1.9.0 interface
files that CRM and Helpdesk build from) and a `prepare.py` that downloads the pinned sources and
verifies the prepared build context file by file. The
[v238 recipe](build/releases/v16-prod-238/README.md) (Frappe 16.68.0, ERPNext 16.64.1, HRMS
16.62.0, CRM 16.10.0, Helpdesk 16.4.0, Drive 0.4.6, Insights 3.52.2, Gameplan 0.1.68 and three
Python wheels; live 28–31 December 2026) describes that base. The
[v237 recipe](build/releases/v16-prod-237/README.md) (Frappe 16.65.0, ERPNext 16.63.0, HRMS
16.60.3, CRM 16.8.0, Insights 3.52.1, Gameplan 0.1.56 and orjson replaced by meteorjson; live
16–28 December 2026) and the
[v236 recipe](build/releases/v16-prod-236/README.md) (Frappe 16.63.2 and Gameplan 0.1.52, no
dependency change; live 9–16 December 2026) describe the two before it. The
[v235 recipe](build/releases/v16-prod-235/README.md) (Frappe 16.63.1, ERPNext 16.62.0, HRMS
16.60.2, CRM 16.7.0, Helpdesk 16.3.0, Drive 0.4.5 and the filelock 4.3.3 wheel; live 7–9
December 2026) comes before those. The
[v234 recipe](build/releases/v16-prod-234/README.md) (Frappe 16.62.0, live 3–7 December 2026)
was published late, after v234 had been replaced. The
[v233](build/releases/v16-prod-233/README.md),
[v232](build/releases/v16-prod-232/README.md), [v231](build/releases/v16-prod-231/README.md),
[v230](build/releases/v16-prod-230/README.md), [v229](build/releases/v16-prod-229/README.md),
[v228](build/releases/v16-prod-228/README.md), [v227](build/releases/v16-prod-227/README.md),
[v226](build/releases/v16-prod-226/README.md) and [v225](build/releases/v16-prod-225/README.md)
recipes describe the earlier chain; the v225 recipe pins the v224 base, the system layers, retained
patches and frontend dependency locks. Both the application and Bench maintenance Python
environments have hashed package locks and complete installed-file inventories. Historical
`build/Containerfile` tooling alone does not reproduce the current service. Private EAM
repository access is required to rebuild its layer.

## License

`my_branding`'s own files are MIT-licensed (`license.txt`). Because the
application links to and modifies AGPLv3 applications at runtime, the deployed
combination is governed by AGPLv3, and this repository is the source offer for it.

Questions: **hello@nexumair.com** · Hosted offer page: <https://nexumair.com/source.html>
