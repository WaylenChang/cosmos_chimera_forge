"""Verify the archived Amemori 73/76 comparison and locate contact and motion regressions."""

import argparse
import json
from hashlib import sha256

import numpy as np
from check_strap74 import gaps, stats
from stage_strap76 import check_archive, evidence, pins, verify_copy
from stage_strap76 import study as root
from verify_fit63 import CLIPS, RAIN, STYLES, digest, require
from verify_rain71 import ROUTE, served


def verify_receipt(receipt, control):
    player = pins["studio.js"] if control else evidence["strap76/studio.js"]
    require(
        receipt == {ROUTE: pins[RAIN + ".glb"], "studio.js": player},
        "Unexpected model or player receipt",
    )


def motion_metrics(frames, duration):
    count = round(duration * 30)
    require(
        len(frames) == count + 1
        and all(
            f["frame"] == i and abs(f["time"] - duration * i / count) < 1e-6
            for i, f in enumerate(frames)
        ),
        "Missing or reordered frames",
    )
    tracks = np.asarray([f["tracks"] for f in frames])
    require(
        tracks.shape == (count + 1, 2, 61, 2, 3) and np.isfinite(tracks).all(),
        "Invalid webbing edge tracks",
    )
    # Same free stations as the original probe. The midpoint is local to UpperChest.
    center = tracks[:, :, 4:40].mean(axis=3)
    chord = np.linalg.norm(center[:, :, 4:] - center[:, :, :-4], axis=-1)
    span = np.ptp(chord, axis=0).max(axis=1)
    require(span.min() > 0.05, "No measurable chord change on one strap")
    steps = np.linalg.norm(np.diff(center, axis=0), axis=-1)
    i, band, j = map(int, np.unravel_index(steps.argmax(), steps.shape))
    return dict(
        chord_range_mm=span.round(2).tolist(),
        peak_step_mm=round(float(steps.max()), 2),
        frames=[i, i + 1],
        band_index=band,
        station=j + 4,
    )


def contacts(frames):
    hits = []
    for f in frames:
        for pair, (n, indices, samples) in f["results"].items():
            require(
                n > 0 and len(samples) == n and {s[0] for s in samples} == set(indices),
                "Bad contact evidence",
            )
            event = dict(frame=f["frame"], pair=pair, pairs=n)
            if pair.startswith("Shoulder strap"):
                require(all(0 <= i < 854 for i in indices), "Unexpected strap vertex")
                # Only the first indexed vertex of each hit triangle was logged.
                event["first_vertex_rows"] = sorted({(i // 7) % 61 for i in indices})
            hits.append(event)
    return hits


def capture(name, live=False, room=root, port=18676):
    folder = room / name
    control = name == "control/baseline"
    continuous = name == "motion"
    receipt = json.loads((folder / "served.json").read_bytes())
    verify_receipt(receipt, control)
    if live:
        for filename, h in receipt.items():
            require(
                sha256(served(18673 if control else port, filename)).hexdigest() == h,
                filename + " live drift",
            )
    index = folder / (RAIN + ".json")
    require(digest(index) == pins["final/catalog.json"], "Wrong 73 catalog")
    catalog = json.loads(index.read_bytes())
    ledger = folder / "rows.jsonl"
    if room == root:
        require(
            digest(ledger) == evidence["strap76/" + name + "/rows.jsonl"],
            "Archive drift: " + name,
        )
    records = {}
    for line in ledger.read_bytes().splitlines():
        row = json.loads(line)
        key = (row["role"], row["style"], row["clip"])
        require(key not in records and 0 <= row["remount"] <= 1e-6, str(key))
        idx = row["index"]
        require(CLIPS.get(idx) == row["clip"] == catalog[idx][1], "Clip mismatch")
        frames = row["fit"]
        if continuous:
            require(
                row["D"] == catalog[idx][2] and row["steps"] == round(row["D"] * 30),
                "Timing drift",
            )
            records[key] = dict(
                samples=len(frames),
                hits=contacts(frames),
                **motion_metrics(frames, row["D"]),
            )
        else:
            require(len(frames) == 4, str(key))
            for f in frames:
                distances = np.asarray(f["cloth"], dtype=float)
                require(
                    distances.shape == (2, 61, 14)
                    and np.isfinite(distances).all()
                    and distances.min() >= 0,
                    "Invalid distance grid",
                )
                for data in f["results"].values():
                    del data[2:]
            records[key] = row
    require(
        records.keys()
        == {
            (RAIN, s, c)
            for s in STYLES
            for c in CLIPS.values()
            if not continuous or c != "chr_idle"
        },
        "Incomplete " + name,
    )
    return records


def check(live=False, replay=None):
    check_archive()
    room, port = verify_copy(replay) if replay else (root, 18676)
    pairs = []
    for name in ("control/baseline", "final"):
        rows = (
            capture(name, live)
            if name == "control/baseline"
            else capture(name, live, room, port)
        )
        sections = [
            min(r)
            for row in rows.values()
            for f in row["fit"]
            for side in f["cloth"]
            for r in gaps(RAIN, side)
        ]
        print(name, "max section minimum in mm", max(sections))
        pairs.append(stats(RAIN, rows))
    a, b = pairs
    print(
        "New, cleared, worsened",
        len(b.keys() - a.keys()),
        len(a.keys() - b.keys()),
        sum(b[k] > a[k] for k in a.keys() & b.keys()),
    )
    comparison = {k: [a.get(k, 0), b.get(k, 0)] for k in sorted(a.keys() | b.keys())}
    saved = json.loads((root / "final/comparison.json").read_bytes())
    if replay:
        changed = {
            key: (saved.get(key, [0, 0])[1], comparison.get(key, [0, 0])[1])
            for key in saved.keys() | comparison.keys()
            if saved.get(key, [0, 0])[1] != comparison.get(key, [0, 0])[1]
        }
        print("Sparse contact changes vs archived 76", changed)
    else:
        require(saved == comparison, "Comparison drift")
    for key, metrics in capture("motion", live, room, port).items():
        print(key[1:], json.dumps(metrics))
    print("Evidence verified. Residuals require replay and visual review.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live", action="store_true", help="Also verify the two running rooms"
    )
    parser.add_argument("--replay", metavar="strap76_NAME")
    args = parser.parse_args()
    check(args.live, args.replay)
