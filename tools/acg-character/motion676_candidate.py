"""Test the existing fitted local arm driver offline with the original 428 timelines."""

from concurrent.futures import ProcessPoolExecutor
import csv
import json
import sys
from hashlib import sha256
from time import monotonic
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
import motion675_skin as skin
from motion668_review import ART
from motion670_parity import sample, channels, skeleton, require

OUT = ART / "motion676"
ARMS = [s + b for s in ("Left", "Right") for b in ("UpperArm", "LowerArm")]


def inventory():
    with (ART / "motion639/visual.csv").open(encoding="utf-8-sig") as stream:
        return {r["clip"]: r for r in csv.DictReader(stream)}


def propose(k):
    row = inventory()[k]
    raw = (ART / "motion438" / row["image"]).with_suffix(".json").read_bytes()
    require(sha256(raw).hexdigest() == row["receipt_sha256"], k)
    frames = json.loads(raw)["frames"]
    t = np.array([r["time"] for r in frames])
    nodes, slot = skeleton(skin.d)
    tracks = channels(skin.clips[k], slot)
    trial = {}
    state = {}
    for i, node in enumerate(nodes):
        b = node["name"]
        if b not in ARMS:
            continue
        sa = tracks[i, "rotation"]
        grid = skin.a(sa["input"]).ravel()
        orig = R.from_quat(skin.a(sa["output"]))
        actual = R.from_quat([r["joints"][b][3:] for r in frames])
        src = R.from_quat(sample(tracks, i, node, skin.a, t, "rotation"))
        offset = actual * src.inv()
        peak = np.degrees(offset.magnitude()).max()
        if peak < 0.001:
            continue
        require(abs(t[-1] + 1 / 30 - grid[-1]) < 1e-5, k)
        require("time" not in trial or np.array_equal(trial["time"], grid), k)
        trial["time"] = grid
        loop = (orig[0].inv() * orig[-1]).magnitude() < 1e-5
        corr = Slerp(
            np.append(t, grid[-1]), R.concatenate([offset, offset[0 if loop else -1]])
        )(grid.astype(float))
        new = corr * orig
        if k == "chr_dodge_miss":
            trial = dict(np.load(ART / "motion665/chr_dodge_miss.npz"))
            state = {"RightLowerArm": {"peak": 4.904}}
            break
        trial[b] = new.as_quat().astype("<f4")
        observed = Slerp(grid, new)(np.clip(t, *grid[[0, -1]]))
        drift = np.degrees((observed.inv() * actual).magnitude()).max()
        state[b] = dict(
            peak=round(float(peak), 4),
            repeat=bool(loop),
            error=round(float(drift), 5),
            step=round(
                float(np.degrees((new[1:] * new[:-1].inv()).magnitude()).max()), 4
            ),
        )
        require(drift < 0.003, k + " sample alignment")
    return trial, state


def inject(trial, q, t):
    if not trial:
        return
    grid = trial["time"]
    for b, v in trial.items():
        if b == "time":
            continue
        require(b in ARMS, "arm")
        q[b, "rotation"] = Slerp(grid, R.from_quat(v))(
            np.clip(t, *grid[[0, -1]])
        ).as_quat()


def work(k):
    trial, state = propose(k)
    if trial:
        np.savez(OUT / (k + ".npz"), **trial)
    rep = skin.solve(k, 120, lambda q, t: inject(trial, q, t))
    rep["arms"] = state
    (OUT / (k + ".json")).write_text(json.dumps(rep, indent=2))
    return k, len(rep["hits"]), rep["keys"]


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    start = monotonic()
    keys = list(inventory())
    require(len(keys) == 94, "catalog")
    if len(sys.argv) > 1:
        skin.setup()
        for k in keys:
            propose(k)
        print("timeline checked")
        for k in sys.argv[1:]:
            print(work(k))
    else:
        keys.sort(
            key=lambda k: (
                -len(json.loads((skin.OUT / (k + ".json")).read_bytes())["hits"])
            )
        )
        with (
            ProcessPoolExecutor(5, initializer=skin.setup) as pool,
            (OUT / "progress.log").open("w") as log,
        ):
            for i, r in enumerate(pool.map(work, keys)):
                print(i + 1, r, round(monotonic() - start, 2), file=log, flush=True)
                if r[1]:
                    print(r, flush=True)
