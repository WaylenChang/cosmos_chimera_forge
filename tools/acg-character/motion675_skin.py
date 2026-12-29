"""Measure separated limb pairs on the body deformed from actual GLB joint channels."""

import csv
import json
import sys
from hashlib import sha256
from time import monotonic
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from human_deformation import read
from motion670_parity import sample, channels, skeleton, require
from motion668_review import PACK, ART
from motion666_roll import h, order_all
from motion445_skin import test, classify, skin_mesh, deform_blocks

OUT = PACK / "crossings"


def setup():
    global d, a, clips, doc, order, inv, surface
    raw, d, a = read(PACK / "Amemori-428-motions.glb")
    meta = json.loads((PACK / "manifest.json").read_bytes())
    require(sha256(raw).hexdigest() == meta["sha256"], "pack")
    clips = {c["name"]: c for c in d["animations"]}
    raw, doc, arr = read(
        ART / f"astraArt18/fitting/motion{meta['stage']}/amemori_sumiha.glb"
    )
    require(sha256(raw).hexdigest() == meta["source"], "rig")
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    names, x, _, _, f, j, w = skin_mesh(doc, arr)
    lab = np.array([classify(k) for k in names])[j[np.arange(len(j)), w.argmax(1)]]
    groups = ["Left", "Right", "Head", "Trunk", "LeftLeg", "RightLeg"]
    regions = {k: f[(lab[f] == k).any(1)] for k in groups}
    checks = [(s, k) for s in groups[:2] for k in groups[2:]] + [("Left", "Right")]
    chunks = {}
    for k, tri in regions.items():
        idx = np.arange(len(tri))
        # Recursively group nearby triangles for conservative block rejection.
        centres = x[tri].mean(1)
        for _ in range(8):
            new = []
            for r in np.array_split(idx, 2**_):
                axis = np.ptp(centres[r], axis=0).argmax()
                new.extend(r[np.argsort(centres[r, axis])])
            idx = np.array(new)
        chunks[k] = np.pad(
            tri[idx], ((0, (-len(idx)) % 256), (0, 0)), mode="edge"
        ).reshape(256, -1, 3)
    surface = names, x, j, w, chunks, checks


def hits(v, chunks, checks):
    bounds = {}
    for k, tri in chunks.items():
        z = v[tri].reshape(len(tri), -1, 3)
        bounds[k] = (z.min(1), z.max(1))
    out = {}
    for left, r in checks:
        lo, hi = bounds[left]
        a, b = bounds[r]
        ii = np.flatnonzero(((hi >= a.min(0)) & (lo <= b.max(0))).all(1))
        if not len(ii):
            continue
        jj = np.flatnonzero(((b >= lo[ii].min(0)) & (a <= hi[ii].max(0))).all(1))
        if not len(jj):
            continue
        m = ((hi[ii, None] >= a[jj]) & (lo[ii, None] <= b[jj])).all(2)
        if m.any():
            pair = [
                v[chunks[k][z].reshape(-1, 3)]
                for k, z in [(left, ii[m.any(1)]), (r, jj[m.any(0)])]
            ]
            cnt = test(*pair)
            if cnt:
                out[left + "-" + r] = cnt
    return out


def solve(k, rate=30, patch=None):
    nodes, slot = skeleton(d)
    tracks = channels(clips[k], slot)
    end = max(a(s["input"]).max() for s in tracks.values())
    t = np.linspace(0, end, round(end * rate) + 1)
    q = {(nodes[i]["name"], p): sample(tracks, i, nodes[i], a, t, p) for i, p in tracks}
    if patch:
        patch(q, t)
    world = h.pose(doc["nodes"], order, q, len(t))
    names, x, j, w, chunks, checks = surface
    mats = np.stack([world[n] @ inv[n] for n in names], axis=1)[:, :, :3, :]
    contacts = {}
    for i, m in enumerate(mats):
        z = hits(deform_blocks(m, j, w, x), chunks, checks)
        if z:
            contacts[i] = z
    return dict(clip=k, keys=len(t), rate=rate, hits=contacts)


def scan(k):
    path = OUT / (k + ".json")
    r = solve(k)
    path.write_text(json.dumps(r, indent=2))
    return k, len(r["hits"]), r["keys"]


if __name__ == "__main__":
    start = monotonic()
    OUT.mkdir(exist_ok=True)
    if len(sys.argv) > 1:
        setup()
        for k in sys.argv[1:]:
            print(scan(k), monotonic() - start)
    else:
        with (PACK / "room-deltas.csv").open() as f:
            keys = [r["clip"] for r in csv.DictReader(f) if r["mode"] == "bare"]
        require(len(keys) == 94, "inventory")
        with (
            ProcessPoolExecutor(4, initializer=setup) as pool,
            (OUT / "progress.log").open("w") as log,
        ):
            for i, r in enumerate(pool.map(scan, keys)):
                print(i + 1, r, round(monotonic() - start, 2), file=log, flush=True)
                if r[1]:
                    print(r, flush=True)
