"""462. Transfer to and from a fixed table using 428 rest offsets."""

import json
from hashlib import sha256
import numpy as np
import torch as t
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from motion429_hands import BASE, SRC, MODEL
from human_deformation import read, unit
from motion431_legs import profile, rotate, frame, check
from motion443_body import continuous
import motion462_prop as prop

OUT = BASE / "motion462/body"
CLIPS = {"chr_pickup_table": (0, 25), "chr_putdown": (26, 73)}
SIDES = ("Left", "Right")
F = np.arange(74)


def ramp(a, b):
    u = np.clip((F - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def measured():
    data = json.loads((BASE / "motion456/landmarks.json").read_bytes())
    check(data["actor_sha256"] == MODEL, "Actor mismatch")
    for k, (a, b) in CLIPS.items():
        row = data["catalog"][k]
        check(
            row["keys"] == b - a + 1 and abs(row["seconds"] - (b - a) / 30) < 1e-6,
            "Timing mismatch",
        )

    def heights(clip, frames):
        tracks = {
            o["frame"]: o["points"] for o in data["events"][clip][0]["observations"]
        }
        return np.array([tracks[i]["object_base"]["xy"][1] for i in frames])

    a = heights("chr_pickup_table", [44, 48, 52, 56, 60])
    b = heights("chr_putdown", [123, 130, 134, 137, 141, 145, 150])
    check((np.diff(a) < 0).all() and (b[3:] == b[-1]).all(), "Table supports")
    up = (a[0] - a) / (a[0] - a[-1])
    down = (b[-1] - b) / (b[-1] - b[0])
    return PchipInterpolator(
        [0, 13, 16, 19, 22, 24, 31, 40, 45, 49, 53, 60, 65, 73], np.r_[0, up, down, 0]
    )(F)


def plan():
    # Frame of first and last support by right hand. Keep cup vertical each time.
    lift = measured()
    load = ramp(0, 10) * (1 - ramp(14, 25)) + ramp(31, 48) * (1 - ramp(55, 73))
    reach = ramp(0, 9) * (1 - ramp(58, 73))
    origin = np.array([-0.066, prop.TABLE, 0.403]) + lift[:, None] * np.array(
        [0.031, 0.19, -0.116]
    )
    yaw = lift * 12
    hip = np.column_stack(
        [
            -0.015 * load,
            0.843 - 0.036 * load,
            -0.01 - 0.015 * load,
            3 * load,
            4 + 22 * load,
            1 + 6 * load,
        ]
    )
    return np.column_stack([hip, origin, yaw, reach])


def approach():
    outer = 1 - ramp(8, 13) * (1 - ramp(53, 60))
    return np.column_stack([-0.016 * outer, 0 * outer, -0.004 * outer])


def legs(B, c):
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
        ankle = np.array([s * 0.115, d[1] + 0.0018, -s * 0.046])
        orient = rotate("y", 12 if s == 1 else -21)
        toe = ankle + orient @ (e - d)
        for pos, rot in zip(P["Hips"], D["Hips"]):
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
            for k, v, q in zip(keys, [hip, knee, ankle, toe], [U, L, orient, orient]):
                P[k].append(v)
                D[k].append(q)
        for k in keys:
            P[k] = np.array(P[k])
            D[k] = np.array(D[k])
    return P, D


def optimize(B, parents, P, D, poses, hands):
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

    valid = T([float(i != 26) for i in F[1:]])

    def smooth(x, v, a):
        d = (x[1:] - x[:-1]).reshape(len(F) - 1, -1)
        return sq(d * valid[:, None] / v) + sq(
            (d[1:] - d[:-1]) * (valid[1:] * valid[:-1])[:, None] / a
        )

    ref = T(poses)
    idx = F.copy()
    idx[26] = 25
    active = ref[:, 10]
    free = (1 - active)[:, None]
    aft = T(approach())
    offset = {
        k: T(B[k][:3, 3] - B[parents[k]][:3, 3])
        for k in parents
        if k in B and parents[k] in B
    }
    pos0, delta0 = map(lambda v: {k: T(p) for k, p in v.items()}, (P, D))
    x = t.zeros((len(F), 10), dtype=t.float64, requires_grad=True)
    solver = t.optim.LBFGS(
        [x], history_size=18, max_iter=180, line_search_fn="strong_wolfe"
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
        handle = rot(1, ref[:, 9] * np.pi / 180)
        put("Neck", rot(1, 0.46 * spin - 0.074) @ rot(0, 0.73 * lean + 0.21))
        put("Head", rot(1, 0.15 * spin - 0.21) @ rot(0, 0.44 * lean + 0.44))
        head = pos["Head"] + mv(G["Head"], T([0, 0.065, 0.005]))
        origin = ref[:, 6:9]
        cost = sq(y) + smooth(y, 1.2, 0.57)
        details = []
        for i, (side, s) in enumerate(zip(SIDES, [1, -1])):
            shoulder, upper, fore, hand = [
                side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            ]
            clavicle = (
                chest
                @ rot(1, -s * (0.10 + (0.19 * active if i else -0.05)))
                @ rot(2, s * (-0.07))
            )
            put(shoulder, clavicle)
            put(upper, chest)
            A = pos[upper]
            if i:
                grip = origin + mv(handle, T(prop.GRIP + hands[side]["wrist"]) + aft)
                rest = (
                    ref[:, :3]
                    + T([-0.236, 0.17, 0.143])
                    + y[:, 2:5] * T([0.023, 0.053, 0.034])
                )
                wrist = rest * free + grip * (1 - free)
                palm = (
                    handle
                    @ rot(0, (0.69 + 0.25 * y[:, 5]) * (1 - active))
                    @ rot(1, (-0.13 + 0.25 * y[:, 7]) * (1 - active))
                    @ T(hands[side]["palm"])
                )
                pole = t.stack(
                    [
                        -1.0 + active * 0.08,
                        -0.47 - 0.44 * active,
                        -0.86 + 0.48 * active,
                    ],
                    1,
                )
            else:
                wrist = (
                    ref[:, :3]
                    + T([0.211, 0.105, 0.068])
                    + t.stack([0.026 * y[:, 6], 0.038 * y[:, 7], 0.042 * y[:, 8]], 1)
                )
                palm = (
                    rot(0, 1.21 + 0.15 * y[:, 8])
                    @ rot(1, 0.01 + 0.15 * y[:, 6])
                    @ T(hands[side]["palm"])
                )
                pole = t.stack(
                    [
                        active * 0.08 + 0.71,
                        -0.18 - 0.03 * active,
                        -0.95 + 0.04 * active,
                    ],
                    1,
                )
            axis = hat(wrist - A)
            dist = norm(wrist - A)
            tan = hat(t.linalg.cross(axis, pole))
            phi = y[:, 9, None] * 0.58 if i else y[:, 8, None] * 0.33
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
            cost += sq((dist - 0.364).relu() / 0.00055) + sq(
                (0.146 - dist).relu() / 0.001
            )
            cost += sq((L - dst) / 0.31) + sq((0.78 - (L * dst).sum(1)).relu() / 0.016)
            radial = (L * palm[:, :, 2]).sum(1)
            cost += sq((radial.abs() - 0.41).relu() / 0.025)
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
            details.append(
                (dist[:, 0], (L * dst).sum(1), radial, norm(pos[hand] - wrist)[:, 0])
            )
        if final:
            return pos, G, origin, handle, details
        cost.backward()
        return cost

    solver.step(run)
    with t.no_grad():
        pos, G, origin, handle, details = run(True)
    for side, (length, dot, radial, drift) in zip(SIDES, details):
        print(
            side,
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
    data = plan()
    P, D = legs(B, data)
    h = prop.hands(doc, arr)
    pos, G, origin, bow = optimize(B, parents, P, D, data, h)
    G["Root"] = np.tile(np.eye(3), (len(F), 1, 1))
    q = {}
    for k in rig["core"]:
        if k in G:
            p = parents[k]
            world = G[k] @ B[k][:3, :3]
            if p:
                world = (G[p] @ B[p][:3, :3]).transpose(0, 2, 1) @ world
            q[k] = continuous(R.from_matrix(world).as_quat())
        elif k.startswith("Left"):
            q[k] = np.tile(h["Left"]["free"][k], (len(F), 1))
        else:
            start = R.from_quat(h["Right"]["free"][k])
            end = R.from_quat(h["Right"]["closed"][k])
            curl = (
                ramp(2, 7) * (1 - ramp(60, 69))
                if "Thumb" in k
                else ramp(8, 13) * (1 - ramp(53, 60))
            )
            q[k] = continuous(
                (
                    start
                    * R.from_rotvec(curl[:, None] * (start.inv() * end).as_rotvec())
                ).as_quat()
            )
    check(len(q) == 53, "Unexpected joint count")
    for k, v in {**q, **pos, "origin": origin, "rotation": bow}.items():
        check(np.allclose(v[26], v[25], atol=1e-7), "Pose seam " + k)
    OUT.mkdir(parents=True, exist_ok=True)
    clips = {}
    for name, (a, b) in CLIPS.items():
        sl = slice(a, b + 1)
        times = np.arange(b - a + 1, dtype=float) / 30
        curves = {k: v[sl].astype("<f4") for k, v in q.items()}
        clips[name] = (times.astype("<f4"), pos["Hips"][sl].astype("<f4"), curves)
        np.savez(
            OUT / (name + ".npz"),
            time=times,
            hip=pos["Hips"][sl],
            origin=origin[sl],
            rotation=bow[sl],
            **curves,
        )
    np.savez(OUT / "world.npz", **pos, origin=origin, rotation=bow)
    return clips


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
