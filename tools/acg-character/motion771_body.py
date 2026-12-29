"""428 sword and shield, independent full-body solution from projected observations."""

import csv
import json
import hashlib
import numpy as np
import motion449_sword as r
from motion430_stage import continuous
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R

OUT = r.OUT.with_name("motion771")
k = r.FRONT


def cues():
    f = OUT / "observations.csv"
    with f.open(encoding="utf-8-sig") as stream:
        p = {
            (int(o["frame"]), o["joint"]): np.array([float(o[c]) for c in ("x", "y")])
            for o in csv.DictReader(stream)
            if int(o["votes"]) >= 3 and float(o["spread"]) <= 9
        }

    def delta(i, a, b):
        return p[i, "right_" + a] - p[i, "right_" + b]

    def span(i):
        return p[i, "right_ankle"][0] - p[i, "left_ankle"][0]

    scale = delta(13, "hip", "shoulder")[1]
    arm = delta(13, "elbow", "shoulder") / scale
    fore = delta(13, "wrist", "elbow") / scale
    rise = (delta(25, "hip", "shoulder")[1] - scale) / scale
    spread = (span(27) - span(13)) / scale
    dip = (p[28, "right_hip"][1] - p[25, "right_hip"][1]) / scale
    return dict(
        sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
        ready_arm=arm.tolist(),
        ready_forearm=fore.tolist(),
        extension=rise,
        step=spread,
        descent=dip,
        omitted="F25+ sword wrist unreliable/hidden. New 3D trajectory and follow-through in AGC +Z.",
        source_frames=[13, 25, 27, 28],
    )


def controls(c):
    ax, ay = c["ready_arm"]
    fx, fy = c["ready_forearm"]
    stride = min(1.15, c["step"] * 1.12)
    reach = c["extension"] * 0.074
    drop = c["descent"] * 0.20
    ready = [
        0,
        0.802,
        0,
        -6,
        -10,
        6,
        -2,
        0,
        0,
        0.155,
        -0.137,
        0.228,
        39,
        -9,
        -12 - 41 * ax,
        -50 - 36 * ay,
        10 - 35 * fx,
        6 - 47 * fy,
        10,
        22,
    ]
    # Contract: f10. The feet lock before applying torque, then recover in reverse order.
    poses = {
        0: ready,
        2: [
            -0.009,
            0.795,
            -0.012,
            -10,
            -19,
            4,
            1,
            0,
            0,
            0.132,
            -0.12,
            0.237,
            35,
            -9,
            -30,
            -54,
            0,
            32,
            9,
            18,
        ],
        5: [
            -0.021,
            0.811 + reach,
            -0.004,
            -13,
            -26,
            -3,
            5,
            0.41 * stride,
            0.029,
            0.173,
            -0.078,
            0.24,
            48,
            -11,
            -29,
            -16,
            -2,
            62,
            5,
            13,
        ],
        6.5: [
            -0.012,
            0.81 + reach,
            0.012,
            -9,
            -17,
            -3,
            4,
            0.86 * stride,
            0.015,
            0.209,
            -0.069,
            0.219,
            54,
            -12,
            -17,
            6,
            4,
            63,
            3,
            14,
        ],
        8: [
            0.002,
            0.802,
            0.038,
            -2,
            -2,
            5,
            0,
            stride,
            0,
            0.23,
            -0.084,
            0.2,
            61,
            -13,
            -6,
            -4,
            6,
            36,
            2,
            20,
        ],
        10: [
            0.023,
            0.797 - drop,
            0.066,
            8,
            17,
            14,
            -5,
            stride,
            0,
            0.22,
            -0.122,
            0.214,
            59,
            -12,
            6,
            -49,
            6,
            -29,
            0,
            31,
        ],
        12.5: [
            0.038,
            0.79 - drop,
            0.081,
            13,
            26,
            18,
            -7,
            stride,
            0,
            0.18,
            -0.145,
            0.239,
            49,
            -10,
            17,
            -76,
            14,
            -56,
            4,
            32,
        ],
        15: [
            0.021,
            0.782,
            0.058,
            8,
            16,
            15,
            -5,
            stride,
            0,
            0.153,
            -0.17,
            0.234,
            44,
            -9,
            8,
            -75,
            6,
            -43,
            13,
            31,
        ],
        18: [
            -0.002,
            0.797,
            0.013,
            -4,
            -4,
            9,
            -2,
            stride,
            0,
            0.122,
            -0.178,
            0.24,
            37,
            -7,
            -18,
            -72,
            -6,
            -4,
            19,
            25,
        ],
        20.5: [
            -0.011,
            0.81,
            -0.004,
            -9,
            -14,
            5,
            -1,
            0.39 * stride,
            0.023,
            0.13,
            -0.152,
            0.236,
            37,
            -8,
            -25,
            -67,
            0,
            13,
            14,
            22,
        ],
        23: ready,
    }
    return PchipInterpolator(list(poses), list(poses.values()))(np.arange(93) / 4)


def main():
    raw, d, a = r.read(r.SOURCE)
    r.require(hashlib.sha256(raw).hexdigest() == r.h.MODEL, "428")
    _, inv, _ = r.h.rig(d, a)
    bind = {b: np.linalg.inv(m) for b, m in inv.items()}
    profile = json.loads((OUT.parent / "motion429/rig.json").read_bytes())
    parent = {b: v["parent"] for b, v in profile["bones"].items()}
    for b in profile["core"]:
        r.require(
            np.linalg.norm(bind[b][:3, 3] - profile["bones"][b]["origin_m"]) < 1e-6, b
        )
    hands = {s: r.grip(s, inv) for s in r.h.SIDES}
    for s in hands:
        hand = r.hand_pose(s, inv, thumb=r.THUMB)
        for link in r.h.LINKS:
            b = s + "Thumb" + link
            hands[s][2][b] = hand[b]
    c = cues()
    qs = controls(c)
    pos, q, tools, stats = zip(*(r.frame(row, bind, parent, hands) for row in qs))
    data = dict(time=np.arange(93, dtype="<f4") / 120, hip=qs[:, :3].astype("<f4"))
    steps = {}
    for b in profile["core"]:
        v = continuous(np.array([x[b] for x in q], dtype="<f4"))
        data[b] = v
        u = R.from_quat(v)
        steps[b] = float(np.rad2deg((u[:-1].inv() * u[1:]).magnitude()).max())
    report = dict(cues=c, peak=sorted(steps.items(), key=lambda t: -t[1])[:5])
    for s, prefix in (("Right", ""), ("Left", "left_")):
        m = np.stack([x[s] for x in tools])
        data[prefix + "rotation"] = m[:, :3, :3]
        data[prefix + "origin"] = m[:, :3, 3]
        report[s] = {}
        for b in ["knee", "elbow", "wrist", "twist"]:
            y = [x[s][b] for x in stats]
            report[s][b] = [min(y), max(y)]
    edge = data["rotation"][:, :, 0]
    contact = data["origin"] + 0.62 * data["rotation"][:, :, 1]
    v = (contact[41] - contact[39]) * 60
    report.update(
        contact_m=contact[40].tolist(),
        edge_dot=float(edge[40] @ r.unit(v)),
        velocity=v.tolist(),
    )
    print(json.dumps(report))
    (OUT / "body").mkdir(exist_ok=True)
    for n, stride in [(93, 1), (24, 4)]:
        np.savez_compressed(
            OUT / f"body/{k}_{n}.npz", **{b: x[::stride] for b, x in data.items()}
        )
    (OUT / "solve.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
