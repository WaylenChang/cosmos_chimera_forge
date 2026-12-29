"""Standing-block cut. Sparse observed events to recipient-space, closed-chain IK."""

import csv
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
import torch as T
import motion430_axe as grip
import motion431_legs as legs
import motion430_stage as base
from motion429_rig import require
from human_deformation import read

HERE = Path(__file__).resolve().parent
OUT = base.OUT.with_name("motion431") / "chop"
S = ["Left", "Right"]


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def rot(a):
    return R.from_matrix(a)


def curve(d):
    return PchipInterpolator(list(d), list(d.values()))(np.arange(684, 717))


def plan():
    with (base.OUT / "video/stroke.csv").open() as f:
        rows = list(csv.DictReader(f))
    require([int(r["frame"]) for r in rows] == list(range(684, 717)), "event window")
    lean = gaussian_filter1d(
        [float(r["trunk_left_of_vertical_deg"]) for r in rows], 1.1
    )
    lean = (lean - lean[0]) * 0.55 - 2
    lean -= np.linspace(0, 1, len(lean)) * (lean[-1] - lean[0])
    # Camera depth and occluded joints are intentionally redesigned. Use observed
    # rise and projected shaft rotation to place the crest and the power stroke.
    a = curve(
        {
            684: [-19, -6, 0, -0.18, 0.27, 50, -4],
            689: [-35, -9, -0.05, -0.19, 0.27, 32, -15],
            696: [-68, -16, -0.105, -0.04, 0.24, -12, -25],
            700: [-67, -14, -0.075, 0.058, 0.235, -38, -19],
            702: [-48, -10, -0.045, 0.082, 0.265, -40, -13],
            704: [-23, -7, -0.025, 0.044, 0.30, -12, -7],
            705: [-10, -4, -0.01, -0.03, 0.355, 12, -3],
            707: [4, 1, 0.003, -0.128, 0.38, 53, 1],
            708: [4, 1, 0.003, -0.128, 0.38, 53, 1],
            712: [-3, -1, 0.004, -0.14, 0.35, 54, 0],
            716: [-19, -6, 0, -0.18, 0.27, 50, -4],
        }
    )
    for j, row in enumerate(rows):
        if 696 <= j + 684 <= 714 and row["grip_y"]:
            a[j, 3] = 0.74 * a[j, 3] + 0.26 * (
                (float(row["hip_y"]) - float(row["grip_y"])) * 0.00245 - 0.27
            )
            if 702 <= 684 + j <= 708:
                pitch = float(row["shaft_from_right_ccw_deg"]) - 90
                a[j, 5] = 0.76 * a[j, 5] + 0.24 * pitch
    return a, lean


