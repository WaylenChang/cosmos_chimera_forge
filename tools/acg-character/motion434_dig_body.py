"""Original digging cycle on 428 bind lengths from filtered 434 observations.
Hands are solved against one rigid tool. The output is never a donor pose.
"""

import csv
import json
import numpy as np
import torch as t
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
import motion434_legs as legs
import motion431_legs as bind_data
import motion434_spade as spade
import motion430_stage as base
from motion429_rig import require
from human_deformation import read

OUT = base.OUT.with_name("motion434") / "body"
NAME = "chr_gather_dig"
SIDES = ("Left", "Right")


def observations(frames):
    with (OUT.parent / "stroke.csv").open(encoding="utf8") as f:
        rows = [r for r in csv.DictReader(f) if r["phase"]]
    require(
        len(rows) == 18 and rows[3]["phase"] == "step on blade", "wrong observation"
    )
    source = [int(r["frame"]) for r in rows]

    def cue(v):
        return PchipInterpolator(source, v)(frames)

    slope = cue([float(r["shaft_from_down_toward_left_deg"]) for r in rows])
    # Trunk readings during occlusion and leg overlap were excluded by the review.
    lean = np.array(
        [21, 37, 38, 36, 48, 62, 70, 75, 71, 59, 39, 28, 26, 42, 50, 48, 43, 32], float
    )
    for j, r in enumerate(rows):
        if not r["excluded"] and r["trunk_left_of_vertical_deg"]:
            lean[j] = 0.7 * lean[j] + 0.3 * float(r["trunk_left_of_vertical_deg"])
    pitch = slope * 0.82 + cue(
        [0, -2, -5, -9, -16, -11, -9, -6, -5, -5, -2, 2, 4, 7, 8, 8, 4, 1]
    )
    yaw = cue([0, 0, 0, 0, 0, 0, 0, -4, -5, 0, 5, 12, 24, 31, 36, 36, 32, 25])
    roll = cue([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 14, 52, 78, 59, 11])
    # Penetration and withdrawal share a single planted edge, then a separate pile.
    position = np.column_stack(
        [
            cue(v)
            for v in [
                [
                    -0.105,
                    -0.105,
                    -0.105,
                    -0.105,
                    -0.105,
                    -0.08,
                    -0.065,
                    -0.04,
                    -0.01,
                    0.042,
                    0.155,
                    0.29,
                    0.55,
                    0.72,
                    0.82,
                    0.83,
                    0.76,
                    0.62,
                ],
                [
                    0.16,
                    0,
                    0,
                    -0.014,
                    -0.044,
                    -0.077,
                    -0.083,
                    -0.076,
                    -0.047,
                    0.09,
                    0.22,
                    0.28,
                    0.29,
                    0.25,
                    0.20,
                    0.16,
                    0.18,
                    0.23,
                ],
                [
                    0.6,
                    0.486,
                    0.486,
                    0.486,
                    0.486,
                    0.63,
                    0.78,
                    0.94,
                    1.03,
                    1.16,
                    1.26,
                    1.28,
                    1.23,
                    1.22,
                    1.13,
                    1.12,
                    1.14,
                    1.12,
                ],
            ]
        ]
    )
    tool = R.from_euler("YXY", np.stack([yaw, -pitch, roll], 1), degrees=True)
    return cue(lean), yaw, tool, position


