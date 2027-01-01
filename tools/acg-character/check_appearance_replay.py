"""Recheck a material-only Amemori run using the C149 capture format, offline.

Each study has play-{base,slot} and switch-{base,slot} directories. This is
a parity check against recorded digests. It neither runs physics nor measures depth.
"""
import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

from check_amemori_study import ROOT, digest, load_index, require, verify

ROLE = "amemori_sumiha"
EVIDENCE = {"C149": "5a38d33f7e911815ae974d7ef130393380de9d9a09d70e7e3ef9a63a9600b686"}
# Entries are (expected samples, explicit screen ticks). Idle covers entry only.
PLAN = {
    "idle": (1, (0,)), "walk": (33, (8,)), "run": (23, (6,)),
    "crouch_move": (38, (12,)), "jump": (31, (4, 7)),
    "crouch_jump": (30, (5,)), "climb_move": (32, (7, 8)),
}
SWITCH = (49, (16, 17, 21, 32, 33, 47))
STYLES = ("off", "original", "alternate")


def evidence_reader(study, slot, expected):
    manifest = study / (slot + "-evidence.sha256")
    require(digest(manifest) == expected, "Changed evidence manifest")
    files = {}
    for line in manifest.read_text(encoding="utf-8-sig").splitlines():
        sha, name = line.split("  ", 1)
        require(name not in files, f"Duplicate evidence entry {name}")
        files[name] = sha

    def validate(path):
        name = path.resolve().relative_to(study.resolve()).as_posix()
        require(files.get(name) == digest(path), f"Changed or missing evidence: {name}")

    for name in ("pairs.wasm", "allpairs.js", "play.cjs", "play.js", "switch.cjs", "switch.js"):
        validate(study / name)

    def read(path):
        validate(path)
        return json.loads(path.read_bytes())
    return read


def pair_counts(hits, owners):
    results = {}
    for a, b, count in hits:
        pair = tuple(sorted((a, b)))
        require(a != b and pair not in results and a in owners and b in owners, f"Invalid pair {pair}")
        require(type(count) is int and count > 0, f"Invalid count {pair}")
        results[pair] = count
    return results


def compare_trace(control, candidate, style, clip, switch):
    count, screens = SWITCH if switch else PLAN[clip]
    body = style == "off"
    if body:
        screens = ()
    for doc in (control, candidate):
        require(doc["style"] == style and doc["name"] == "chr_" + clip, "Unexpected clip or outfit")
        require(doc["layer"] == ("body" if body else "dressed"), "Wrong layer")
        if not body:
            require(all(doc["outfit"][s] == style for s in
                        ("pack", "middle", "bottoms", "footwear", "hands", "hat", "ear")), "Mixed outfit")
        require(len(doc["rows"]) == count, "Incomplete sequence")
        if switch:
            require(doc["changes"] == [[17, "chr_run", 0], [33, "chr_walk", 0]], "Wrong switch")
        elif clip != "idle":
            require(doc["n"] + 1 == count, "Missing endpoint")
        elif not body:
            require(doc["samePack"] and doc["mounted"] and
                    sorted(doc["mounted"]) == sorted(doc["remounted"]), "Remount failed")
    for field in ("k", "n", "outfit"):
        require(control[field] == candidate[field], f"Changed {field}")
    for field in ("visible", "mounted", "remounted"):
        require(Counter(control.get(field, [])) == Counter(candidate.get(field, [])), f"Changed {field}")
    parts = control["rows"][0]["parts"]
    require(parts == candidate["rows"][0]["parts"], "Changed surface inventory")
    owners = {name: slot for name, slot, _, _, _ in parts}
    require(len(owners) == len(parts) and owners.get("Skin") == "skin", "Duplicate or missing surface")
    skin = next(p for p in parts if p[0] == "Skin")
    require(skin[4] == 295244 and 0 < skin[3] <= 147624, "Unexpected body index statistics")
    if body:
        require(skin[3] == 147624, "Incomplete bare control")
    vertex_count = sum(p[3] for p in parts)
    require(len(parts) == {"off": 1, "original": 645, "alternate": 624}[style], "Missing surface")
    # Every unordered combination involving wardrobe, including full skin.
    h = sum(v in ("skin", "head") for v in owners.values())
    pairs = math.comb(len(parts), 2) - math.comb(h, 2)
    total = Counter({style: count, "screens": len(screens)})
    for tick, (a, b) in enumerate(zip(control["rows"], candidate["rows"])):
        require(a["i"] == b["i"] == tick, f"Misaligned tick {tick}")
        for field in ("signature", "indexHash"):
            require(re.fullmatch("[0-9a-f]{64}", a[field]) and a[field] == b[field],
                    f"Changed {field} at {tick}")
        for field in ("t", "feet", "top", "joints", "vertices", "broad", "tested"):
            require(a[field] == b[field], f"Changed {field} at {tick}")
        require(len(a["feet"]) == 2 and all(math.isfinite(n) for n in a["feet"]), "Invalid support")
        require(a["vertices"] == vertex_count, "Incorrect vertex total")
        expected = pairs if tick in screens else 0
        require(a["tested"] == expected and 0 <= a["broad"] <= expected, f"Invalid screen at {tick}")
        require(bool(a["hits"]) == bool(expected) and len(a["hits"]) <= a["broad"],
                f"Missing or unexpected contact data at {tick}")
        x, y = (pair_counts(row["hits"], owners) for row in (a, b))
        for pair in sorted(x.keys() | y.keys()):
            require(x.get(pair) == y.get(pair),
                    f"Tick {tick} pair {pair}: {x.get(pair, 0)} -> {y.get(pair, 0)}")
        if not body and skin[3] != 147624:
            total["dressed_samples_in_reduced_traces"] += 1
        total["pairs"] += expected
        total["vertices"] += a["vertices"]
    return total


