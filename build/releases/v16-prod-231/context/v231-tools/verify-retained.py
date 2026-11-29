#!/usr/bin/env python3
"""Guard the retained-app overlay copy before replacing any bytes.

The build starts FROM the previous release image, which already carries the reviewed overlays of every app the pins
retain (an action other than replace), so every overlay row of a retained app must be at its reviewed after state
(fail closed otherwise). The retained set is read from the pins shipped beside this guard; a replaced app's rows are
applied to its new frozen source and checked by apply-source.py --verify instead."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = Path("/home/frappe/frappe-bench")


def retained_apps(pins):
    return sorted(app for app, row in pins["apps"].items() if row["action"] != "replace")


if __name__ == "__main__":
    retained = retained_apps(json.loads((HERE / "pinned-inputs.json").read_text()))
    rows = json.loads((HERE / "source-overlays.json").read_text())["files"]
    checked = 0
    for row in rows:
        app = Path(row["path"]).parts[1]
        if app not in retained:
            continue
        if hashlib.sha256((BENCH / row["path"]).read_bytes()).hexdigest() != row["after_sha256"]:
            raise RuntimeError("Retained source differs from reviewed overlay boundary: " + row["path"])
        checked += 1
    print("PASS: %d retained overlay file(s) equal the reviewed after state (retained apps: %s)"
          % (checked, ", ".join(retained) or "none"))