def optimize(frames, bind, lower, obs, grips, warm=None, contact=False):
    t.set_num_threads(1)

    def T(x):
        return t.as_tensor(x, dtype=t.float64)

    def norm(x):
        return t.linalg.vector_norm(x, dim=-1, keepdim=True)

    def unit(x):
        return x / (norm(x) + 1e-10)

    def mv(r, x):
        return (r @ x[..., None]).squeeze(-1)

    def sq(x):
        return x.square().sum()

    def accel(x):
        return x[2:] + x[:-2] - 2 * x[1:-1]

    def rotate(i, a):
        c, s = a.cos(), a.sin()
        z = c * 0
        o = z + 1
        cols = [
            [o, z, z, z, c, -s, z, s, c],
            [c, z, s, z, o, z, -s, z, c],
            [c, -s, z, s, c, z, z, z, o],
        ]
        return t.stack(cols[i], 1).reshape(-1, 3, 3)

    n = len(frames)
    radians = np.pi / 180
    lean, yaw, tool, edge = obs
    ref = T(tool.as_matrix())
    point = T(edge)
    hip = T(lower["Hips"][:, :3, 3])
    Rhip = T(lower["Hips"][:, :3, :3] @ bind["Hips"][:3, :3].T)
    parents = json.loads((base.prev.OUT / "rig.json").read_bytes())["bones"]
    offsets = {
        k: T(bind[k][:3, 3] - bind[b["parent"]][:3, 3])
        for k, b in parents.items()
        if k in bind and b["parent"] in bind
    }
    planted = T(np.clip(np.minimum((frames - 380) / 20, (475 - frames) / 15), 0, 1))
    # Thorax, shaft correction, elbow poles, grip rotations, and vertical reach.
    x = t.zeros((n, 14), dtype=t.float64, requires_grad=True)
    solver = t.optim.LBFGS(
        [x],
        max_iter=380 if contact else 765,
        history_size=22,
        line_search_fn="strong_wolfe",
    )
    with t.no_grad():
        x[:, 0] = 1.32
        x[:, 1] = 0.7
        x[:, 2] = 0.94
        x[:, 8] = 0.05
        x[:, 9] = 0.15
        x[:, 10] = T(
            np.interp(
                frames,
                [380, 455, 504, 552, 630, 700, 720],
                [-1.6, -1.5, 0.9, 1.7, 1.2, 1.0, 0.85],
            )
        )
        x[:, 11] = 0.09
        x[:, 12] = 1.3
        x[:, 13] = T(
            np.interp(
                frames,
                [380, 458, 575, 640, 680, 720],
                [-1.2, -1.2, -0.65, -0.6, -0.8, -0.4],
            )
        )
    if warm is not None:
        with t.no_grad():
            x.copy_(warm)
    samples = T(np.linspace(0, 1, 11)[None, :, None])
    legs = []
    for side in SIDES:
        knee = T(lower[side + "LowerLeg"][:, :3, 3])
        thigh = T(lower[side + "UpperLeg"][:, :3, 3])
        shin = T(lower[side + "Foot"][:, :3, 3])
        legs.extend(
            [
                (
                    thigh[:, None, :] + samples * (knee - thigh)[:, None, :],
                    0.087 - 0.031 * samples,
                ),
                (
                    knee[:, None, :] + samples * (shin - knee)[:, None, :],
                    0.055 - 0.014 * samples,
                ),
            ]
        )

    def closure(output=False):
        solver.zero_grad()
        p = x[:, :3]
        tilt = T(lean) * radians + 0.27 * x[:, 0]
        spin = T(yaw) * radians + 0.25 * x[:, 1] - 0.17
        bank = x[:, 2] * 0.28
        pos = {"Hips": hip}
        D = {"Hips": Rhip}

        def put(k, d):
            parent = parents[k]["parent"]
            pos[k] = pos[parent] + mv(D[parent], offsets[k])
            D[k] = d

        for k, w in [("Spine", 0.70), ("Chest", 0.92), ("UpperChest", 1)]:
            put(k, rotate(1, spin * w) @ rotate(0, tilt * w) @ rotate(2, bank * w))
        chest = D["UpperChest"]
        put("Neck", rotate(1, spin * 0.83) @ rotate(0, tilt * 0.8))
        put("Head", rotate(1, spin * 0.66) @ rotate(0, tilt * 0.57 + 0.15))
        free = 1 - planted
        tip = point + x[:, 3:6] * (0.09 * free[:, None])
        blade = (
            rotate(1, x[:, 6] * 0.18 * free)
            @ ref
            @ rotate(0, x[:, 7] * 0.19 * free)
            @ rotate(1, x[:, 13] * 0.49)
        )
        cost = (
            sq(p)
            + 0.42 * sq(x[:, 3:8])
            + 0.18 * sq(x[:, 8:])
            + 16 * sq(accel(x))
            + 4 * sq(x[1:] - x[:-1])
        )
        cost += sq((bank.abs() - 0.53).relu() / 0.045)
        cost += sq((x[:, 13].abs() - 1.35).relu() / 0.08)
        cost += sq((x[:, 10].abs() - 2.45).relu() / 0.1)
        cost += sq((tilt - 1.36).relu() / 0.07)
        arms = []
        for i, (side, s) in enumerate(zip(SIDES, [1, -1])):
            shoulder, upper, fore, hand = [
                side + k for k in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
            ]
            put(shoulder, chest @ rotate(1, tilt * 0 - s * 0.21))
            put(upper, chest)
            A = pos[upper]
            if i == 0:
                Q = rotate(0, 0.82 + 1.7 * (x[:, 10] * 0.44).tanh())
                station = T([0, spade.BAR, 0])
                slide = 0.0
            else:
                Q = rotate(1, 0.86 + x[:, 11] * 0.70)
                station = T([0, 0.717, 0])
                slide = 0.071 * x[:, 12].tanh()[:, None] * T([0, 1, 0])
            palm = blade @ Q
            W = (
                tip
                + mv(blade, station + slide)
                + mv(palm, T(grips[side]["wrist"]) - station)
            )
            axis = unit(W - A)
            dist = norm(W - A)
            pole = mv(rotate(1, spin), T([s * 0.94, -0.77, -0.25]))
            tan = unit(t.linalg.cross(axis, pole))
            phi = x[:, 8 + i, None] * 0.54
            P = t.linalg.cross(tan, axis) * phi.cos() + tan * phi.sin()
            a, b = map(float, [norm(offsets[fore]), norm(offsets[hand])])
            h = (dist**2 + a * a - b * b) / (2 * dist)
            E = A + h * axis + (a * a - h * h).clamp(min=0.00015).sqrt() * P
            u = unit(E - A)
            f = unit(W - E)
            X = s * u
            Y = unit(t.linalg.cross(f, X))
            Z = t.linalg.cross(X, Y)
            D[upper] = t.stack([X, Y, Z], 2)
            delta = palm @ T(grips[side]["rotation"] @ bind[hand][:3, :3].T)
            dst = mv(delta, unit(offsets[hand]))
            r = t.linalg.cross(dst, f)
            z = r[:, 0] * 0
            j, k, last = r.unbind(1)
            K = t.stack([z, -last, k, last, z, -j, -k, j, z], 1).reshape(-1, 3, 3)
            align = (
                T(np.eye(3))
                + K
                + K @ K / (1 + (dst * f).sum(1)).clamp(min=1e-8)[:, None, None]
            )
            put(fore, align @ delta)
            put(hand, delta)
            radial = (delta[:, :, 2] * f).sum(1)
            thumb = align @ delta
            dev = (thumb[:, :, 2] * t.linalg.cross(f, Y) * s).sum(1)
            cost += sq((dist - 0.361).relu() / 0.0007) + sq(
                (0.188 - dist).relu() / 0.001
            )
            cost += (
                sq((f - dst) / 0.24)
                + sq(radial / 0.26)
                + sq((radial.abs() - 0.38).relu() / 0.019)
            )
            cost += sq(((f * dst).sum(1).neg() + 0.82).relu() / 0.018) + sq(
                (0.2 - dev).relu() / 0.07
            )
            cost += (
                sq(accel(E) / 0.008)
                + sq(accel(Y) / 0.048)
                + sq((Y[1:] - Y[:-1]) / 0.12)
            )
            cost += sq((0.15 - norm(E - pos["Chest"])).relu() / 0.013)
            for rot in [D[upper], D[fore], D[hand]]:
                cost += sq((rot[1:] - rot[:-1]) / 0.13) + sq(accel(rot) / 0.048)
            cost += sq((0.169 - norm(E - pos["UpperChest"])).relu() / 0.004) + sq(
                (0.19 - norm(E - pos["Chest"])).relu() / 0.005
            )
            cost += sq((0.215 - norm(W - pos["Head"])).relu() / 0.005)
            cost += sq((0.113 - norm(0.5 * (W + E) - pos["Chest"])).relu() / 0.004)
            for key, radius in [
                ("Head", 0.174),
                ("Neck", 0.114),
                ("UpperChest", 0.115),
                ("Chest", 0.142),
                ("RightLowerLeg", 0.151),
            ]:
                c = pos[key] if key in pos else T(lower[key][:, :3, 3])
                if key == "Head":
                    c = c + T([0, 0.056, 0])
                q = E + f * ((c - E) * f).sum(1).clamp(0.0, 0.192)[:, None]
                cost += sq((radius - norm(q - c)).relu() / 0.005)
            fwd = rotate(1, spin)[:, :, 2]
            cost += sq(
                (0.067 - ((W - pos["UpperChest"]) * chest[:, :, 2]).sum(1)).relu()
                / 0.003
            )
            cost += sq(
                (-0.048 - ((E - pos["UpperChest"]) * chest[:, :, 2]).sum(1)).relu()
                / 0.006
            )
            cost += sq((0.095 - ((W - pos["Chest"]) * fwd).sum(1)).relu() / 0.004)
            cost += sq((0.02 - ((E - pos["Chest"]) * fwd).sum(1)).relu() / 0.009)
            cost += sq(
                (0.09 - ((E - pos["UpperChest"]) * chest[:, :, 0]).sum(1) * s).relu()
                / 0.024
            )
            arms.append((W, E, dist, radial, dst, f))
        cost += sq(
            (
                0.105
                - (
                    (tip + blade[:, :, 1] * 1.03 - pos["UpperChest"]) * chest[:, :, 2]
                ).sum(1)
            ).relu()
            / 0.005
        )
        cost += sq(
            (0.15 - ((tip + blade[:, :, 1] * 1.03 - pos["Chest"]) * fwd).sum(1)).relu()
            / 0.003
        )
        cost += sq(
            (arms[0][0][55:100, 1] - pos["UpperChest"][55:100, 1] + 0.025).relu()
            / 0.004
        )
        if contact:
            for limb, radius in legs:
                axis = blade[:, :, 1]
                delta = limb - tip[:, None]
                dist = (delta * axis[:, None, :]).sum(2).clamp(0.235, 1.04)
                sep = norm(delta - axis[:, None] * dist[:, :, None])
                cost += sq((radius + 0.030 - sep).relu() / 0.004)
                for W, E, _, _, _, f in arms:
                    D0 = limb - E[:, None]
                    station = (D0 * f[:, None, :]).sum(2).clamp(0, 0.199)
                    gap = norm(D0 - f[:, None, :] * station[:, :, None])
                    cost += sq((radius + 0.048 - gap).relu() / 0.004)
                    cost += sq(
                        (radius + 0.083 - norm(limb - W[:, None])).relu() / 0.006
                    )
        cost += sq((0.228 - norm(arms[0][1] - arms[1][1])).relu() / 0.011)
        for k, height, radius in [
            ("Head", 0.058, 0.266),
            ("Neck", 0, 0.182),
            ("UpperChest", 0, 0.18),
            ("Chest", 0, 0.147),
            ("Hips", 0, 0.14),
        ]:
            center = pos[k] + T([0, height, 0])
            proj = ((center - tip) * blade[:, :, 1]).sum(1).clamp(0.08, 1.04)
            cost += sq(
                (radius - norm(center - tip - blade[:, :, 1] * proj[:, None])).relu()
                / 0.009
            )
        cost += sq((tip[40:81, 1] - 0.018).relu() / 0.007) + sq(
            (T(obs[3][40:81, 2]) - 0.125 - tip[40:81, 2]).relu() / 0.009
        )
        cost += sq(accel(tip) / 0.009) + sq(accel(blade) / 0.05)
        if output:
            return pos, D, tip, blade, arms
        cost.backward()
        return cost

    solver.step(closure)
    with t.no_grad():
        pos, D, tip, blade, arms = closure(True)
    for i, (W, E, dist, radial, dst, f) in enumerate(arms):
        print(
            i,
            "reach",
            round(dist.max().item(), 4),
            "peak",
            int(frames[dist.argmax()]),
            "wrist",
            np.round(
                np.degrees(t.acos((dst * f).sum(1).clamp(-1, 1)).numpy()).max(), 2
            ),
            "radial",
            np.round(np.degrees(t.asin(radial.abs().max()).item()), 2),
            "drift",
            round(norm(pos[SIDES[i] + "Hand"] - W).max().item(), 6),
            int(frames[radial.abs().argmax()]),
        )

    return (
        {k: v.numpy() for k, v in pos.items()},
        {k: v.numpy() for k, v in D.items()},
        tip.numpy(),
        blade.numpy(),
        x.detach(),
    )


