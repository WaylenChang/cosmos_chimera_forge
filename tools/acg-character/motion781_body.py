"""Reaping study from visible guide cues and a calibrated 428 bind. No curve imports."""

import csv
import json
from hashlib import sha256
import numpy as np
import torch as t
from scipy.interpolate import PchipInterpolator
from motion434_screen import fk
from motion712_melee import elbow_cost
import motion631_body as rig
import motion741_prop as prop

K = prop.REAP
BASE = rig.BASE
OUT = BASE / "motion781"


def obj(path):
    return json.loads((BASE / path).read_bytes())


def contact():
    return obj("motion631/body/events.json")[K]["contact"]


def observe():
    x = obj("motion620/landmarks.json")
    assert x["actor_sha256"] == rig.MODEL
    sources = {
        z["source"]: {
            i["frame"]: {n: np.asarray(u["xy"]) for n, u in i["points"].items()}
            for i in z["observations"]
        }
        for z in x["events"][K]
    }
    gen, nio = sources["normal"], sources["long"]
    poses = []
    with (BASE / "motion779/projection.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):

            def v(k):
                return np.array([int(r[k + "_" + j]) for j in "xy"])

            shaft = v("front_grip") - v("rear_grip")
            rec = dict(
                frame=int(r["frame"]),
                width=np.linalg.norm(shaft),
                lift=np.degrees(np.arctan2(-shaft[1], -shaft[0])),
            )
            if r["near_rear_elbow_x"]:
                a, e, w = [v("near_rear_" + n) for n in ("shoulder", "elbow", "cuff")]
                u = e - a
                b = w - e
                rec.update(
                    rear_turn=np.degrees(
                        np.arccos(u @ b / (np.linalg.norm(u) * np.linalg.norm(b)))
                    ),
                    raised_ratio=float(-u[1] / np.linalg.norm(u)),
                )
            poses.append(rec)

    def project(p):
        handle = p["grip_area"]
        tip = p["tool_end"]
        return dict(
            head_departure=float(p["head"][0] - p["pelvis"][0]),
            reach=float(handle[0] - p["pelvis"][0]),
            shaft_lift=np.degrees(
                np.arctan2(handle[1] - tip[1], abs(tip[0] - handle[0]))
            ),
        )

    entry = {j: project(gen[j]) for j in [111, 117, 123] if "tool_end" in gen[j]}
    drop = nio[120]["near_wrist"] - nio[116]["near_wrist"]
    torso = nio[116]["pelvis"][1] - nio[116]["upper_center"][1]
    return dict(
        grips=poses,
        entry=entry,
        drop_ratio=float(drop[1] / torso),
        head_turn=float(gen[123]["head"][0] - gen[117]["head"][0]),
    )


def plan(c):
    # From stance through lift, load, inside pull and guarded return. Yaw increases to actor left.
    lead = c["entry"][117]
    fan = c["entry"][123]["reach"] - lead["reach"]
    side = c["head_turn"] * 0.18
    drop = c["drop_ratio"] * 0.26
    # Tilt and axial height vary with the measured projected shaft slope.
    a, b, d, e = [r["lift"] for r in c["grips"]]
    ready = [0.117, 1.021, 0.32, -38, -62, 3, -9, 10, 0.808, 0.052, -0.012, 5, 4]
    key = {
        0: ready,
        3.25: [0.09, 1.07, 0.315, -46, -62, 1, -15, 7, 0.814, 0.041, -0.017, 2, 5],
        7: [0.044, 1.125, 0.327, -56, -55, -5, -20, 8, 0.792, 0.025, -0.038, 2, 9],
        10: [
            0.053,
            1.125 - drop,
            0.328,
            -62,
            -73,
            -6,
            -24,
            14,
            0.764,
            0.016,
            -0.049,
            4,
            5,
        ],
        12.5: [
            0.087,
            1.034 - drop,
            0.312,
            -63,
            -87 - 0.07 * abs(lead["shaft_lift"]),
            -5,
            -20 + side,
            21,
            0.730,
            0.041,
            -0.028,
            7,
            1,
        ],
        14: [
            0.111,
            0.88,
            0.318,
            -58,
            -90 + a * 0.57,
            -5,
            -19,
            26,
            0.702,
            0.080,
            -0.017,
            9,
            0,
        ],
        15.5: [
            0.154,
            0.818,
            0.356,
            -49,
            -90 + b * 0.65,
            -3,
            8,
            31,
            0.679,
            0.191,
            0.025,
            10,
            -3,
        ],
        17: [
            0.192,
            0.784,
            0.353,
            -31,
            -90 + 0.5 * d,
            -1,
            23,
            30,
            0.678,
            0.233,
            0.044,
            10,
            -3,
        ],
        18.5: [0.220, 0.834, 0.366, -10, -89 + e, 2, 30, 29, 0.699, 0.226, 0.06, 7, -2],
        21: [
            0.238,
            0.952,
            0.316,
            3 + 0.104 * fan,
            -75,
            5,
            42,
            18,
            0.764,
            0.115,
            0.055,
            4,
            2,
        ],
        24: [
            0.216,
            1.016,
            0.294,
            5 + 0.106 * fan,
            -67,
            7,
            39,
            14,
            0.785,
            0.094,
            0.047,
            4,
            2,
        ],
        28: [0.172, 1.088, 0.297, -2, -65, 4, 18, 12, 0.802, 0.076, 0.018, 4, 3],
        33: ready,
    }
    return key


def setup():
    raw, d, a = rig.read(rig.SRC / "amemori_sumiha.glb")
    assert sha256(raw).hexdigest() == rig.MODEL
    c = observe()
    controls = plan(c)
    rig.prop = prop
    rig.CLIPS = (K,)
    rig.KEY = {K: controls}
    rig.OUT = OUT / "body"
    rig.study = lambda key: PchipInterpolator(list(controls), list(controls.values()))(
        np.arange(133) / 4
    )
    rig.stride = lambda key, f, s: (f * 0 + (0.178 if s > 0 else 0.041), f * 0)
    return d, a, c, controls


def run():
    d, a, c, controls = setup()
    target = contact()
    # Project reference grips into a side-on sagittal guide. Pixel spans remain dimensionless.
    ref = c["grips"]
    theta = np.radians([v["lift"] for v in ref])
    pitch = PchipInterpolator([14, 15.5, 17, 18.5], theta)(
        np.clip(np.arange(133) / 4, 14, 18.5)
    )
    factor = np.array([v["width"] for v in ref])
    factor = factor / factor.max()
    span = np.interp(np.arange(133) / 4, [14, 15.5, 17, 18.5], factor)
    shape = np.mean([v["rear_turn"] for v in ref[:2]])
    raise_ratio = np.mean([v["raised_ratio"] for v in ref[:2]])

    def edge(o, M):
        point = o + M @ o.new_tensor(rig.rot("y", 90) @ target["local_m"])
        phase = t.arange(-68, 65, dtype=o.dtype)
        diff = (
            point
            - o.new_tensor(target["point_m"])
            - phase[:, None] / 120 * o.new_tensor(target["velocity_m_s"])
        )
        focus = t.exp(-(phase / 3.85).square())
        loss = (
            12600000 * diff[68].square().sum()
            + 320000 * (focus[:, None] * diff).square().sum()
        )
        guide = t.exp(-(((phase + 5) / 13) ** 2))
        err = M[:, :, 1][:, 1:] - o.new_tensor(
            np.stack([np.sin(pitch), 0.90 * span * np.cos(pitch)], axis=1)
        )
        loss += ((err * guide[:, None]) * 13).square().sum()
        loss += 98 * point.diff(n=2, dim=0).square().sum()
        return loss

    def arm(A, E, W, H, s):
        norm = t.nn.functional.normalize
        f = norm(W - E)
        u = norm(E - A)
        radial = norm(-u + f * (u * f).sum(1, keepdim=True))
        axis = H[:, :, 0] * (s * 0.99951) - H[:, :, 1] * 0.0313
        z = H[:, :, 2]
        thumb = z - (axis + f) * (z * f).sum(1, keepdim=True) / (
            1 + (axis * f).sum(1, keepdim=True)
        ).clamp_min(0.15)
        loss = (
            4 * elbow_cost(A, E, W, H, s)
            + 59000 * t.relu(0.09 - (thumb * radial).sum(1)).square().sum()
        )
        for v in (f, u, radial, thumb):
            loss += (
                4900
                * t.relu(t.linalg.vector_norm(v.diff(dim=0), dim=1) - 0.072)
                .square()
                .sum()
                + 310 * v.diff(n=2, dim=0).square().sum()
            )
        if s > 0:
            phase = t.arange(133, dtype=A.dtype) / 4
            weight = t.exp(-((phase - 15.3) / 3.8).square())
            high = A[:, 1] - E[:, 1]
            loss += 160000 * t.relu(0.029 - high).square().sum()
            loss += ((high - (0.11 - 0.11 * raise_ratio)) * weight * 116).square().sum()
            loss += (
                (((u * f).sum(1) - np.cos(np.radians(shape))) * weight * 6.3)
                .square()
                .sum()
            )
        return loss

    arm.iterations = 735
    arm.edge = edge
    OUT.mkdir(exist_ok=True)
    (OUT / "inputs.json").write_text(
        json.dumps(dict(references=c, design=controls, sha256=rig.MODEL), indent=1)
    )
    rig.solve(d, a, arm)
    q = dict(np.load(OUT / "body" / f"{K}_133.npz"))
    m, delta = fk(d, a, q)
    path = q["origin"] + q["rotation"] @ target["local_m"]
    stats = dict(
        hit=path[68].tolist(),
        velocity=((path[69] - path[67]) * 60).tolist(),
        miss_mm=1000 * np.linalg.norm(path[68] - target["point_m"]),
        step=max(
            float(
                np.degrees(
                    (rig.R.from_quat(v[1:]) * rig.R.from_quat(v[:-1]).inv())
                    .magnitude()
                    .max()
                )
            )
            for v in q.values()
            if v.shape == (133, 4)
        ),
    )
    for side, s in [("Right", -1), ("Left", 1)]:
        A, E, W = [m[side + n][:, :3, 3] for n in ["UpperArm", "LowerArm", "Hand"]]
        h = A[:, 1] - E[:, 1]
        f = rig.unit(W - E)
        u = rig.unit(E - A)
        flex = np.degrees(np.arccos((f * u).sum(1)))
        p, H = prop.palm(s)
        y = prop.seat(side)
        actual = W + delta[side + "Hand"][:, :3, :3] @ (H.T @ ([0, y, 0] - p))
        drift = np.linalg.norm(
            actual - q["origin"] - q["rotation"][:, :, 1] * y, axis=1
        )
        stats[side] = dict(
            elbow_below_m=h.min(),
            hit_elbow_m=h[68],
            flexion=flex[68],
            max_grip_mm=1000 * drift.max(),
        )
    print(stats)
    (OUT / "solve.json").write_text(json.dumps(stats, indent=2))


if __name__ == "__main__":
    run()
