"""Independent 428 sweep from two sets of Monster Hunter Now projections."""

from hashlib import sha256
import csv
import json
from unittest.mock import patch
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
from motion429_hands import BASE, SRC, MODEL, read
from motion746_firm import leverage
import motion610_body as b
import motion757_arm as arm
import motion757_prop as prop
import motion610_events as ev

K = "chr_atk_melee_sweep"
OUT = BASE / "motion783"
BODY = OUT / "body"
OLD = BASE / "motion757/body/events.json"
SOURCE = BASE / "motion610/landmarks.json"
CHAIN = BASE / "motion733/observations.csv"
REF = json.loads(OLD.read_bytes())[K]
TARGET = np.array(REF["contact"]["face_point_m"])
D = 0.28543


def evidence():
    src = json.loads(SOURCE.read_bytes())
    assert src["actor_sha256"] == MODEL
    ref = src["events"][K][0]
    rows = {
        int(r["frame"]): r
        for r in csv.DictReader(CHAIN.open(encoding="utf-8-sig"))
        if r["url"] == ref["url"]
    }
    assert all(r["clip"] == "chr_atk_axe_hammer_2h_sweep" for r in rows.values())
    arms = {}
    for t, row in rows.items():
        if not all(row["A_" + name] for name in ("shoulder", "elbow", "wrist")):
            continue
        a, e, w = [
            np.fromstring(row["A_" + name], sep="/")
            for name in ("shoulder", "elbow", "wrist")
        ]
        arms[t] = [
            (e - a)[1] / np.linalg.norm(e - a),
            (w - e)[0] / np.linalg.norm(w - e),
        ]
    tool = {}
    for o in ref["observations"]:
        p = o["points"]

        def v(name):
            return np.array(p[name]["xy"])

        x = v("tool_end") - v("pelvis")
        tool[o["frame"]] = x / np.linalg.norm(v("head") - v("pelvis"))
    assert tool[71][0] > 1 and tool[86][0] < 0
    return ref, arms, tool


def foot(f, s):
    def ease(a, b):
        t = np.clip((f - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    return ease(0, 6.7) - ease(22, 29) if s < 0 else ease(7, 13.5) - ease(15.8, 21.6)


def travel(k, f):
    return 0.5 * D * (foot(f, 1) + foot(f, -1))


def support(k, f, s, B, x, side):
    h = foot(f, s)
    local = x[(x[:, 1] < 0.068) & (s * x[:, 0] > 0)] - B[side + "Foot"][:3, 3]
    return np.stack(
        [
            0.153 * s + 0 * f,
            -local[:, 1].min() + 0.063 * np.sin(np.pi * h),
            0.062 * s + D * h,
        ],
        1,
    ), b.rot("y", s * 17 - 3 + 0 * f)


def plan(arms, tool, use=True):
    grid = [0, 4, 7, 10, 12, 14, 16, 18, 21, 24, 27, 29]
    src = [46, 52, 59, 65, 71, 75, 83, 86, 90, 98, 109, 46]
    # Weapon centroid, pre-roll orientation, trunk, hip height/depth/shift, head and scapula.
    data = np.array(
        [
            [-0.035, 1.031, 0.305, -64, -64, -3, -13, 9, 0.792, -0.026, 0.004, 2, 4],
            [-0.061, 1.033, 0.305, -75, -66, -6, -22, 9, 0.799, -0.028, 0.039, 3, 7],
            [-0.068, 1.096, 0.299, -85, -55, -5, -29, 6, 0.807, -0.036, -0.007, 1, 9],
            [-0.097, 1.088, 0.297, -94, -63, -4, -34, 8, 0.805, -0.027, -0.041, 0, 8],
            [-0.069, 1.082, 0.313, -80, -64, -3, -26, 11, 0.79, -0.009, -0.025, 0, 9],
            [0.061, 1.13, 0.366, -59, -65, -2, -9, 13, 0.784, 0.012, -0.013, 0, 10],
            [0.109, 1.115, 0.372, -33, -64, -6, 14, 13, 0.788, 0.015, 0.031, 0, 11],
            [0.132, 1.091, 0.348, -20, -60, -10, 24, 12, 0.789, 0.004, 0.051, 1, 9],
            [0.084, 1.042, 0.325, -31, -62, -7, 16, 11, 0.79, -0.012, 0.033, 1, 7],
            [0.012, 1.01, 0.304, -52, -69, -4, 4, 10, 0.786, -0.017, 0.023, 2, 5],
            [-0.024, 1.017, 0.303, -62, -68, -3, -8, 10, 0.784, -0.02, 0.019, 2, 4],
            [-0.035, 1.031, 0.305, -64, -64, -3, -13, 9, 0.792, -0.026, 0.004, 2, 4],
        ]
    )
    if use:
        for i, t in enumerate(src):
            reach, lift = tool[t]
            data[i, 0] -= 0.015 * reach
            data[i, 1] -= 0.052 * lift
            data[i, 6] -= 4 * reach
            data[i, 7] += 3 * lift
            # Apply arm cues only when an actual same-frame triplet exists.
            if t in arms:
                down, lateral = arms[t]
                data[i, 3] -= 7 * lateral
                data[i, 4] += 8 * (down - 0.7)
                data[i, 12] += 7 * (1 - down)
                data[i, 10] -= 0.013 * lateral
    f = np.arange(117) / 4
    X = CubicSpline(grid, data, bc_type="clamped")(f)
    X[:, 8] -= 0.044 * (foot(f, -1) - foot(f, 1)) ** 2
    return X


def run():
    BODY.mkdir(parents=True, exist_ok=True)
    ref, arms, tool = evidence()
    X = plan(arms, tool)
    out = dict(
        url=ref["url"],
        inputs=[sha256(path.read_bytes()).hexdigest() for path in (SOURCE, CHAIN, OLD)],
        normalized_arm=arms,
        normalized_tool={k: v.tolist() for k, v in tool.items()},
        influence=(X - plan(arms, tool, False)).tolist(),
        controls=X.tolist(),
    )
    (OUT / "design.json").write_text(json.dumps(out, indent=1))
    raw, d, a = read(SRC / "amemori_sumiha.glb")
    assert sha256(raw).hexdigest() == MODEL

    def save(path, **kw):
        if path.name == K + "_117.npz":
            store(path, **kw)

    store = np.savez
    arm.GOAL[K] = TARGET - [0, 0, 0.275]
    with (
        patch.multiple(
            b,
            OUT=BODY,
            CLIPS=(K,),
            study=lambda k: X,
            support=support,
            travel=travel,
            arms=arm.arms,
            prop=prop,
        ),
        patch.object(np, "savez", save),
    ):
        b.solve(d, a, leverage)
    q = dict(np.load(BODY / f"{K}_117.npz"))
    R = q["rotation"]
    p = q["origin"] + R @ prop.mark(K)
    v = (p[57] - p[55]) * 60
    print(
        "offset mm",
        (1000 * (p[56] - TARGET)).round(2),
        "velocity",
        v.round(2),
        "closing",
        v @ R[56, :, 2],
    )
    peak = {}
    for k, a in q.items():
        if a.shape == (117, 4):
            r = Rotation.from_quat(a)
            peak[k] = np.rad2deg((r[1:] * r[:-1].inv()).magnitude()).max()
    print(sorted(peak.items(), key=lambda s: -s[1])[:4])
    with patch.multiple(ev, OUT=BODY, CLIPS=(K,), prop=prop):
        result = ev.inspect(SOURCE)
    (OUT / "events.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    run()
