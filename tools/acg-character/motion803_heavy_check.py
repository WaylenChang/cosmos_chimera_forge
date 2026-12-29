"""Bounded 803 bare-skin screen and heavy action checks."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import base64
import numpy as np
from motion803_heavy import (
    m,
    BASE as CONTROL,
    OUT,
    write,
    group,
    SIDES,
    BALANCE,
    REAR,
)
from motion797_stage import edit_track, read
from motion797_floor import fk as joints
from motion797_travel import tr, mv
from copy import deepcopy
from motion434_screen import fk, skin_mesh
from motion445_skin import test, classify
from motion742_check import linear
from motion732_skin import regions, hits
from motion431_legs import profile


def verify():
    rows = read(OUT / "trial.json")
    src = {r["clip"]: r for r in rows}
    prefix = "chr_atk_spear_2h_whirlwind"
    q = [
        dict(np.load(OUT / src[prefix + s]["file"]))
        for s in ("", "_start", "_loop", "_finish")
    ]
    full, start, loop, end = q
    for k, z in full.items():
        if k == "time":
            continue
        a = np.concatenate([start[k][:-1], loop[k][:-1], loop[k][:-1], end[k]])
        assert np.allclose(a, z, atol=1e-6) or (
            a.shape[-1] == 4 and np.allclose(np.abs((a * z).sum(1)), 1, atol=1e-6)
        ), k
        assert np.allclose(loop[k][0], loop[k][-1], atol=1e-6), k
    report = {}
    _, d, a = m.read(CONTROL / m.MODEL)
    b = profile(d, a)
    js = (CONTROL / "studio.js").read_text("utf8")
    names, x, _, _, f, j, w = skin_mesh(d, a)
    label = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    region = np.array([classify(s) for s in names])[j[np.arange(len(j)), w.argmax(1)]]
    trunk = f[(region[f] == "Trunk").any(1)]
    nondigit = f[
        (
            np.isin(region, ["LeftLeg", "RightLeg", "Trunk", "Head"])
            | np.char.endswith(label, "Arm")
        )[f].any(1)
    ]
    arm = {}
    for s, sign in [("Left", 1), ("Right", -1)]:
        k = s + "UpperArm"
        far = (label == k) & ((x[:, 0] - b[k][0, 3]) * sign > 0.063)
        arm[s] = f[far[f].all(1)]
    blocks, checks = regions(names, f, j, w, x)
    skin = linear(names, x, j, w)
    samples = {
        prefix: [0, 5, 9, 12, 14, 16, 18, 28, 82],
        "chr_adv_axe_hammer_2h_run": [0, 4, 8, 12, 16, 20],
        "chr_adv_sword_2h_run": [0, 4, 8, 12, 16, 20],
        "chr_adv_sword_2h_walk": [0, 5, 10, 15, 20, 25, 30, 35],
        "chr_adv_axe_2h_walk": [0, 6, 12, 18, 24, 30],
        "chr_adv_axe_hammer_2h_jump": [0, 15, 25, 35, 43, 52],
        "chr_atk_sword_2h_dash": [0, 7, 14, 19, 23, 32],
        "chr_atk_dash": [6, 15, 22, 28, 32, 39, 46, 54],
        "chr_atk_axe_hammer_2h_roll": [12, 24, 30, 36, 43, 46, 49, 52, 58, 64],
        "chr_atk_axe_hammer_2h_front": [0, 10, 19, 23, 28, 33, 35, 38, 43, 48, 53, 58],
        "chr_atk_axe_2h_sweep": [0, 10, 19, 23, 28, 33, 35, 38, 43, 48, 53, 58],
        "chr_atk_axe_hammer_2h_whirlwind": [
            0,
            12,
            19,
            25,
            32,
            54,
            128,
            138,
            146,
            150,
            155,
            160,
        ],
        "chr_atk_axe_hammer_2h_jump": [0, 12, 24, 32, 38, 43, 46, 50, 54, 58],
        "chr_def_axe_hammer_2h_guard": [0, 10, 16, 24, 36, 42],
        "chr_def_axe_hammer_2h_block": [0, 10, 12, 15, 18, 28],
        "chr_def_sword_2h_block": [0, 10, 12, 15, 18, 28],
        "chr_hit_sword_2h_front": [0, 8, 10, 13, 18, 26, 36],
        "chr_hit_axe_hammer_2h_front": [0, 8, 10, 13, 18, 26, 36],
    }
    props = {}
    for k, r in src.items():
        tag = r["camera"]
        if tag not in props:
            props[tag] = group(js, tag)[2]
        p = OUT / r["file"]
        assert m.digest(p) == r["source"]
        q = dict(np.load(p))
        track = edit_track(r, deepcopy(props[tag]["tracks"][r["template"]]), q, js)
        assert len(track["pose"]) in (len(q["time"]), 2 * len(q["time"]) - 1)
        if r["held"] in BALANCE and k.startswith("chr_atk_"):
            station = mv(
                tr(q["rotation"]), joints(q, b, "Right")["RightHand"][1] - q["origin"]
            )[:, 1]
            assert max(abs(station[np.array(r["events"]) * 4] - REAR)) < 0.001, k
            if not k.endswith(("_loop", "_finish")):
                assert abs(station[0] - BALANCE[r["held"]]) < 0.001
            if not k.endswith(("_loop", "_start")):
                assert abs(station[-1] - BALANCE[r["held"]]) < 0.001
    print(
        "Verified mounted samples", sum(4 * r["frames"] + 1 for r in rows), flush=True
    )
    for k, picks in samples.items():
        r = src[k]
        tag = r["camera"]
        if tag not in props:
            props[tag] = group(js, tag)[2]
        obj = props[tag]["parts"][r["held"]]
        v = np.frombuffer(base64.b64decode(obj["position"]), "<f4").reshape(-1, 3)
        tri = v[np.frombuffer(base64.b64decode(obj["index"]), "<u2").reshape(-1, 3)]
        q = dict(np.load(OUT / r["file"]))
        assert m.digest(OUT / r["file"]) == r["source"]
        _, D = fk(d, a, q)
        mats = (
            np.stack([D[b][np.array(picks) * 4, :3] for b in names], 1)
            .transpose(0, 1, 3, 2)
            .reshape(len(picks), -1, 3)
        )
        findings = {}
        for i, mat in zip(picks, mats):
            pts = skin @ mat
            row = {key: int(n) for key, n in hits(pts, blocks, checks).items()}
            for side in SIDES:
                n = test(pts[arm[side]], pts[trunk])
                if n:
                    row[side + " upper"] = int(n)
            local = (pts - q["origin"][4 * i]) @ q["rotation"][4 * i]
            candidates = nondigit
            for dim in (0, 2, 1):
                pos = local[:, dim][candidates]
                candidates = candidates[
                    (pos.min(1) <= v[:, dim].max()) & (pos.max(1) >= v[:, dim].min())
                ]
            if len(candidates):
                n = test(local[candidates], tri)
                if n:
                    row["tool"] = int(n)
            if row:
                findings[i] = row
        report[k] = dict(picks=picks, source=r["source"], issues=findings)
        print(k, findings, flush=True)
    write(OUT / "skin.json", report)


if __name__ == "__main__":
    verify()
