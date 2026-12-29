"""710. A conventional exterior cut and a reverse-grip comparison, both from 428 rest."""

from types import FunctionType
import json
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion430_free import axis_rotation
import motion578_body as ik
from motion578_body import SRC, h, S, read, profile, rot
from motion434_screen import fk

OUT = h.BASE / "motion710"


def evidence():
    study = json.loads((ik.OUT / "landmarks.json").read_bytes())
    seq = {
        r["frame"]: r["points"] for e in study["events"][S] for r in e["observations"]
    }
    assert seq[12189]["shield_center"][1] < seq[12189]["waist"][1]
    assert seq[12192]["blade_end"][0] < seq[12192]["sword_wrist"][0]
    assert seq[12195]["blade_end"][0] > seq[12195]["sword_wrist"][0]
    return {S: ik.evidence()[S]}


def support(clip, t, s):
    return (
        np.array([0.169 * s, 0.145, 0.105 * s - 0.018]),
        rot(10 if s > 0 else -27),
        True,
    )


def plan(clip, t, reverse):
    body = {
        0: [-0.006, 0.789, 0.013, -9, -18, 10, 1],
        4: [-0.025, 0.763, -0.012, -18, -34, 13, 2],
        7: [-0.038, 0.749, -0.011, -21, -39, 13, 3],
        10: [-0.044, 0.758, 0.01, -8, -13, 14, 5],
        12: [-0.047, 0.766, 0.032, 4, 12, 13, 6],
        15: [-0.047, 0.759, 0.043, 11, 25, 14, 6],
        18: [-0.04, 0.765, 0.033, 8, 16, 13, 5],
        21: [-0.016, 0.774, 0.024, 0, -6, 11, 2],
    }
    shield = {
        0: [28, -37, -20, 19, -6, 12, 17],
        4: [39, -35, -11, 21, -4, 11, 18],
        7: [42, -32, -8, 19, -2, 9, 14],
        10: [28, -36, -15, 18, -6, 10, 15],
        12: [17, -40, -20, 21, -8, 13, 15],
        15: [13, -42, -22, 20, -10, 13, 16],
        18: [16, -39, -21, 19, -9, 11, 16],
        21: [22, -36, -19, 18, -7, 11, 17],
    }
    normal = {
        0: [-85, -47, -16, -8, 12, 19, -3],
        4: [-95, -43, -22, 1, 14, 21, -5],
        7: [-98, -37, -26, 10, 20, 22, -5],
        9: [-97, -50, -4, -13, 34, 22, 6],
        10: [-97, -60, 16, -31, 49, 22, 13],
        11: [-76, -67, 37, -39, 54, 22, 19],
        12: [-65, -69, 56.5, -47, 62, 21, 22],
        13: [-60, -69, 69, -47, 66, 21, 22],
        15: [-59, -70, 73, -47, 67, 20, 21],
        18: [-64, -70, 62, -47, 63, 21, 22],
        20: [-92, -69, 25, -39, 63, 22, 19],
        22: [-91, -52, -3, -14, 26, 21, 3],
    }
    rev = {
        0: [-86, -34, -13, 12, 102, 13, -5],
        4: [-99, -22, -17, 19, 96, 16, -5],
        7: [-105, 1, -10, 34, 87, 20, -5],
        9: [-78, 31, 9, 37, 84, 24, -8],
        10: [-61, 41, 30, 33, 86, 26, -10],
        11: [-24, 41, 47, 36, 92, 26, -12],
        12: [-11, 43, 63, 34, 90, 25, -14],
        13: [-7, 44, 72, 34, 91, 24, -14],
        15: [-4, 43, 78, 32, 95, 22, -14],
        18: [-9, 43, 66, 34, 92, 24, -10],
        21: [-63, 32, 18, 34, 87, 22, -7],
    }
    if reverse:
        for k, v in body.items():
            v[0] += 0.029
            v[6] *= -0.35
            v[4] += 15 * np.clip((k - 7) / 5, 0, 1)
        for k, v in shield.items():
            v[3] -= 23
            v[2] -= 6
            v[1] -= 14
            v[0] += 21 + 27 * np.clip((k - 7) / 5, 0, 1)
    else:
        for k, v in body.items():
            w = {0: 0, 4: 0.05, 7: 0.16, 10: 0.74, 12: 1, 15: 1, 18: 0.9, 21: 0.59}[k]
            v[1] -= 0.046 * w
            v[3] += 6 * w
            v[4] += 11 * w
            v[6] -= 4 * w
        shield = {
            0: [38, -36, -1, 15, -14, 11, 24],
            4: [44, -32, 0, 20, -10, 11, 23],
            7: [46, -26, 3, 20, -10, 10, 18],
            9: [40, -18, 3, 24, -13, 14, 18],
            10: [36, -16, 5, 24, -16, 18, 18],
            11: [30, -14, 7, 25, -20, 22, 20],
            12: [31, -15, 8, 25, -22, 24, 20],
            13: [30, -15, 9, 24, -23, 24, 21],
            15: [28, -15, 10, 23, -25, 23, 23],
            18: [31, -16, 7, 23, -23, 20, 21],
            20: [33, -18, 4, 24, -20, 17, 22],
            21: [34, -21, 3, 22, -18, 15, 21],
            22: [32, -22, 2, 21, -17, 15, 23],
        }

    def interp(keys):
        keys[25] = keys[0]
        return PchipInterpolator(list(keys), list(keys.values()))(t)

    return np.column_stack(
        [interp(body), interp(shield), interp(rev if reverse else normal)]
    )