def fit(gripdata, A, anchor, rotation, chest, head, clearance=None):
    T.set_num_threads(1)

    def t(x):
        return T.as_tensor(x, dtype=T.float64)

    def norm(x):
        return T.linalg.vector_norm(x, dim=-1, keepdim=True)

    def vec(x):
        return x / (norm(x) + 1e-12)

    def apply(r, x):
        return (r @ x[..., None]).squeeze(-1)

    def smooth(x):
        return 2 * x - x.roll(1, 0) - x.roll(-1, 0)

    def sq(x):
        return x.square().sum()

    aims = t(anchor[:-1])
    tools = t(rotation[:-1])
    shoulders = t(A[:-1])
    poles = t(
        np.stack([chest.apply([s * 0.68, -1, -0.23]) for s in (1, -1)], axis=1)[:-1]
    )
    offset = t(np.array([gripdata[k]["wrist"] - [0, 0.1675, 0] for k in S]))
    eye = t(head[:-1])
    edge = t(gripdata["edge"] - [0, 0.1675, 0])
    # Position, orientation correction, and independent elbow swivel.
    p = T.zeros((32, 8), dtype=T.float64, requires_grad=True)
    opt = T.optim.LBFGS(
        [p], lr=1, max_iter=210, line_search_fn="strong_wolfe", tolerance_change=1e-8
    )

    def closure(out=False):
        opt.zero_grad()
        center = aims + p[:, :3] * 0.035
        x, y, z = (p[:, 3:6] * 0.125).unbind(1)
        o = x * 0
        one = o + 1
        r = T.stack([one, -z, y, z, one, -x, -y, x, one], 1).reshape(-1, 3, 3)
        # Orthonormalize the small tool correction without a singular exponential.
        u = vec(r[:, :, 0])
        v = vec(T.linalg.cross(u, r[:, :, 1]))
        r = T.stack([u, T.linalg.cross(v, u), v], 2) @ tools
        wrists = center[:, None, :] + apply(r[:, None], offset)
        d = wrists - shoulders
        dist = norm(d)
        axis = vec(d)
        tangent = vec(T.linalg.cross(axis, poles))
        normal = T.linalg.cross(tangent, axis)
        ang = p[:, 6:, None] * 0.36
        pole = normal * T.cos(ang) + tangent * T.sin(ang)
        a = 0.184
        b = np.hypot(0.188, 0.006)
        h = (a * a - b * b + dist**2) / (2 * dist)
        elbows = (
            shoulders + h * axis + pole * T.sqrt((a * a - h * h).clamp(min=0.00012))
        )
        fore = vec(wrists - elbows)
        # Radial deviation is more restricted than flexion. Bind thumb is +Z.
        local = fore @ r
        aim = apply(r, edge) + center
        if out:
            return center, r, elbows, wrists, aim, dist, local
        cost = sq(p[:, :3]) + sq(p[:, 3:6]) + 0.32 * sq(p[:, 6:])
        cost += sq((dist - 0.365).relu() / 0.001) + sq((0.205 - dist).relu() / 0.005)
        cost += (
            sq(local[:, :, 0] / 0.39)
            + sq(local[:, :, 1] / 0.28)
            + sq((1 - local[:, :, 2]) / 0.22)
        )
        cost += sq((local[:, :, 1].abs() - 0.42).relu() / 0.03) + sq(
            (local[:, :, 0].abs() - 0.60).relu() / 0.074
        )
        hinge = vec(T.linalg.cross(fore, elbows - shoulders))
        axis2 = vec(T.linalg.cross(fore, hinge))
        cost += sq((hinge - hinge.roll(1, 0)) / 0.22) + sq(smooth(hinge) / 0.14)
        cost += sq(((r[:, None, :, 1] * axis2).sum(2).neg() + 0.21).relu() / 0.048)
        cost += sq((0.17 - norm(elbows[:, 0] - elbows[:, 1])).relu() / 0.01)
        cost += sq(
            (0.145 - norm(elbows - t(A[:-1].mean(1)[:, None, :] - [0, 0.17, 0]))).relu()
            / 0.008
        )
        cost += (
            sq(smooth(elbows) / 0.019)
            + sq(smooth(center) / 0.017)
            + sq(smooth(r) / 0.25)
        )
        cost += sq((aim[23] - aim[24]) / 0.003) + sq(aim[23, 0] / 0.028)
        for y in (0, 0.14, 0.34, 0.53):
            pos = center + r[:, :, 1] * y
            cost += sq((0.185 - norm(pos - eye)).relu() / 0.009)
        if clearance is not None:
            # Keep the finite shaft outside the crown and ribbon volume at every station.
            d = eye - center
            along = (d * r[:, :, 1]).sum(1).clamp(-0.1675, 0.699)
            near = center + r[:, :, 1] * along[:, None]
            cost += sq((clearance - norm(near - eye)).relu() / 0.003)
        cost.backward()
        return cost

    opt.step(closure)

    def array(a):
        b = a.detach().numpy()
        return np.concatenate([b, b[:1]])

    return [array(b) for b in closure(True)]


