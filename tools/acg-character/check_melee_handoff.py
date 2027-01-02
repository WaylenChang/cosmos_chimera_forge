"""Verify the G through L mannequin lineage and reconstruct the J review from receipts.

Run with Python -B from the project root. The default is offline. No extraction,
packing, solver runs, browser launches or changes to the retained room.
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from check_greatsword_handoff import DATA, ROOM, ROOT, digest, glb, require

POLES = DATA / "poles"
PINS = {
    "G": "be00ee697d49298a8fcbc5aefcc7ed7f533638e212742e9d99a8ba81869ee46b",
    "H": "78083da72125e39921edca3acdf4c6581993e6af64133067bd3e64b10660420d",
    "I": "4e690472f1d8e9da0bff0004fb64613ce96ce3ba6b89bdfe85c026b157431123",
    "J": "b349f0afc2b74b772e9a7a39ce42b1c42b734c456ce83657fa675c38cda97bdf",
    "K": "5f34f6375cb55b44331975b6e8e9cc0a9d4719fe484034235e980a2123827cdd",
    "L": "a8c599e54e7e2d30f6aede74dffa535f3cfd13d903ffe2d16f94dcb019ae514c",
}
LONG = {"spear_2h", "banner_2h", "staff_2h", "scythe"}
ACTORS = LONG | {"axe_2h", "axe_hammer_2h", "sword_2h"}


def table(name):
    with (POLES / name).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def read(name):
    return json.loads((POLES / name).read_bytes())


def unique(items, *fields):
    result = {}
    for row in items:
        key = tuple(row[field] for field in fields)
        require(key not in result, f"Duplicate {fields} {key}")
        result[key] = row
    return result


def peaks(samples, stage):
    """Recompute D3 from rounded world metres. Keep the native t-1 to t+2 label."""
    keys = samples[::2]
    groups = []
    for t in range(1, len(keys) - 2):
        def magnitude(joint):
            def component(axis):
                field = stage + "_" + joint + axis
                a, b, c, d = (float(r[field]) for r in keys[t - 1:t + 3])
                return (d - 3*c + 3*b - a) * 1000
            return math.hypot(*(component(axis) for axis in "XYZ"))

        measured = max(map(magnitude, ("rearElbow", "rearWrist", "guideElbow", "guideWrist")))
        original = float(keys[t][stage + "_armD3Mm"])
        # Four rounded 7-decimal positions, absolute coefficient sum 8 per axis.
        require(abs(measured - original) <= 0.0007, f"{stage} D3 disagreement at {t}")
        if original > 14:
            if not groups or groups[-1][-1][1] + 1 != t:
                groups.append([])
            groups[-1].append((original, t))
    return [(g[0][1], g[-1][1], max(g, key=lambda p: p[0])[1]) for g in groups]


def support(samples, case):
    added = 0
    for side in ("left", "right"):
        for row in samples:
            a, b = (float(row[f"{v}_{side}Loaded"]) for v in "JK")
            require(a in (0, 1) and b in (0, 1) and a <= b,
                    f"Lost support in case {case['case']} {side} at {row['tick']}")
            added += int(b - a)
    for stage, column, field in (("J", "DriftMm", "jSlipMm"), ("K", "DriftMm", "kSlipMm"),
                                 ("K", "OldMaskMm", "fixedSlipMm")):
        worse = max(math.fsum(float(r[f"{stage}_{s}{column}"]) for r in samples)
                    for s in ("left", "right"))
        require(abs(worse - float(case[field])) <= len(samples)*0.000000051,
                f"Wrong shoe travel for case {case['case']} {field}")
    return added


def review(k, l):
    flagged = {(r["stem"], r["name"]) for r in table("J/review.csv")
               if "arm third difference" in r["notes"].split(", ")}
    slips = unique(table("J/remaining-vs-H.csv"), "stem", "name")
    cases = unique(table("K/review.csv"), "stem", "clip")
    require(len(flagged) == 32 and len(slips) == 4 and not flagged.intersection(slips)
            and set(cases) == flagged.union(slips), "Wrong J issue set")
    require(flagged == {key for key, r in k.items() if float(r["J_armJerkMm"]) > 14},
            "J issue list and full screen disagree")
    expected = defaultdict(list)
    for r in table("K/peaks.csv"):
        expected[r["case"], r["stage"]].append(tuple(int(r[x]) for x in ("first", "last", "peak")))
    counts = Counter()
    seen = set()
    added = Counter()
    for n, rows in itertools.groupby(table("K/frame-samples.csv"), lambda r: r["case"]):
        frames = list(rows)
        key = frames[0]["stem"], frames[0]["name"]
        case = cases[key]
        require(key not in seen and n == case["case"] and len(frames) == int(k[key]["samples"])
                and all((r["stem"], r["name"], float(r["tick"])) == (*key, i/2)
                        for i, r in enumerate(frames)), f"Missing or shifted half tick in {key}")
        seen.add(key)
        for stage in "JK":
            runs = peaks(frames, stage)
            require(runs == expected[n, stage], f"Peak groups changed in {stage} {key}")
            counts[stage] += len(runs)
        added[n] = support(frames, case)
        if key in slips:
            h, j = float(slips[key]["H_mm"]), float(slips[key]["J_mm"])
            require(j == float(case["jSlipMm"]) and h == float(case["hSlipMm"]) and j > h+1
                    and max(float(case[f]) for f in ("kSlipMm", "fixedSlipMm")) < h
                    and float(case["largestTipShiftMm"]) == 0, f"Support regression {key}")
    require(seen == set(cases) and counts == {"J": 63, "K": 7} and sum(added.values()) == added["34"] == 1,
            "Incomplete frame review or changed support")
    retained = {cases[key]["case"] for key, row in l.items() if float(row["armJerkMm"]) > 14}
    require(retained == {"21", "25", "27", "30", "31"}, "Reclassify the L residuals")
    print("J 32 arm rows / 63 groups and 4 slip branches. K 7 groups. L 5 retained rows.")


def check_pair(a, b):
    label = str((a["gap"], a["offset"]))
    require(all(a[x] == b[x] for x in ("outcome", "second", "decision", "freeze", "stopped")),
            f"Duel results changed {label}")
    if b["outcome"] == "parry":
        hit = b["hits"][0]
        delay = (hit["frame"] - a["at"]["local"]) / 120
        require(b["freeze"] == 0.1 and 0 <= delay <= 3/120
                and math.isclose(b["wall"] - b["decision"], delay, abs_tol=1e-9)
                and math.isclose(b["at"]["local"], hit["frame"])
                and math.dist(b["at"]["hit"], hit["pos"]) < 1e-6, f"Early or late parry {label}")
    else:
        require(b["wall"] == b["decision"], f"Shifted a non-parry {label}")


def playback():
    a, b = [unique(read(f"L/blades-{v}.json")["rows"], "gap", "offset") for v in "KL"]
    grid = set(itertools.product((0, -0.25, 0.45, 1.2), (0, -0.22, 0.42, 0.8)))
    require(a.keys() == b.keys() == grid, "Incomplete duel matrix")
    for key in grid:
        check_pair(a[key], b[key])
    require(b[0.45, 0]["hits"] and b[0.45, 0]["outcome"] == "miss", "Lost grazing miss")
    runs = set()
    for r in read("L/continuous.json"):
        query = parse_qs(urlsplit(r["url"]).query)
        whole = "atk_whirlwind" in r["phases"]
        require(r["finished"] and r["stop"] == 1 and not r["remaining"] and not r["reversals"]
                and not r["repeat"] and query["rate"] == ["1"], "Interrupted or reversed run")
        if whole:
            require(len(set(r["beats"])) == 9 and r["beats"] == sorted(r["beats"])
                    and r["phases"][-1] == "atk_dash", "Lost flurry beat or exit")
        else:
            require(r["phases"] == ["atk_whirlwind_" + s for s in ("start", "loop", "finish")]
                    and r["turn"] == 2, "Bad release sequence")
        runs.add((query["weapon"][0], whole))
    require(runs == set(itertools.product(("staff_2h", "scythe"), (True, False))), "Missing flurry")

def check_beats(clips):
    for name, link in clips.items():
        if not link.get("combo"):
            continue
        attack, target = clips[link["attack"]], clips[link["target"]]
        last = max(attack.get("beats") or [attack["event"]["tick"]])
        first = min(target.get("beats") or [target["event"]["tick"]])
        require(last < link["depart"] < attack["frames"]-1 and 0 < link["resume"] < first,
                f"Truncated strike or missing tangent at {name}")


def phases(stem, clips):
    """Compare every sustained pose after the animated root rotates the local hip."""
    import numpy as np
    sys.path.insert(0, str(ROOM))
    try:
        import readback
        require(Path(readback.__file__).resolve() == ROOM / "readback.py", "Wrong rig reader")
    finally:
        sys.path.pop(0)
    roles = {c["route"]: name for name, c in clips.items() if not c.get("transition")}

    def sample(role):
        t, pos, rot, props, meta = readback.get("B", stem + "_pL", roles[role])
        require(np.max(abs(t - np.arange(len(t))/120)) < 1e-6, f"Bad clock {role}")
        return pos, rot, props, meta

    base = "atk_whirlwind"
    p, q, items, full = sample(base)
    order = [base + "_" + phase for phase in ("start", "loop", "loop", "finish")]
    require([r for r, _, _ in full["phases"]] == order, f"Wrong phase order {stem}")
    travel, beats, cursor = np.zeros(3), [], 0
    for role, first, last in full["phases"]:
        x, y, tools, part = sample(role)
        require(first == cursor and last == first + len(x)-1, f"Bad offsets for {stem} {role}")
        section = slice(first, last+1)
        # Root stays at the origin. Hips, descendants and the rigid prop carry travel.
        require(np.max(abs(p[section, 1:]-x[:, 1:]-travel)) < 1e-5
                and np.max(abs(q[section]-y)) < 1e-5, f"Body mismatch {stem} {role}")
        require(items.keys() == tools.keys() and items, f"Wrong props for {stem}")
        for key, tool in tools.items():
            a = items[key][section]
            dots = np.sum(a[:, 3:7] * tool[:, 3:7], axis=1)
            require(np.max(abs(a[:, :3]-tool[:, :3]-travel)) < 1e-5
                    and np.max(abs(abs(dots)-1)) < 1e-6 and np.array_equal(a[:, 7:], tool[:, 7:]),
                    f"Prop mismatch {stem} {role}")
        cursor = last
        travel += part["delta"]
        beats.extend(first + tick for tick in part.get("beats", []))
    require(cursor == len(p)-1 and np.max(abs(travel-full["delta"])) < 1e-5, f"Travel mismatch {stem}")
    if stem in {"staff_2h", "scythe"}:
        require(len(beats) == 9 and beats == full["beats"], f"Wrong assembled accents {stem}")


def banks(poses):
    k, l = [unique(table(v + "/all-clips.csv"), "stem", "name") for v in "KL"]
    require(k.keys() == l.keys() and Counter(r["kind"] for r in l.values()) ==
            {"public": 277, "combo": 2134, "stance": 74}, "Missing clips or aliases")
    sources = unique(table("J/sources.csv"), "weapon", "id", "route")
    roles = Counter(r["filmRole"] for r in sources.values())
    require(roles == {"partial estimate": 79, "reference only": 13,
                      "composite, see children": 4, "missing": 59}
            and sum(bool(json.loads(r["decodedSeconds"])) for r in sources.values()) == 96,
            "Source coverage changed")
    expected, catalog, clips = set(), set(), set()
    locks = {v: read(v + "/locked.json") for v in "KL"}
    for stem in sorted(ACTORS):
        for v, parent in (("K", "J"), ("L", "K")):
            info = locks[v][stem]
            raw = (DATA / "B" / f"{stem}_p{v}.glb").read_bytes()
            require(digest(raw) == info["hash"] and
                    digest((DATA / "B" / f"{stem}_p{parent}.glb").read_bytes()) == info["parent"],
                    f"Parent or child changed for {stem} {v}")
        doc = glb(raw)
        tags = doc["asset"]["extras"]
        require((tags["stem"], tags["revision"], tags["stage"], tags["rate"]) ==
                (stem, 25, "L", 120), f"Unexpected L bank {stem}")
        require(tags["motionParent"] == locks["L"][stem]["parent"], f"Wrong K control {stem}")
        public = []
        entries = {name: item["extras"] for (name,), item in unique(doc["animations"], "name").items()}
        check_beats(entries)
        if poses:
            phases(stem, entries)
        for name, e in entries.items():
            key = stem, name
            clips.add(key)
            require(int(l[key]["samples"]) == 2*e["frames"]-1, f"Missing half steps {key}")
            if not e.get("transition"):
                public.append(name)
                if stem in LONG:
                    catalog.add((stem, e["id"], e["route"]))
        expected.update(itertools.product([stem], public, public))
    paths = unique(table("L/paths.csv"), "stem", "source", "target")
    require(sources.keys() == catalog and clips == l.keys(), "Source or animation mapping changed")
    require(paths.keys() == expected and len(paths) == 10971 and
            all(r["jEdge"] == r["kEdge"] for r in paths.values()) and
            sum(p["queued"] == "direct" for p in paths.values()) == 28 and
            sum(bool(p["queued"]) for p in paths.values()) == 2650, "Branch coverage or seam changed")
    for key, current in l.items():
        for r, parent in ((k[key], "J_"), (current, "K_")):
            require(r["crossings"] == "0" and float(r["armJerkMm"]) <= float(r[parent+"armJerkMm"])
                    and max(float(r["slip"]), float(r["fixedSlip"])) <= float(r[parent+"slip"])
                    and r["angle"] == r[parent+"angle"] and r["velocityAt"] == r[parent+"velocityAt"],
                    f"Recheck motion against {parent[0]} for {key}")
        require(all(current["K_"+x] == k[key][x] for x in
                    ("slip", "step", "armJerkMm", "angle", "velocityAt"))
                and float(current["velocity"]) >= float(current["K_velocity"])
                and current["slip"] == current["K_slip"], f"Broken K to L comparison {key}")
    review(k, l)
    print(f"{len(catalog)} long-weapon IDs, {len(clips)} clips, {len(paths)} ordered pairs, 2650 queue cases.")


def verify(live=False, inputs=False, poses=False):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for stage, pin in PINS.items():
        name = "G-local-review.zip" if stage == "G" else f"{stage}-review.zip"
        with (POLES / stage / name).open("rb") as archive:
            require(hashlib.file_digest(archive, "sha256").hexdigest() == pin, f"Changed archive {name}")

    def check(path, *flags):
        subprocess.run([sys.executable, "-B", str(path), *flags], cwd=ROOT, check=True)

    flags = ["--live"] if live else []
    check(ROOT / "tools/acg-character/check_greatsword_handoff.py", *flags)
    check(ROOT / "tools/acg-character/check_poles_handoff.py", *flags, *(["--inputs"] if inputs else []))
    check(ROOM / "G/check_g.py", *flags)
    sys.path.insert(0, str(ROOM / "L"))
    try:
        from check_l import check_archive
        for stage, successor in zip("HIJKL", ("I", "J", "K", "L", "../SingleQ")):
            check_archive(stage, POLES / stage / f"{stage}-review.zip", successor)
        if live:
            from check_l import verify as verify_l, read, D
            require(verify_l()[0] == read(D/"summary.json"), "L summary changed")
    finally:
        sys.path.pop(0)
    banks(poses)
    if poses:
        print("Seven L series match every native pose of start, two cycles and finish.")
    playback()
    print("Four continuous flurry receipts and 16 K/L duel pairs verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also compare served bytes on 19831")
    parser.add_argument("--inputs", action="store_true", help="Also check the earlier pole input cache")
    parser.add_argument("--poses", action="store_true", help="Reopen all seven L series with the rig reader")
    args = parser.parse_args()
    verify(args.live, args.inputs, args.poses)