def shape(s, inv, reverse):
    palm, center, fingers, mount = ik.spec(s, inv)
    if s == "Right" and reverse:
        from motion430_fist import hand_pose

        fi = hand_pose(
            s,
            inv,
            {
                "Index": (35.25, 51, 47.5),
                "Middle": (36.8, 54, 50),
                "Ring": (35, 51, 47),
                "Little": (25.8, 51, 46),
            },
        )
        for key in fi:
            if "Little" in key or "Ring" in key:
                fingers[key] = fi[key]
        flip = np.diag([-1.0, -1.0, 1.0, 1.0])
        palm = flip[:3, :3] @ palm
        center = flip[:3, :3] @ center
        mount = mount @ flip
    return palm, center, fingers, mount


def call(fn, **config):
    return FunctionType(
        fn.__code__, dict(fn.__globals__, **config), fn.__name__, fn.__defaults__
    )


def reach(doc, arr, q):
    m, d = fk(doc, arr, q)
    keys = np.arange(len(q["time"])) / 4
    coeff = PchipInterpolator(
        [0, 4, 7, 9, 11, 12, 15, 18, 21, 25], [0, 0, 0, 4, 16, 24, 28, 23, 4, 0]
    )(keys)
    sh = "RightShoulder"
    up = "RightUpperArm"
    twist = R.from_euler("y", coeff[:, None], degrees=True)
    old = R.from_quat(q[sh])
    # The collar leads the cutting arm while the arm and blade directions remain in world space.
    q[sh] = (twist * old).as_quat().astype("<f4")
    q[up] = (old.inv() * twist.inv() * old * R.from_quat(q[up])).as_quat().astype("<f4")
    new, _ = fk(doc, arr, q)
    q["origin"] += new["RightHand"][:, :3, 3] - m["RightHand"][:, :3, 3]
    q["impact"] = q["origin"][48] + 0.862 * q["rotation"][48, :, 1]
    for step, n in [(1, 101), (4, 26)]:
        np.savez(
            OUT / "body" / (S + f"_{n}.npz"),
            **{k: v[::step] if len(v) == 101 else v for k, v in q.items()},
        )
    return q


def solve(doc, arr, rev):
    dest = OUT / ("reverse" if rev else "")
    call(
        ik.solve,
        OUT=dest,
        evidence=evidence,
        support=support,
        plan=lambda s, t: plan(s, t, rev),
        spec=lambda s, i: shape(s, i, rev),
    )(doc, arr, S)
    q = dict(np.load(dest / "body" / (S + "_101.npz")))
    return q if rev else reach(doc, arr, q)


def axes(bind, data, side):
    inv = {k: np.linalg.inv(v) for k, v in bind.items()}
    a, b, c = [side + x for x in ["UpperArm", "LowerArm", "Hand"]]

    def delta(p, k):
        return (
            R.from_matrix(bind[p][:3, :3])
            * R.from_quat(data[k])
            * R.from_matrix(inv[k][:3, :3])
        )

    def unit(x):
        return x / np.linalg.norm(x)

    u = unit(bind[b][:3, 3] - bind[a][:3, 3])
    f = unit(bind[c][:3, 3] - bind[b][:3, 3])
    arm = delta(a, b)
    w = delta(b, c)
    _, roll = axis_rotation(arm, f)
    bend, twist = axis_rotation(w, f)
    v = arm.apply(f)
    y = arm.apply([0, 0, 1])
    plane = np.arctan2(
        (np.cross(-u, y) * v).sum(1), y @ (-u) + (v @ u) * (v * y).sum(1)
    )
    return np.rad2deg(
        np.array([np.arccos((v @ u).clip(-1, 1)), roll, plane, bend.magnitude(), twist])
    ).T


def test():
    raw, doc, arr = read(SRC)
    assert sha256(raw).hexdigest() == h.MODEL
    bind = profile(doc, arr)
    import sys

    for rev in [False] if "--normal" in sys.argv else [False, True]:
        q = solve(doc, arr, rev)
        m, _ = fk(doc, arr, q)
        tip = q["origin"] + 0.862 * q["rotation"][:, :, 1]
        velocity = 60 * (tip[49] - tip[47])
        print(
            rev,
            "tip",
            tip[48].round(3),
            "edge",
            q["rotation"][48, :, 2].round(2),
            "velocity",
            velocity.round(2),
            "angle",
            round(ik.degrees(velocity, q["rotation"][48, :, 2]), 1),
        )
        for side in h.SIDES:
            a = axes(bind, q, side)
            print(side, a.min(0).round(1), a.max(0).round(1))
        for i in [0, 28, 40, 48, 52, 60]:
            print(
                i // 4,
                *[
                    (v[i] * 100).round().astype(int).tolist()
                    for v in [
                        m["RightHand"][:, :3, 3],
                        q["origin"],
                        q["left_origin"],
                        tip,
                    ]
                ],
            )


if __name__ == "__main__":
    test()