def solve(doc, arr):
    frames = np.arange(380, 721, 2)
    obs = observations(frames)
    step = obs[3] + (obs[2] * R.from_euler("y", -38, degrees=True)).apply(
        [-0.06, 0.233, -0.005]
    )
    lower = legs.solve(doc, arr, frames, step)
    bind = bind_data.profile(doc, arr)
    G = spade.solve(doc, arr, "press")
    pos, D, tip, blade, warm = optimize(frames, bind, lower, obs, G)
    step = tip + blade @ np.array([-0.06, 0.233, -0.005])
    lower = legs.solve(doc, arr, frames, step)
    pos, D, tip, blade, _ = optimize(frames, bind, lower, obs, G, warm, True)
    step = tip + blade @ np.array([-0.06, 0.233, -0.005])
    lower = legs.solve(doc, arr, frames, step)
    for k, v in lower.items():
        pos[k] = v[:, :3, 3]
        D[k] = v[:, :3, :3] @ bind[k][:3, :3].T
    D["Root"] = np.tile(np.eye(3), (len(frames), 1, 1))
    rig = json.loads((base.prev.OUT / "rig.json").read_bytes())
    q = {}
    for k in rig["core"]:
        if k not in D:
            q[k] = np.tile(
                G["Left" if k.startswith("Left") else "Right"]["fingers"][k],
                (len(frames), 1),
            )
        else:
            p = rig["bones"][k]["parent"]
            parent = D[p] @ bind[p][:3, :3] if p else D[k]
            q[k] = base.continuous(
                R.from_matrix(
                    parent.transpose(0, 2, 1) @ D[k] @ bind[k][:3, :3]
                ).as_quat()
            )
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez(
        OUT / "pose.npz",
        time=np.arange(len(frames)) / 30,
        hip=pos["Hips"],
        edge=tip,
        rotation=blade,
        **q,
    )
    np.savez(OUT / "centres.npz", **pos)
    return {
        NAME: (
            np.arange(len(frames), dtype="<f4") / 30,
            pos["Hips"].astype("<f4"),
            {k: v.astype("<f4") for k, v in q.items()},
        )
    }


if __name__ == "__main__":
    _, d, a = read(base.STAGE / base.MODEL)
    solve(d, a)
