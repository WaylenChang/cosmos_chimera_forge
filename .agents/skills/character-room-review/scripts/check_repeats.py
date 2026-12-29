"""Check a saved 828C catalog and its sampled repeat boundaries offline."""

import argparse
import json
import math
import sys
from pathlib import Path


def check_menu(plans, player):
    # Read only the literal menu from the pinned player. Never execute its JavaScript.
    marker = "const combat794="
    if player.count(marker) != 1:
        raise ValueError("Expected one 828C menu")
    menu, _ = json.JSONDecoder().raw_decode(player.split(marker, 1)[1].lstrip())
    missing = menu.keys() - plans.keys()
    attacks = sum(name.startswith("chr_atk_") for name in menu)
    if missing or len(menu) != 1501 or attacks != 686:
        raise ValueError(f"Wrong menu or missing actions: {sorted(missing)}")
    return dict(menu=len(menu), attacks=attacks)


def check(catalog, seams):
    plans = catalog["plans"]
    picks = catalog["actions"]
    if (not picks or catalog["missing"] or seams["errors"] or picks != catalog["combo"]
            or len(picks) != len(set(picks)) or set(picks) - plans.keys()):
        raise ValueError("Incomplete picker or mixer capture")
    rows = {r["name"]: r for r in seams["data"]}
    if rows.keys() != plans.keys() or len(rows) != len(seams["data"]):
        raise ValueError("Missing, extra or duplicate seam samples")
    for name, plan in plans.items():
        row = rows[name]
        ticks, tail = plan["ticks"], plan["tail"]
        if (type(ticks) is not int or ticks <= 0 or type(tail) is not int or tail < 0
                or tail != row["tail"] or abs(plan["period"] * 30 - ticks - tail) > 1e-6
                or not math.isfinite(plan["period"])):
            raise ValueError(f"Period mismatch for {name}")
        for key in ("entryStep", "exitStep", "maxBody", "maxProp", "propAngle"):
            if not math.isfinite(row[key]) or row[key] < 0:
                raise ValueError(f"Invalid {key} for {name}")
        if not (0 <= row["endGap"] < 1e-5 and 0 <= row["repeat"] < 1e-5
                and 0 <= row.get("toolGap", 0) <= 1e-5):
            raise ValueError(f"Open seam for {name}")
    counts = dict(plans=len(plans), picker=len(picks),
                  returns=sum(p["tail"] > 0 for p in plans.values()),
                  props=sum("toolGap" in r for r in rows.values()))
    if counts != dict(plans=1561, picker=1443, returns=1107, props=1502):
        raise ValueError(f"Coverage differs from 828C: {counts}")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("--player", type=Path, help="Also compare the local 828C studio.js menu")
    args = parser.parse_args()
    try:
        def load(name):
            return json.loads((args.capture / name).read_text(encoding="utf8"))
        catalog = load("catalog.json")
        report = check(catalog, load("seams.json"))
        if args.player:
            report.update(check_menu(catalog["plans"], args.player.read_text(encoding="utf8")))
        print(json.dumps(report))
    except (OSError, KeyError, ValueError, TypeError) as error:
        sys.exit(f"Repeat audit stopped: {error}")
