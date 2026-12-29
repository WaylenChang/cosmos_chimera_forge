"""Rest-space spear solve using 503 body observations, 428 proportions and 728 grips."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from hashlib import sha256
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R, Slerp
from motion512_body import (
    profile,
    rig,
    rot,
    mv,
    basis,
    continuous,
    prop,
    BASE,
    SRC,
    MODEL,
    FRONT,
    RANGED,
    SWEEP,
    study,
)
from motion524_body import IDLE, DASH, boot, travel, study as run
import motion728_build as br
from motion728_build import BLOCK, fk, guard, read
from motion740_arm import solve_arm, norm, unit

OUT = BASE / "motion740/E"
CLIPS = (FRONT, DASH, RANGED, SWEEP, IDLE, BLOCK)


def setup():
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    assert sha256(raw).hexdigest() == MODEL
    br.b.B = profile(doc, arr)
    return doc, arr, json.loads((BASE / "motion429/rig.json").read_bytes())["core"]


def evidence():
    obs = json.loads((BASE / "motion503/landmarks.json").read_bytes())
    traces = {}
    for k in CLIPS:
        points = []
        for event in obs["events"][k]:
            for f in event["observations"]:
                pts = {
                    j: m["xy"]
                    for j, m in f["points"].items()
                    if j
                    in (
                        "upper_center",
                        "right_elbow",
                        "right_wrist",
                        "near_elbow",
                        "grip_area",
                        "butt",
                        "tool_end",
                        "target",
                    )
                }
                points.append(dict(frame=f["frame"], phase=event["phase"], pts=pts))
        traces[k] = points

    def down(k, phase):
        rows = [
            f["pts"]
            for f in traces[k]
            if f["phase"] == phase and "right_elbow" in f["pts"]
        ]
        a = np.array([np.subtract(p["right_elbow"], p["upper_center"]) for p in rows])
        return float(np.median(np.arctan2(a[:, 1], np.abs(a[:, 0]))))

    drive = down(RANGED, "project")
    wait = down(IDLE, "wait")
    min_down = float(0.183 * np.sin(np.clip((drive + wait) * 0.5, 0.40, 0.65)))
    (OUT / "evidence.json").write_text(
        json.dumps(
            dict(
                traces=traces,
                project_deg=np.degrees(drive),
                wait_deg=np.degrees(wait),
                drop_m=min_down,
            ),
            indent=2,
        )
    )
    return min_down


def shaft(k, t):
    if k in (IDLE, DASH):
        file = BASE / "motion529" / (k + ".npz")
    elif k == BLOCK:
        file = BASE / "motion578/body" / (k + "_prop.npz")
    else:
        file = BASE / "motion516/source" / (k + "_prop.npz")
    with np.load(file) as f:
        x = f["time"]
        assert abs(t[-1] - x[-1]) < 1e-5
        return np.stack([np.interp(t, x, y) for y in f["origin"].T], 1), Slerp(
            x, R.from_matrix(f["rotation"])
        )(t.clip(*x[[0, -1]])).as_matrix()


def resolve(ctx, k, drop):
    doc, arr, keys = ctx
    B = br.b.B
    parents = {
        k: v["parent"]
        for k, v in json.loads((BASE / "motion429/rig.json").read_bytes())[
            "bones"
        ].items()
    }
    _, inv, _ = rig(doc, arr)
    if k == BLOCK:
        guard.evidence()
        X = guard.plan(k, np.arange(30))
    else:
        X = run(k) if k in (DASH, IDLE) else study(k)
    n = len(X)
    grid = np.arange(4 * n - 3) / 4
    N = len(grid)
    t = grid / 30

    def interp(x):
        return PchipInterpolator(np.arange(n), x)(grid)

    o, M = shaft(k, t)
    active = np.sin(np.pi * grid / (n - 1)) ** 2
    if k == BLOCK:
        x, y, z, hy, turn, lean, tilt = interp(X)[:, :7].T
        gaze = 6 + lean * 0.15
        rise = 5 + active * 5
        lean = lean - 3 * active
        y += 0.025 * active
        o[:, 1] -= 0.018 * active
    else:
        turn, lean, y, z, x, gaze, rise = interp(X)[:, 7:].T
        if k == DASH:
            z += interp(travel(k, n))
        # A lower driving elbow requires room outside the rib cage. Shift the
        # torso toward the guide, carrying shoulder and ribcage together.
        weight = 0.55 + 0.45 * active if k != IDLE else np.full(N, 0.55)
        x += (0.030 if k != SWEEP else 0.010) * weight
        turn += 4 * weight
        lean -= (6 if k not in (SWEEP, DASH) else 2) * weight
        if k == DASH:
            tilt_dash = np.exp(-(((grid - 12.5) / 3) ** 2))
            x += 0.002 * tilt_dash
            y += 0.007 * tilt_dash
        hy = turn * 0.50
        tilt = -x * 63 - 9 * weight
        if k not in (IDLE, DASH, SWEEP):
            y += 0.042 * active
        if k in (FRONT, DASH, SWEEP):
            a = br.TIP
            angle = {FRONT: 1.85, DASH: 1.45, SWEEP: 0.65}[k]
            new = (
                rot(
                    "x",
                    -angle
                    * weight
                    * (1 - np.exp(-(((grid - (14 if k == SWEEP else 12)) / 3) ** 2))),
                )
                @ M
            )
            o = o + a * (M[:, :, 1] - new[:, :, 1])
            M = new
        if k == RANGED:
            new = rot("x", -1.6 * weight * (1 - np.exp(-(((grid - 14) / 2) ** 2)))) @ M
            o = o + br.TIP * (M[:, :, 1] - new[:, :, 1])
            M = new
        gaze = gaze + ({FRONT: 8, DASH: 9, IDLE: 0, SWEEP: 9, RANGED: 0}[k]) * active
    eye = np.tile(np.eye(3), (N, 1, 1))
    pos = {"Hips": np.stack([x, y, z], 1)}
    G = {"Root": eye, "Hips": rot("y", hy)}

    def off(b):
        return B[b][:3, 3] - B[parents[b]][:3, 3]

    def loc(b):
        return pos[parents[b]] + mv(G[parents[b]], off(b))

    def put(b, r):
        pos[b] = loc(b)
        G[b] = r

    q = dict(time=t, hip=pos["Hips"], origin=o, rotation=M)
    for side, s in [("Left", 1), ("Right", -1)]:
        thigh, shin, ft, toe = [
            side + b for b in ("UpperLeg", "LowerLeg", "Foot", "Toes")
        ]
        if k in (DASH, IDLE):
            ankle, F = boot(doc, arr, B, k, side, s, n)
            ankle = interp(ankle)
            F = Slerp(np.arange(n), R.from_matrix(F))(grid).as_matrix()
        elif k == BLOCK:
            ankle, F, _ = guard.support(k, 0, s)
        else:
            ankle = np.array([0.157 * s, B[ft][1, 3] + 0.0018, 0.127 * s])
            F = rot("y", 18 * s - 7)
        hip = loc(thigh)
        ray = unit(ankle - hip)
        d = norm(ankle - hip)
        a, b = norm(off(shin)), norm(off(ft))
        assert d.max() < a + b, (k, side, d.max(), a + b)
        pole = rot("y", 17 * s - 6 + 0.20 * turn)[:, :, 2]
        bend = unit(pole - ray * (ray * pole).sum(1)[:, None])
        h = (d * d + a * a - b * b) / (2 * d)
        knee = hip + h[:, None] * ray + np.sqrt(a * a - h * h)[:, None] * bend
        ref = unit(off(ft) + off(shin))
        front = off(shin) - ref * (ref @ off(shin))
        put(thigh, basis(knee - hip, bend) @ basis(off(shin), front).T)
        put(shin, basis(ankle - knee, bend) @ basis(off(ft), front).T)
        put(ft, eye @ F)
        put(toe, eye @ F)
        for b, v in prop.shape(inv, side).items():
            q[b] = np.tile(v, (N, 1))
    for b, w in [("Spine", 0.31), ("Chest", 0.69), ("UpperChest", 1)]:
        put(
            b,
            rot("y", hy * (1 - w) + turn * w) @ rot("x", lean * w) @ rot("z", tilt * w),
        )
    put("Neck", rot("y", turn * 0.56) @ rot("x", 0.45 * lean + 0.5 * gaze))
    sight = {FRONT: 4, SWEEP: 10, RANGED: 10, DASH: 3, IDLE: -2.5, BLOCK: 0}[k]
    put("Head", rot("y", turn * 0.14 * (1 - active) + sight * active) @ rot("x", gaze))
    for side, s in [("Left", 1), ("Right", -1)]:
        sh = side + "Shoulder"
        put(
            sh,
            G["UpperChest"]
            @ rot("y", -s * (20 + 0.25 * rise))
            @ rot(
                "z",
                s
                * (
                    rise
                    - 2
                    + (
                        -14 * active
                        if s > 0 and k in (FRONT, RANGED)
                        else (
                            0
                            if s > 0 or k in (BLOCK, IDLE)
                            else (26 if k == DASH else 16) * weight
                        )
                    )
                ),
            ),
        )
        pos[side + "UpperArm"] = loc(side + "UpperArm")
    for b, mat in G.items():
        world = mat @ B[b][:3, :3]
        parent = parents[b]
        if parent:
            world = (G[parent] @ B[parent][:3, :3]).swapaxes(1, 2) @ world
        q[b] = continuous(R.from_matrix(world).as_quat())
    w = {}
    for side in ("Left", "Right"):
        for b in ("UpperArm", "Shoulder"):
            name = side + b
            w[name] = np.tile(np.eye(4), (N, 1, 1))
            w[name][:, :3, 3] = pos[name]
            if b == "Shoulder":
                w[name][:, :3, :3] = G[name] @ B[name][:3, :3]
        depth = drop if side == "Right" else 0.065
        if side == "Right":
            depth = {
                BLOCK: 0.048,
                SWEEP: 0.050,
                DASH: 0.054,
                RANGED: 0.063,
                FRONT: 0.068,
            }.get(k, drop)
        q.update(solve_arm(side, w, o, M, B, np.full(N, depth)))
    if k == IDLE:
        for b in keys:
            q[b][-1] = q[b][0]
    return q


def measure(ctx, k, q):
    r = br.record(ctx, q, False)
    m, d = fk(*ctx[:2], q)
    for s in ("Left", "Right"):
        A, E, W = [m[s + t][:, :3, 3] for t in ("UpperArm", "LowerArm", "Hand")]
        gap = (A - E)[:, 1] * 1000
        st, e, h = br.measured(q, m, d, s)
        g = np.hypot(st - (0.145 if s == "Left" else -0.201), e) * 1000
        r[s].update(
            min_drop_mm=float(gap.min()),
            min_key=float(gap.argmin() / 4),
            max_drop_mm=float(gap.max()),
            grip_mm=float(g.max()),
            S=A.tolist(),
            E=E.tolist(),
            W=W.tolist(),
        )
    r.update(axis=q["rotation"][:, :, 1].tolist(), tip=br.tip(q).tolist())
    print(
        k,
        "gap/grip/roll/wrist/step",
        *[
            np.round(
                [
                    r[s]["min_drop_mm"],
                    r[s]["grip_mm"],
                    r[s]["max_abs_roll_deg"],
                    r[s]["max_bend_deg"],
                ],
                2,
            )
            for s in ("Left", "Right")
        ],
        round(r["max_joint_step_deg"], 2),
        flush=True,
    )
    return r


def main():
    ctx = setup()
    for f in ("body", "transitions"):
        (OUT / f).mkdir(parents=True, exist_ok=True)
    drop = evidence()
    print("goal", drop, flush=True)
    result = {}
    clips = {}

    def save(folder, k, q):
        result[k] = measure(ctx, k, q)
        np.savez(OUT / folder / (k + ".npz"), **q)
        (OUT / "metrics.json").write_text(json.dumps(result, indent=1))

    for k in CLIPS:
        clips[k] = resolve(ctx, k, drop)
        save("body", k, clips[k])
    for name, q in br.make(ctx, clips):
        save("transitions", name, q)


if __name__ == "__main__":
    main()