def solve(doc, arr, *, output=OUT, clearance=None):
    rig = json.loads((base.prev.OUT / "rig.json").read_bytes())
    bones = rig["bones"]
    G = grip.solve(doc, arr)
    B = {k: np.array(v["bind_local"]) for k, v in bones.items()}
    bind = {}
    for k in rig["core"]:
        bind[k] = bind.get(bones[k]["parent"], np.eye(4)) @ B[k]
    W = legs.solve(doc, arr)
    xyz = {k: v[:, :3, 3] for k, v in W.items()}
    delta = {k: rot(v[:, :3, :3]) * rot(bind[k][:3, :3]).inv() for k, v in W.items()}
    delta["Root"] = R.identity(33)
    xyz["Root"] = np.zeros((33, 3))
    a, lean = plan()

    def setbone(k, q):
        parent = bones[k]["parent"]
        delta[k] = q
        xyz[k] = xyz[parent] + delta[parent].apply(bind[k][:3, 3] - bind[parent][:3, 3])

    def yxz(y, x, z):
        return R.from_euler(
            "YXZ", np.stack(np.broadcast_arrays(y, x, z), axis=1), degrees=True
        )

    chest = yxz(a[:, 0], lean, a[:, 1] * 0.46)
    hips = delta["Hips"]
    for k, w in [("Spine", 0.36), ("Chest", 0.72), ("UpperChest", 1)]:
        setbone(k, hips * R.from_rotvec((hips.inv() * chest).as_rotvec() * w))
    for k, w in [("Neck", 0.58), ("Head", 0.14)]:
        setbone(k, yxz(a[:, 0] * w, 5 + lean * 0.25, a[:, 1] * 0.12))
    for side, s in zip(S, [1, -1]):
        setbone(
            side + "Shoulder",
            chest * yxz(s * -17, lean * 0, s * (5 + np.maximum(0, a[:, 3] * 75))),
        )
        setbone(side + "UpperArm", chest)
    shoulders = np.stack([xyz[k + "UpperArm"] for k in S], axis=1)
    anchor = shoulders.mean(1) + chest.apply(a[:, 2:5])
    tool = chest * yxz(a[:, 6], a[:, 5], a[:, 6] * 0.47)
    from functools import partial

    fit_block = partial(fit, clearance=clearance)
    center, r, elbows, wrists, edge, dist, local = fit_block(
        G, shoulders, anchor, tool.as_matrix(), chest, xyz["Head"] + [0, 0.075, 0]
    )
    print("Edge load, impact, exit", edge[[16, 23, 32]].round(3))
    print(
        "Max reach",
        dist.max(),
        "max deviation",
        np.degrees(np.arcsin(np.abs(local[:, :, :2]).max(0))).round(1),
    )
    require(dist.max() < 0.371, "unreachable")
    report = {}
    for j, (side, s) in enumerate(zip(S, [1, -1])):
        upper, lower, hand = [side + k for k in ["UpperArm", "LowerArm", "Hand"]]
        U = unit(elbows[:, j] - xyz[upper])
        F = unit(wrists[:, j] - elbows[:, j])
        X = s * U
        Y = unit(np.cross(F, X))
        Z = np.cross(X, Y)
        delta[upper] = rot(np.stack([X, Y, Z], axis=2))
        palm = rot(r @ G[side]["rotation"]) * rot(bind[hand][:3, :3]).inv()
        neutral = unit(bind[hand][:3, 3] - bind[lower][:3, 3])
        v = palm.apply(neutral)
        cross = np.cross(v, F)
        align = R.from_quat(np.column_stack((cross, 1 + (v * F).sum(1))))
        setbone(lower, align * palm)
        setbone(hand, palm)
        error = np.linalg.norm(xyz[hand] - wrists[:, j], axis=1)
        require(error.max() < 2e-6, "wrist drift")
        twist = np.degrees(
            np.arctan2(
                (delta[lower].apply([0, 0, 1]) * Y).sum(1),
                (delta[lower].apply([0, 0, 1]) * np.cross(F, Y) * s).sum(1),
            )
        )
        report[side] = dict(
            max_drift_mm=float(error.max() * 1000),
            wrist_deg=np.degrees(align.magnitude()).round(2).tolist(),
            elbow_deg=np.degrees(np.arccos((-U * F).sum(1).clip(-1, 1)))
            .round(2)
            .tolist(),
            twist_deg=twist.round(2).tolist(),
        )
        print(
            side,
            "max wrist",
            max(report[side]["wrist_deg"]),
            "elbow",
            min(report[side]["elbow_deg"]),
            max(report[side]["elbow_deg"]),
        )
    q = {}
    for k in rig["core"]:
        par = bones[k]["parent"]
        if k not in delta:
            q[k] = np.tile(
                G["Left" if k.startswith("Left") else "Right"]["fingers"][k], (33, 1)
            )
            continue
        w = delta[k] * rot(bind[k][:3, :3])
        parent = delta[par] * rot(bind[par][:3, :3]) if par else R.identity()
        vals = base.continuous((parent.inv() * w).as_quat())
        q[k] = vals
        require(abs(vals[0] @ vals[-1]) > 1 - 1e-6, k + " seam")
        steps = np.degrees((rot_from(vals[1:]) * rot_from(vals[:-1]).inv()).magnitude())
        if steps.max() > 28:
            print(k, round(steps.max(), 1), int(684 + steps.argmax()))
    output.mkdir(exist_ok=True, parents=True)
    (output / "kinematics.json").write_text(
        json.dumps(
            dict(
                sides=report,
                edge=edge.tolist(),
                center=center.tolist(),
                axes=r.tolist(),
                body={k: v.tolist() for k, v in xyz.items()},
            ),
            indent=1,
        )
    )
    track = (
        np.arange(33, dtype="<f4") / 30,
        xyz["Hips"].astype("<f4"),
        {k: v.astype("<f4") for k, v in q.items()},
    )
    np.savez(output / "sample.npz", t=track[0], xyz=track[1], **track[2])
    return track, edge[23].tolist()


rot_from = R.from_quat
if __name__ == "__main__":
    _, doc, arr = read(base.STAGE / base.MODEL)
    solve(doc, arr)
