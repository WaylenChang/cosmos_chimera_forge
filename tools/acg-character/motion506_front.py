"""506. Overhead hammer against a forward target using 428 rest offsets."""

import json
from hashlib import sha256
import numpy as np
import torch as t
from scipy.spatial.transform import Rotation as R

from motion429_hands import BASE, SRC, MODEL
from human_deformation import read, unit
from motion431_legs import profile, rotate, frame, check
from motion443_body import continuous
import motion493_prop as prop

OUT = BASE / "motion506/body"
SIDES = ("Left", "Right")
F = prop.F


def plan():
    from scipy.interpolate import PchipInterpolator

    sample = json.loads((BASE / "motion486/slam.json").read_bytes())
    check(sample["clip"] == prop.CLIP, "Wrong film")
    mapping = {43: 4, 47: 6, 52: 9, 57: 11, 61: 14, 65: 16, 67: 19, 70: 23}
    pts = [sample["samples"][str(k)] for k in mapping]
    # Read the observed vertical compression and projected head direction.
    fall = np.array([p["pelvis"][1] for p in pts], float)
    fall = (fall - fall.min()) / np.ptp(fall)
    pitch = [
        np.degrees(np.arctan2(*(np.array(p["tool_end"]) - p["grip_area"]) * [1, -1]))
        if "tool_end" in p
        else 80
        for p in pts
    ]
    # Impact is obscured. A near-forward shaft puts the striking face downward.
    pitch = np.clip(pitch, -95, 80)
    keys = [0, *mapping.values(), 26, 30, 33]

    def track(row):
        return PchipInterpolator(keys, row)(F)

    y = track([0.803, *(0.846 - 0.139 * fall), 0.798, 0.801, 0.803])
    lift = track([0, 5, 15, 27, 21, 7, 0, 0, 0, 0, 0, 0])
    turn = track([-10, -15, -18, -19, -15, -4, 6, 5, 0, -6, -10, -10])
    x = track(
        [-0.012, 0.011, 0.03, 0.045, 0.04, 0.025, 0.025, 0.024, 0.01, 0, -0.01, -0.012]
    )
    z = track(
        [
            -0.008,
            0.004,
            0.032,
            0.039,
            0.045,
            0.055,
            0.043,
            0.033,
            0.023,
            0.004,
            -0.006,
            -0.008,
        ]
    )
    lean = track([9, 0, -7, -10, -5, 9, 25, 24, 14, 11, 9, 9])
    spin = track([-16, -20, -23, -25, -20, -5, 12, 10, 1, -6, -14, -16])
    data = np.column_stack([x, y, z, turn, lean, spin, lift])
    pitch = track([21, *pitch, 2, 16, 21])
    cx = track(
        [
            -0.08,
            -0.088,
            -0.061,
            -0.037,
            -0.005,
            0.00,
            0.0,
            0.012,
            0.036,
            0.015,
            -0.055,
            -0.08,
        ]
    )
    # Translate the projected grip arc above the model's head and ahead of its chest.
    height = track(
        [
            1.155,
            1.608,
            1.733,
            1.731,
            1.736,
            1.434,
            1.067,
            1.18,
            1.32,
            1.235,
            1.16,
            1.155,
        ]
    )
    depth = track(
        [
            0.344,
            0.20,
            0.085,
            0.015,
            0.063,
            0.382,
            0.496,
            0.458,
            0.349,
            0.33,
            0.339,
            0.344,
        ]
    )
    roll = track([18, 12, 8, 6, 3, 0, 0, -3, -9, 0, 12, 18])
    return data, np.column_stack([cx, height, depth, pitch, roll])


