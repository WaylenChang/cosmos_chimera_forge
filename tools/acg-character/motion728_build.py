"""Validate spear switches on 723. Supply independent actor-space transition curves."""

import json
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from motion711_body import P, K, prop, guard, dash, norm, unit, dot, angle
import motion711_body as b
from motion434_screen import fk
from human_deformation import read

IDLE = "chr_wpn_spear_2h_idle"
BLOCK = guard.P
OUT = P / "motion728"
SRC = P / "astraArt18/fitting/motion723/amemori_sumiha.glb"
SIDES = ["Left", "Right"]


def setup():
    raw, doc, arr = read(SRC)
    meta = json.loads((SRC.parent / "723.json").read_bytes())
    assert sha256(raw).hexdigest() == meta["inputs"][SRC.name]
    _, ori, o = read(b.attacks.SRC / "amemori_sumiha.glb")
    _, inv, _ = b.rig(doc, arr)
    _, original, _ = b.rig(ori, o)
    assert all(np.allclose(inv[k], original[k]) for k in original)
    b.inv = inv
    b.B = {k: np.linalg.inv(m) for k, m in inv.items()}
    guard.evidence()
    keys = json.loads((P / "motion429/rig.json").read_bytes())["core"]
    return doc, arr, keys


def sample(ctx, k):
    doc, arr, keys = ctx
    clip = next(c for c in doc["animations"] if c["name"] == k)
    samplers = clip["samplers"]
    end = max(float(arr(s["input"]).max()) for s in samplers)
    t = np.linspace(0, end, round(end * 120) + 1)
    q = {"time": t}
    for ch in clip["channels"]:
        node = doc["nodes"][ch["target"]["node"]]["name"]
        path = ch["target"]["path"]
        if not (
            node in keys
            and path == "rotation"
            or node == "Hips"
            and path == "translation"
        ):
            continue
        s = samplers[ch["sampler"]]
        x = arr(s["input"]).ravel().astype(float)
        y = arr(s["output"])
        if path == "rotation":
            q[node] = Slerp(x, R.from_quat(y))(t.clip(x[0], x[-1])).as_quat()
        else:
            q["hip"] = np.stack([np.interp(t, x, v) for v in y.T], 1)
    if k in [IDLE, dash.DASH]:
        dash.study(k)
        file = P / "motion529" / (k + ".npz")
    elif k == BLOCK:
        file = P / "motion578/body" / (k + "_prop.npz")
    else:
        b.attacks.study(k)
        file = P / "motion516/source" / (k + "_prop.npz")
    raw = np.load(file)
    x = raw["time"]
    assert abs(t[-1] - x[-1]) < 1e-5
    q.update(
        origin=np.stack([np.interp(t, x, y) for y in raw["origin"].T], 1),
        rotation=Slerp(x, R.from_matrix(raw["rotation"]))(
            t.clip(x[0], x[-1])
        ).as_matrix(),
    )
    return q


def measured(q, w, d, side):
    s = 1 if side == "Left" else -1
    local, palm = prop.palm(s)
    local[1] = 0
    H = d[side + "Hand"][:, :3, :3]
    W = w[side + "Hand"][:, :3, 3]
    axis = q["rotation"][:, :, 1]
    p = W - H @ (palm.T @ local) - q["origin"]
    station = dot(p, axis)
    err = norm(p - station[:, None] * axis)
    return station, err, dot(H @ palm[1], axis)


def unify(ctx, q, k):
    m, _ = fk(*ctx[:2], q)
    out = q.copy()
    for side in SIDES:
        update = b.solve_arm("shared", side, m, q["origin"], q["rotation"])
        if k == IDLE:
            for v in update.values():
                for i in range(5):
                    mean = (v[i] + v[-1 - i] * np.sign(dot(v[i], v[-1 - i]))) / 2
                    v[i] = unit(mean)
                    v[-1 - i] = v[i]
        out.update(update)
    return out


def interp(x, y, s):
    return (1 - s[:, None]) * x + s[:, None] * y


def mixrot(x, y, s):
    return Slerp([0.0, 1.0], R.from_matrix(np.stack([x, y])))(s).as_matrix()


def minimal(a, b):
    return R.from_quat(np.column_stack([np.cross(a, b), 1 + dot(a, b)])).as_matrix()


def rotate(q, w, side, chain, matrices):
    prev = w[chain][:, :3, :3]
    for key, world in matrices:
        name = side + key
        q[name] = R.from_matrix(prev.transpose(0, 2, 1) @ world).as_quat()
        prev = world


def bend(A, W, E0, L1, L2):
    ray = unit(W - A)
    d = norm(W - A)
    if d.max() >= L1 + L2:
        raise ValueError(("reach", d.max(), L1 + L2))
    pole = unit(E0 - A - ray * dot(E0 - A, ray)[:, None])
    a = (d * d + L1 * L1 - L2 * L2) / (2 * d)
    return A + ray * a[:, None] + np.sqrt(L1 * L1 - a * a)[:, None] * pole


