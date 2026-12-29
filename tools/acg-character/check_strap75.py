"""Compare strap75 to the matched strap74 captures and check continuous playback."""

import argparse
import json
from hashlib import sha256
from urllib.request import urlopen

import numpy as np
from check_strap74 import gaps, read, stats
from fit_release import BASE, ROLES

ROOT = BASE / "strap75"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def load(label, live):
    path = ROOT / label
    require(path.parent == ROOT and path.is_dir(), label)
    receipt = json.loads((path / "served.json").read_bytes())
    for key in ["studio.js", *(r + "-astra_fit.glb" for r in ROLES)]:
        filename = key.replace("-astra_fit", "")
        data = (ROOT / filename).read_bytes()
        require(receipt[key] == sha256(data).hexdigest(), key)
        if key.endswith(".glb"):
            require(data == (BASE / "strap74" / filename).read_bytes(), filename)
        if live:
            with urlopen("http://127.0.0.1:18675/" + key, timeout=20) as response:
                require(response.read() == data, key + " live")
    rows = {}
    for line in (path / "rows.jsonl").read_bytes().splitlines():
        row = json.loads(line)
        key = row["role"], row["style"], row["clip"]
        require(key not in rows and row["remount"] <= 1e-6, key)
        rows[key] = row
    return rows


def screen(label, live):
    original = read("final74")
    current = load(label, live)
    require(
        original.keys() == current.keys() and len(current) == 18, "Incomplete screen"
    )
    for key, row in current.items():
        require(len(row["fit"]) == 4 and original[key]["index"] == row["index"], key)
        for frame in row["fit"]:
            require(
                len(frame["cloth"]) == 2
                and all(np.isfinite(gaps(key[0], s)).all() for s in frame["cloth"]),
                key,
            )
            for pair, values in frame["results"].items():
                n, sections, points = values
                require(len(points) == n, pair)
                frame["results"][pair] = [n, sections]
    comparison = {}
    for role in ROLES:
        a, b = stats(role, original), stats(role, current)
        comparison[role] = {
            k: [a.get(k, 0), b.get(k, 0)] for k in sorted(a.keys() | b.keys())
        }
        print(
            "new, cleared, worsened",
            len(b.keys() - a.keys()),
            len(a.keys() - b.keys()),
            sum(a[k] < b[k] for k in a.keys() & b.keys()),
        )
    (ROOT / label / "comparison.json").write_text(
        json.dumps(comparison, indent=2), encoding="utf8"
    )


def motion(label, live):
    rows = load(label, live)
    expected = {
        (role, style, action)
        for role in ROLES
        for style in ("original", "alternate")
        for action in ("chr_walk", "chr_run")
    }
    require(rows.keys() == expected, expected ^ rows.keys())
    summary = {}
    for key, row in rows.items():
        frames = row["fit"]
        count = round(row["D"] * 30)
        require(row["steps"] == count and len(frames) == count + 1, key)
        for i, f in enumerate(frames):
            require(
                f["frame"] == i and abs(f["time"] - i * row["D"] / count) < 1e-6, key
            )
        tracks = np.array([f["tracks"] for f in frames])
        require(
            np.isfinite(tracks).all()
            and tracks.shape[1] == 2
            and tracks.shape[3:] == (2, 3),
            key,
        )
        # A change in distance between two material stations cannot be caused
        # by rigid motion of the torso or camera.
        start, end = {
            "roen": (5, 31),
            "amemori_sumiha": (4, 40),
            "yeh_chengxi": (2, 17),
        }[key[0]]
        center = tracks[:, :, start:end].mean(axis=3)
        chord = np.linalg.norm(center[:, :, 4:] - center[:, :, :-4], axis=-1)
        bend = np.ptp(chord, axis=0).max(axis=1)
        require(np.min(bend) > 0.05, ("rigid path", key))
        step = np.linalg.norm(np.diff(center, axis=0), axis=-1)
        hits = {
            f["frame"]: {k: v[0] for k, v in f["results"].items()}
            for f in frames
            if f["results"]
        }
        item = dict(
            samples=len(frames),
            hits=hits,
            pairs=sum(sum(h.values()) for h in hits.values()),
            bend_mm=bend.round(2).tolist(),
            peak_step_mm=round(float(step.max()), 2),
        )
        print(
            key,
            len(frames),
            len(hits),
            item["pairs"],
            item["bend_mm"],
            item["peak_step_mm"],
        )
        summary["/".join(key)] = item
    (ROOT / label / "motion.json").write_text(
        json.dumps(summary, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screen")
    parser.add_argument("--motion")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if not (args.screen or args.motion):
        parser.error("Specify a capture")
    if args.screen:
        screen(args.screen, args.live)
    if args.motion:
        motion(args.motion, args.live)
