"""An original, shouldered straight shot on the 428 bind, shaped by 603 outlines."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
from hashlib import sha256
import numpy as np
from scipy.interpolate import PchipInterpolator
from motion732_body import clone
import motion603_body as rig
import motion747_prop as prop
from motion747_prop import K

OUT = rig.BASE / "motion747"
N, SPAWN = 34, 16
# Independent stations. Anchor relative to right shoulder in mm, lateral aim,
# elevation, cant, trunk yaw / pitch, hips Y/Z/X in mm, gaze and shoulder rise.
READY = [-48, 99, 34, 6, -8, -4, -23, 6, 816, -4, -4, 1, 2]
# fmt: off
BEATS={
0:READY,
4:[-47,101,22,5,-6,-5,-25,8,804,-6,-11,0,4],
8:[-45,102,12,2,-2,-4,-29,10,786,-9,-16,-2,7],
12:[-43,102,8,1,0,-3,-28,11,774,-3,-12,-1,9],
14:[-43,102,7,0,0,-3,-27,12,771,1,-9,0,9],
16:[-43,102,5,0,0,-3,-26,12,768,4,-6,0,9],
17:[-45,103,0,0,1,-3,-27,12,768,2,-7,0,9],
19:[-48,103,-7,1,4,-5,-29,6,784,-14,-15,-3,11],
21:[-49,103,-9,2,5,-6,-30,4,789,-20,-18,-4,11],
23:[-47,103,-5,2,4,-5,-29,6,789,-17,-17,-3,10],
26:[-44,101,8,1,1,-4,-28,8,791,-6,-13,-1,8],
29:[-47,100,18,3,-3,-4,-25,7,802,-4,-9,0,5],
33:READY}
# fmt: on
def study(k):
    assert k == K
    raw = (rig.BASE / "motion603/landmarks.json").read_bytes()
    obs = json.loads(raw)
    source = next(
        branch for branch in obs["events"][rig.LINE] if branch["phase"] == "piercing"
    )
    assert obs["actor_sha256"] == rig.MODEL and source["grade"] == "B"
    records = []
    for r in source["observations"]:
        p = {name: entry["xy"] for name, entry in r["points"].items()}
        u = np.subtract(p["right_elbow"], p["right_shoulder"])
        top = (
            np.subtract(p["right_wrist"], p["right_elbow"])
            if "right_wrist" in p
            else None
        )
        records.append(
            dict(
                frame=r["frame"],
                points=p,
                upper_drop=float(u[1] / np.linalg.norm(u)),
                fore_lift=None if top is None else float(-top[1] / np.linalg.norm(top)),
            )
        )
    before, after, settle = [
        np.median([r["upper_drop"] for r in records if a <= r["frame"] <= b])
        for a, b in [(127, 136), (138, 148), (155, 160)]
    ]
    lift = np.median([r["fore_lift"] for r in records if 138 <= r["frame"] <= 148])
    assert before > after and settle > after and lift > 0
    keys = np.array(list(BEATS))
    design = np.array(list(BEATS.values()), float)
    # Account for rear-view foreshortening. A drop in the projected upper
    # segment and a lifted forearm inform the timing of the torso response.
    prep = (
        PchipInterpolator([0, 8, 14, 16, 19, 26, 33], [0, 0.45, 0.95, 1, 0.05, 0, 0])(
            keys
        )
        * before
    )
    rise = (
        PchipInterpolator(
            [0, 16, 17, 19, 21, 23, 26, 29, 33], [0, 0, 0.12, 0.76, 1, 0.69, 0.13, 0, 0]
        )(keys)
        * (before - after)
        * lift
    )
    recover = PchipInterpolator([0, 21, 26, 33], [0, 0, 1, 0])(keys) * settle
    design[:, 8] += -10 * prep + 8 * rise - 4 * recover
    design[:, 9] += 6 * prep - 9 * rise + 5 * recover
    design[:, 7] += 1.8 * prep - 3 * rise + 1.5 * recover
    design[:, 4] += 4.2 * rise
    design[:, 11] -= 2 * rise
    design[:, 12] += 2 * prep + 5 * rise
    design[:, [0, 1, 2, 8, 9, 10]] /= 1000
    evidence = dict(
        source=source["url"],
        page=source["page"],
        title=source["title"],
        limits=source["limit"],
        observed=records,
        pre_drop=before,
        response_drop=after,
        return_drop=settle,
        response_fore_lift=lift,
        keys=keys.tolist(),
        controls=design.tolist(),
        bind=rig.MODEL,
        hash=sha256(raw).hexdigest(),
    )
    (OUT / "evidence.json").write_text(json.dumps(evidence, indent=2))
    return PchipInterpolator(keys, design)(np.arange(4 * (N - 1) + 1) / 4)


def solve():
    raw, doc, arr = rig.read(rig.SRC / "amemori_sumiha.glb")
    assert sha256(raw).hexdigest() == rig.MODEL
    OUT.mkdir(exist_ok=True, parents=True)
    arms = clone(rig.arms, prop=prop)
    create = clone(rig.create, OUT=OUT / "body", study=study, arms=arms, prop=prop)
    clone(rig.solve, CLIPS=[K], create=create)(doc, arr)
    q = np.load(OUT / "body" / f"{K}_{4 * N - 3}.npz")
    i = SPAWN * 4
    tip = q["origin"][i] + q["rotation"][i] @ prop.MUZZLE
    direction = q["rotation"][i, :, 2]
    assert np.allclose(direction, [0, 0, 1], atol=1e-8)
    ev = dict(
        name=K,
        frames=N,
        mark="ev_spawn_fx",
        frame=SPAWN,
        muzzle=tip.tolist(),
        direction=direction.tolist(),
        preview_marker=(tip + direction * 3).tolist(),
        preview_only=True,
    )
    (OUT / "body/events.json").write_text(json.dumps(ev, indent=2))
    print(ev)


if __name__ == "__main__":
    solve()