def bridge(ctx, x, y, n):
    t = np.arange(n + 1) / 120
    r = t / t[-1]
    s = r * r * (3 - 2 * r)
    q = {
        "time": t,
        "hip": interp(x["hip"], y["hip"], s),
        "origin": interp(x["origin"], y["origin"], s),
        "rotation": mixrot(x["rotation"], y["rotation"], s),
    }
    for k in ctx[2]:
        q[k] = Slerp([0.0, 1.0], R.from_quat([x[k], y[k]]))(s).as_quat()
    m, d = fk(*ctx[:2], q)
    for side, sign in [("Left", 1), ("Right", -1)]:

        def pt(k):
            return m[side + k][:, :3, 3]

        def rot(k):
            return m[side + k][:, :3, :3]

        def length(a, bone):
            return norm(b.B[side + a][:3, 3] - b.B[side + bone][:3, 3])

        # Two staggered low steps. Keep a foot grounded when the other has to shift.
        A, E0, F = map(pt, ("UpperLeg", "LowerLeg", "Foot"))
        if norm(F[-1] - F[0]) > 0.001:
            u = np.clip((r - (0.02 if sign == 1 else 0.52)) / 0.46, 0, 1)
            ease = u * u * (3 - 2 * u)
            ankle = interp(F[0], F[-1], ease)
            ankle[:, 1] += 0.012 * np.sin(u * np.pi) ** 2
            E = bend(
                A, ankle, E0, length("LowerLeg", "UpperLeg"), length("Foot", "LowerLeg")
            )
            upper = minimal(unit(E0 - A), unit(E - A)) @ rot("UpperLeg")
            lower = minimal(unit(F - E0), unit(ankle - E)) @ rot("LowerLeg")
            foot = mixrot(rot("Foot")[0], rot("Foot")[-1], ease)
            rotate(
                q,
                m,
                side,
                "Hips",
                [("UpperLeg", upper), ("LowerLeg", lower), ("Foot", foot)],
            )
        hand0 = d[side + "Hand"][:, :3, :3]
        M = q["rotation"]
        H = M @ mixrot(M[0].T @ hand0[0], M[-1].T @ hand0[-1], s)
        off, palm = prop.palm(sign)
        off[1] = 0
        station = 0.145 if sign == 1 else -0.201
        W = q["origin"] + M[:, :, 1] * station + H @ (palm.T @ off)
        A = pt("UpperArm")
        E = bend(
            A,
            W,
            pt("LowerArm"),
            length("LowerArm", "UpperArm"),
            length("Hand", "LowerArm"),
        )
        u, f = unit(E - A), unit(W - E)
        X = u * sign
        Y = unit(np.cross(f, X))
        upper = np.stack([X, Y, np.cross(X, Y)], 2)
        radial = unit(b.B[side + "Hand"][:3, 3] - b.B[side + "LowerArm"][:3, 3])
        lower = minimal(H @ radial, f) @ H
        rotate(
            q,
            m,
            side,
            side + "Shoulder",
            [
                (key, mat @ b.B[side + key][:3, :3])
                for key, mat in zip(["UpperArm", "LowerArm", "Hand"], [upper, lower, H])
            ],
        )
    for k in ctx[2]:
        assert min(abs(dot(q[k][0], x[k])), abs(dot(q[k][-1], y[k]))) > 0.99999, k
        q[k][0] = x[k]
        q[k][-1] = y[k]
        q[k][1:] *= np.cumprod(np.where(dot(q[k][1:], q[k][:-1]) < 0, -1, 1))[:, None]
    return q


def endpoint(q, i, shift=0):
    return {
        k: v[i] + (shift if k in ("hip", "origin") else 0)
        for k, v in q.items()
        if k != "time"
    }


def make(ctx, fix):
    for k in K:
        n = 52 if k == BLOCK else 16 if k == dash.DASH else 32
        for mode in ("in", "out"):
            A, B = (
                (endpoint(fix[IDLE], -1), endpoint(fix[k], 0))
                if mode == "in"
                else (
                    endpoint(fix[k], -1),
                    endpoint(fix[IDLE], 0, [0, 0, 0.82] if k == dash.DASH else 0),
                )
            )
            yield k + "_" + mode, bridge(ctx, A, B, n)


def distance(A, B):
    return float(np.degrees((R.from_matrix(A).inv() * R.from_matrix(B)).magnitude()))


TIP = float(prop.geometry()[0][:, 1].max())


def tip(q):
    return q["origin"] + q["rotation"][:, :, 1] * TIP