def check(key, local):
    rows = load_index()
    row = rows[key]
    require(row["parent"] != "-", "Choose a derivative")
    require(key in EVIDENCE, "No pinned evidence for this capture format and revision")
    verify(rows, key, local)
    study = local / row["folder"]
    total = Counter()
    read = evidence_reader(study, row["slot"], EVIDENCE[key])
    player = None
    for kind in ("play", "switch"):
        switch = kind == "switch"
        dirs = []
        plan = {(style, clip) for style in STYLES for clip in PLAN
                if not (style == "off" and (switch or clip in ("climb_move", "crouch_jump")))
                and (not switch or clip == "walk")}
        for stage, version in (("base", row["parent"]), (row["slot"], key)):
            folder = study / f"{kind}-{stage}" / ROLE
            dirs.append(folder)
            meta = read(folder / "capture.json")
            require(meta["stage"] == stage and meta["role"] == ROLE and meta["errors"] == []
                    and meta["warm"] is True, f"Invalid capture {folder}")
            require(meta["captureSha"] == digest(study / (kind + ".cjs")), "Changed capture script")
            served = meta["served"].copy()
            require(served.pop(ROLE + "-astra_fit.glb") == rows[version]["glb_sha256"], "Stale GLB")
            require(served["studio.js"] == digest(study / stage / "studio.js"), "Stale studio")
            mount = meta["mount"]
            require(mount["role"] == ROLE and mount["bones"] == 276 and mount["count"] == 158
                    and mount["layer"] == "dressed" and mount["key"] == f"local:chr_protagonist_{ROLE}:astra_fit"
                    and served["character-viewer.js"], "Wrong mount")
            if player is None:
                player = (served, mount)
            require(player == (served, mount), "Different player or initial state")
            require({p.stem for p in folder.glob("*-chr_*.json")} ==
                    {f"{s}-chr_{c}" for s, c in plan}, f"Unexpected action set {folder}")
        for style, clip in sorted(plan):
            filename = f"{style}-chr_{clip}.json"
            try:
                a, b = (read(d / filename) for d in dirs)
                total.update(compare_trace(a, b, style, clip, switch))
            except (ValueError, KeyError) as exc:
                raise ValueError(f"{kind} {filename}: {exc}") from exc
    return total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision", type=str.upper)
    parser.add_argument("--observed-only", action="store_true",
                        help="Accept observed parity despite incomplete skin provenance")
    args = parser.parse_args()
    try:
        result = check(args.revision, ROOT / ".local")
        print(json.dumps(dict(result, observed_parity=True, full_skin_verified=False), sort_keys=True))
        require(args.observed_only, "Legacy traces lack per-tick bare-index proof. Use --observed-only "
                "for a limited parity report. Recapture for full skin.")
    except (OSError, IndexError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
