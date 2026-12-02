#!/usr/bin/env python3
"""Reapply the native chart dependency correction with all-file preflight and idempotent guards; check the ECharts locks."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
# The Nexum Air ECharts presentation wrapper (it re-coloured and re-sized every chart through NexumCharts.echartsOptions)
# is retired: owner decision 2026-11-23, the apps keep Frappe's and frappe-ui's own chart colours and sizing. A frontend the
# pins replace is installed fresh from its frozen lock and must not carry it; a retained frontend keeps its inherited
# node_modules and build output untouched.
RETIRED_WRAPPER = "window.NexumCharts"

# The ECharts versions reviewed per frontend (what each frozen lock installs). A retained Insights keeps the 5.6.0
# node_modules its inherited build installed; a replaced Insights installs 6.1.0 from the frozen lock of its 3.50 line.
REVIEWED_ECHARTS = (("crm/frontend", ("6.1.0",)), ("helpdesk/desk", ("6.1.0",)), ("insights/frontend", ("5.6.0", "6.1.0")))


def replaced_apps():
    """The apps the pins shipped beside this tool replace (prepare.py copies pinned-inputs.json into the tools directory)."""
    pins = json.loads((HERE / "pinned-inputs.json").read_text())
    return {app for app, row in pins["apps"].items() if row["action"] == "replace"}


def chart_patcher():
    """patchers/patch-dependencies.py as a module: its reviewed frappe-charts record and statements (its main is not run)."""
    spec = importlib.util.spec_from_file_location("nexum_chart_patcher", HERE / "patchers/patch-dependencies.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(root, verify=False):
    root = Path(root)
    replaced = replaced_apps()
    for frontend, versions in REVIEWED_ECHARTS:
        base = Path("apps") / frontend / "node_modules/echarts"
        if json.loads((root / base / "package.json").read_text())["version"] not in versions:
            raise ValueError("ECharts locked version drift: " + frontend)
        if frontend.split("/")[0] in replaced and RETIRED_WRAPPER in (root / base / "lib/core/echarts.js").read_text():
            raise ValueError("Retired Nexum Air ECharts wrapper in a rebuilt frontend: " + frontend)
    patcher = chart_patcher()
    package = patcher.package_dir(root)
    _version, record = patcher.review_of(package)  # an unreviewed or pending frappe-charts refuses before any byte changes
    base = package.relative_to(root)
    paths = {base / patcher.SRC: (root / base / patcher.SRC).read_text().replace(patcher.SRC_OWNED, patcher.SRC_SHARED)}
    for name, (_digest, shared) in record["dist"].items():
        path = base / "dist" / name
        paths[path] = (root / path).read_text().replace(patcher.owned_statement(shared), shared)
    # The patcher still verifies all four exact frappe-charts input hashes. It runs on
    # normalized copies, so one bad target cannot partially alter the image.
    with tempfile.TemporaryDirectory(prefix="v228-chart-guards-") as folder:
        temp = Path(folder)
        for path, content in paths.items():
            target = temp / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)
        shutil.copyfile(root / base / "package.json", temp / base / "package.json")  # the version the patcher reviews
        subprocess.run([sys.executable, "-B", str(HERE / "patchers/patch-dependencies.py"), str(temp)], check=True)
        for path, old in paths.items():
            patched = (temp / path).read_bytes()
            if patched == old.encode():
                raise ValueError("Old dependency code remains: " + str(path))
            if verify and (root / path).read_bytes() != patched:
                raise ValueError("Dependency patch absent/drifted: " + str(path))
        if not verify:
            for path in paths:
                (root / path).write_bytes((temp / path).read_bytes())
        result = {str(p): hashlib.sha256((root / p).read_bytes()).hexdigest() for p in paths}
    return {"pass": True, "files": result}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    print(json.dumps(run(args.root, args.verify), sort_keys=True))