def record(ctx, q, active=True):
    m, d = fk(*ctx[:2], q)

    def diff(v):
        return norm(np.diff(v, axis=0))

    step = {
        k: float(
            np.degrees(
                (R.from_quat(q[k][1:]) * R.from_quat(q[k][:-1]).inv()).magnitude()
            ).max()
        )
        for k in ctx[2]
    }
    r = {
        "samples": len(q["time"]),
        "seconds": float(q["time"][-1]),
        "tip_peak_step_mm": float(1000 * diff(tip(q)).max()),
        "tip_peak_mps": float((diff(tip(q)) / np.diff(q["time"])).max()),
        "max_joint_step_deg": max(step.values()),
        "peak_joint": max(step, key=step.get),
    }
    for side, s in zip(SIDES, (1, -1)):
        st, e, h = measured(q, m, d, side)
        A, E, W = [m[side + n][:, :3, 3] for n in ("UpperArm", "LowerArm", "Hand")]
        u, f = unit(E - A), unit(W - E)
        thumb = d[side + "LowerArm"][:, :3, 2]
        plane = np.rad2deg(
            np.arctan2(
                dot(np.cross(-u, thumb), f), dot(-u, thumb) + dot(u, f) * dot(thumb, f)
            )
        )
        shift = 0.145 if s == 1 else -0.201
        wrist = angle(d[side + "Hand"][:, :3, 0] * s, f)
        r[side] = dict(
            station_mm=float(st.mean() * 1000),
            radial_mm=float(e.max() * 1000),
            axis_dot=[float(h.min()), float(h.max())],
            max_abs_roll_deg=float(abs(plane).max()),
            max_bend_deg=float(wrist.max()),
            palm_peak_deg=float(
                np.degrees(
                    (
                        R.from_matrix(d[side + "Hand"][1:, :3, :3])
                        * R.from_matrix(d[side + "Hand"][:-1, :3, :3]).inv()
                    ).magnitude()
                ).max()
            ),
        )
        if active:
            r[side]["shaft_error_mm"] = float(np.hypot(st - shift, e).max() * 1000)
            assert (
                np.max(abs(st - shift)) < 0.00005
                and e.max() < 0.00005
                and np.all(h * s < -0.9999)
            )
    return r


def baseline(ctx, old, fix):
    out = {}
    for name, src in (("723", old), ("728", fix)):
        clips = {k: record(ctx, q, name == "728") for k, q in src.items()}
        switch = {}
        for k in K:
            for mode in ("in", "out"):
                A, B = (
                    (endpoint(src[IDLE], -1), endpoint(src[k], 0))
                    if mode == "in"
                    else (
                        endpoint(src[k], -1),
                        endpoint(
                            src[IDLE], 0, [0.0, 0.0, 0.82] if k == dash.DASH else 0
                        ),
                    )
                )
                q = {key: np.stack([A[key], B[key]]) for key in A}
                q["time"] = np.array([0.0, 1 / 120])
                m, d = fk(*ctx[:2], q)
                info = {
                    "tip_gap_mm": float(norm(np.diff(tip(q), axis=0)[0]) * 1000),
                    "spear_frame_deg": distance(*q["rotation"]),
                }
                for side in SIDES:
                    st, e, h = measured(q, m, d, side)
                    info[side] = {
                        "palm_deg": distance(*d[side + "Hand"][:, :3, :3]),
                        "flip": bool(h[0] * h[1] < 0),
                        "station_jump_mm": float(abs(st[0] - st[1]) * 1000),
                    }
                switch[k + "_" + mode] = info
        out[name] = {"clips": clips, "direct": switch}
    return out


def main():
    ctx = setup()
    old = {k: sample(ctx, k) for k in [IDLE, *K]}
    fix = {k: unify(ctx, q, k) if k in [IDLE, BLOCK] else q for k, q in old.items()}
    for folder in ("body", "transitions"):
        (OUT / folder).mkdir(exist_ok=True, parents=True)
    evidence = baseline(ctx, old, fix)
    evidence["bridges"] = {}
    for k in [IDLE, BLOCK]:
        q = fix[k]
        values = {
            s + j: q[s + j] for s in SIDES for j in ("UpperArm", "LowerArm", "Hand")
        }
        np.savez(OUT / "body" / (k + ".npz"), time=q["time"], **values)
    for name, q in make(ctx, fix):
        r = record(ctx, q)
        evidence["bridges"][name] = r
        np.savez(OUT / "transitions" / (name + ".npz"), **q)
        print(
            name,
            round(evidence["723"]["direct"][name]["tip_gap_mm"], 1),
            round(evidence["723"]["direct"][name]["Left"]["palm_deg"], 2),
            r["peak_joint"],
            round(r["max_joint_step_deg"], 2),
            round(r["tip_peak_step_mm"], 2),
        )
    (OUT / "metrics.json").write_text(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