def legs(B, c, doc, arr):
    from motion434_screen import skin_mesh

    _, x, *_ = skin_mesh(doc, arr)
    sole = x[(x[:, 0] < 0) & (x[:, 1] < 0.021)]
    P = {"Hips": c[:, :3]}
    D = {"Hips": rotate("y", c[:, 3, None])}
    for side, s in zip(SIDES, [1, -1]):
        keys = [side + k for k in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        a, b, d, e = [B[k][:3, 3] for k in keys]
        rest = b - a - unit(d - a) * ((b - a) @ unit(d - a))
        la, lb = np.linalg.norm(a - b), np.linalg.norm(b - d)
        for k in keys:
            P[k] = []
            D[k] = []
        plant = np.array([s * 0.168, d[1] + 0.0018, 0.144 if s == 1 else -0.12])
        orient = rotate("y", 12 if s == 1 else -21)
        pivot = plant + orient @ np.array([0, -d[1] - 0.0018, 0.185])
        for pos, rot, lift in zip(P["Hips"], D["Hips"], c[:, 6]):
            rolling = orient @ rotate("x", lift if s < 0 else 0)
            ankle = pivot + rolling @ np.array([0, d[1] + 0.0018, -0.185])
            ankle[1] = -((sole - B["RightFoot"][:3, 3]) @ rolling.T)[:, 1].min()
            toe = ankle + rolling @ (e - d)
            hip = pos + rot @ (a - B["Hips"][:3, 3])
            axis = unit(ankle - hip)
            length = np.linalg.norm(ankle - hip)
            check(abs(la - lb) < length < la + lb, "Leg reach")
            pole = rotate("y", 15 if s == 1 else -24)[:, 2]
            bend = unit(pole - axis * (pole @ axis))
            h = (la * la - lb * lb + length**2) / (2 * length)
            knee = hip + h * axis + np.sqrt(la * la - h * h) * bend
            U = frame(hip, knee, bend) @ frame(a, b, rest).T
            L = frame(knee, ankle, bend) @ frame(b, d, rest).T
            for k, v, q in zip(keys, [hip, knee, ankle, toe], [U, L, rolling, rolling]):
                P[k].append(v)
                D[k].append(q)
        for k in keys:
            P[k] = np.array(P[k])
            D[k] = np.array(D[k])
    return P, D


def optimize(B, parents, P, D, poses, hands, arc):
    t.set_num_threads(1)

    def T(v):
        return t.as_tensor(np.asarray(v), dtype=t.float64)

    def sq(x):
        return x.square().sum()

    def norm(x):
        return t.linalg.vector_norm(x, dim=-1, keepdim=True)

    def hat(x):
        return x / norm(x).clamp(min=1e-10)

    def mv(r, x):
        return (r @ x[..., None]).squeeze(-1)

    def rot(axis, a):
        if isinstance(a, float):
            a = T([a])
        c, s = a.cos(), a.sin()
        z = c * 0
        o = z + 1
        rows = (
            [o, z, z, z, c, -s, z, s, c],
            [c, z, s, z, o, z, -s, z, c],
            [c, -s, z, s, c, z, z, z, o],
        )
        return t.stack(rows[axis], 1).reshape(-1, 3, 3)

    def align(a, b):
        r = t.linalg.cross(a, b)
        j, k, lst = r.unbind(1)
        z = 0 * j
        cross = t.stack([z, -lst, k, lst, z, -j, -k, j, z], 1).reshape(-1, 3, 3)
        return (
            T(np.eye(3))
            + cross
            + cross @ cross / (1 + (a * b).sum(1)).clamp(min=1e-8)[:, None, None]
        )

    valid = T(np.ones(len(F) - 1))

    def smooth(x, v, a):
        d = (x[1:] - x[:-1]).reshape(len(F) - 1, -1)
        return sq(d * valid[:, None] / v) + sq(
            (d[1:] - d[:-1]) * (valid[1:] * valid[:-1])[:, None] / a
        )

    ref = T(poses)
    idx = F.copy()
    target = T(arc)
    offset = {
        k: T(B[k][:3, 3] - B[parents[k]][:3, 3])
        for k in parents
        if k in B and parents[k] in B
    }
    pos0, delta0 = map(lambda v: {k: T(p) for k, p in v.items()}, (P, D))
    x = t.zeros((len(F), 16), dtype=t.float64, requires_grad=True)
    solver = t.optim.LBFGS(
        [x], history_size=18, max_iter=340, line_search_fn="strong_wolfe"
    )

    def run(final=False):
        solver.zero_grad()
        y = x[idx]
        pos = pos0.copy()
        G = delta0.copy()

        def put(k, d):
            p = parents[k]
            pos[k] = pos[p] + mv(G[p], offset[k])
            G[k] = d

        yaw0, lean, spin = (ref[:, 3:6] * np.pi / 180).unbind(1)
        lean = lean + 0.075 * y[:, 0]
        spin = spin + 0.12 * y[:, 1]
        for k, w in [("Spine", 0.38), ("Chest", 0.74), ("UpperChest", 1)]:
            put(k, rot(1, yaw0 * (1 - w) + spin * w) @ rot(0, lean * w))
        chest = G["UpperChest"]
        put("Neck", rot(1, 0.52 * spin) @ rot(0, 0.66 * lean + 0.02))
        put("Head", rot(1, 0.22 * spin) @ rot(0, 0.38 * lean + 0.04))
        head = pos["Head"] + mv(G["Head"], T([0, 0.065, 0.005]))
        cost = sq(y) + smooth(y, 1.2, 0.57)
        center = target[:, :3] + y[:, 10:13] * T([0.053, 0.062, 0.061])
        pitch = target[:, 3] * np.pi / 180 + 0.18 * y[:, 13]
        tilt = target[:, 4] * np.pi / 180 + 0.17 * y[:, 14]
        handle = rot(2, tilt) @ rot(0, pitch) @ rot(1, y[:, 15] * 0.17)
        origin = center - prop.MID * handle[:, :, 1]
        elevation = ((target[:, 1] - 1.25) * 2.22).clamp(0, 1)
        cost += (
            smooth(center, 0.13, 0.052)
            + sq((center[0] - center[-1]) / 0.012)
            + sq((handle[0] - handle[-1]) / 0.055)
            + smooth(handle, 0.51, 0.27)
        )
        for d in [-0.145, -0.068, 0, 0.068, 0.125, 0.29, 0.45]:
            cost += sq(
                (0.199 - norm(center + d * handle[:, :, 1] - head)).relu() / 0.002
            )
        face = origin + mv(handle, T(prop.face()))
        cost += sq((face[16] - T([0.0, 1.035, 1.272])) / 0.003)
        cost += sq((0.97 - face[:, 1]).relu() / 0.002) + sq((pitch[16] - 1.195) / 0.085)
        cost += sq((tilt[16]) / 0.06) + sq(y[16, 15] / 0.34)
        details = []
        for i, (side, s) in enumerate(zip(SIDES, [1, -1])):
            shoulder, upper, fore, hand = [
                side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            ]
            clavicle = (
                chest
                @ rot(1, -s * (0.29 + 0.16 * y[:, 2 + i]))
                @ rot(2, s * (0.03 + elevation * 0.41 + 0.13 * y[:, 4 + i]))
            )
            put(shoulder, clavicle)
            put(upper, chest)
            A = pos[upper]
            wrist = origin + mv(handle, T(hands[side]["wrist"]))
            palm = handle @ T(hands[side]["palm"])
            pole = t.stack(
                [elevation * 0 + s, -0.64 + 0.54 * elevation, -0.12 + 1.02 * elevation],
                1,
            )
            axis = hat(wrist - A)
            dist = norm(wrist - A)
            tan = hat(t.linalg.cross(axis, pole))
            phi = y[:, 8 + i, None] * 0.65
            perp = t.linalg.cross(tan, axis) * phi.cos() + tan * phi.sin()
            a, b = map(float, [norm(offset[fore]), norm(offset[hand])])
            proj = (dist**2 + a * a - b * b) / (2 * dist)
            E = A + proj * axis + (a * a - proj * proj).clamp(min=0.00008).sqrt() * perp
            U = hat(E - A)
            L = hat(wrist - E)
            X = s * U
            Y = hat(t.linalg.cross(L, X))
            Z = t.linalg.cross(X, Y)
            G[upper] = t.stack([X, Y, Z], 2)
            dst = mv(palm, hat(offset[hand]))
            fore_rot = align(dst, L) @ palm
            put(fore, fore_rot)
            put(hand, palm)
            cost += sq((dist - 0.360).relu() / 0.00055) + sq(
                (0.137 - dist).relu() / 0.001
            )
            cost += sq((L - dst) / 0.31) + sq((0.78 - (L * dst).sum(1)).relu() / 0.016)
            rel = G[upper].transpose(1, 2) @ fore_rot
            bind_axis = hat(offset[hand])
            tangent = hat(t.linalg.cross(bind_axis, T([0.0, 0.0, 1.0])))
            normal = t.linalg.cross(bind_axis, tangent)
            cosroll = (
                (mv(rel, tangent) * tangent).sum(1) + (mv(rel, normal) * normal).sum(1)
            ) / (1 + (mv(rel, bind_axis) * bind_axis).sum(1))
            cost += sq((0.22 - cosroll).relu() / 0.014)
            cost += sq((0.865 - (L * dst).sum(1)).relu() / 0.023)
            radial = (L * palm[:, :, 2]).sum(1)
            cost += sq((radial.abs() - 0.345).relu() / 0.009)
            cost += (
                smooth(E, 0.08, 0.031)
                + smooth(G[upper], 0.32, 0.15)
                + smooth(fore_rot, 0.33, 0.15)
                + smooth(palm, 0.41, 0.22)
            )
            cost += smooth(G[upper].transpose(1, 2) @ fore_rot, 0.27, 0.14) + smooth(
                fore_rot.transpose(1, 2) @ palm, 0.23, 0.14
            )
            cost += sq((0.175 - norm(E - pos["UpperChest"])).relu() / 0.004)
            cost += sq((0.163 - norm(E - pos["Chest"])).relu() / 0.004)
            cost += sq((0.18 - norm(wrist - head)).relu() / 0.004)
            for v in (0.25, 0.5, 0.75):
                mid = (1 - v) * wrist + v * E
                cost += sq((0.165 - norm(mid - head)).relu() / 0.004)
                cost += sq((0.146 - norm(mid - pos["Chest"])).relu() / 0.004)
            cost += sq((0.162 - norm(E - head)).relu() / 0.003)
            details.append(
                (
                    dist[:, 0],
                    (L * dst).sum(1),
                    radial,
                    norm(pos[hand] - wrist)[:, 0],
                    cosroll,
                )
            )
        cost += sq((pitch[9] + 1.442) / 0.027) + sq((pitch[13] - 0.39) / 0.10)
        # F8 and F9 of the dressed take clip the top lock behind the crown.
        # Lift the shaft above the original moving head without changing the feet.
        high = center + 0.286 * handle[:, :, 1]
        cost += sq((0.254 - (high[7:11, 1] - head[7:11, 1])).relu() / 0.002)
        if final:
            return pos, G, origin, handle, details
        cost.backward()
        return cost

    solver.step(run)
    with t.no_grad():
        pos, G, origin, handle, details = run(True)
    for side, (length, dot, radial, drift, cosroll) in zip(SIDES, details):
        print(
            side,
            "roll",
            float(t.rad2deg(cosroll.min().clamp(-1, 1).acos())),
            "length",
            length.min().item(),
            length.max().item(),
            "bend",
            t.rad2deg(dot.clamp(-1, 1).acos()).max().item(),
            int(dot.argmin()),
            "radial",
            t.rad2deg(radial.abs().max().asin()).item(),
            "drift(mm)",
            float(drift.max()) * 1000,
        )
        check(float(drift.max()) < 0.0001, "Unreachable " + side)
    return (
        {k: v.numpy() for k, v in pos.items()},
        {k: v.numpy() for k, v in G.items()},
        origin.numpy(),
        handle.numpy(),
    )


def solve(doc, arr):
    B = profile(doc, arr)
    rig = json.loads((BASE / "motion429/rig.json").read_bytes())
    parents = {k: v["parent"] for k, v in rig["bones"].items()}
    data, arc = plan()
    P, D = legs(B, data, doc, arr)
    h = prop.hands(doc, arr)
    pos, G, origin, hammer = optimize(B, parents, P, D, data, h, arc)
    G["Root"] = np.tile(np.eye(3), (len(F), 1, 1))
    q = {}
    for k in rig["core"]:
        if k in G:
            p = parents[k]
            world = G[k] @ B[k][:3, :3]
            if p:
                world = (G[p] @ B[p][:3, :3]).transpose(0, 2, 1) @ world
            q[k] = continuous(R.from_matrix(world).as_quat()).astype("<f4")
        else:
            side = "Left" if k.startswith("Left") else "Right"
            q[k] = np.tile(h[side]["closed"][k], (len(F), 1)).astype("<f4")
    check(len(q) == 53, "Joint count")
    OUT.mkdir(parents=True, exist_ok=True)
    times = (F / 30).astype("<f4")
    hip = pos["Hips"].astype("<f4")
    np.savez(
        OUT / (prop.CLIP + ".npz"),
        time=times,
        hip=hip,
        origin=origin,
        rotation=hammer,
        **q,
    )
    np.savez(OUT / "front_world.npz", **pos, origin=origin, rotation=hammer)
    return {prop.CLIP: (times, hip, q)}


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
