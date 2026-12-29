"""462. Floor retrieval using 428 rest offsets."""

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
from motion439_grip import bar

OUT = BASE / "motion462/body"
CLIPS = {"chr_interact_pickup": (0, 23), "chr_pickup_kneeling": (24, 82)}
SIDES = ("Left", "Right")
F = np.arange(83)


def ramp(a, b):
    u = np.clip((F - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def geometry():
    out = {}
    for k, h, color in [
        ("hat", 0.159, [0.032, 0.047, 0.074]),
        ("sample", 0.070, [0.80, 0.81, 0.73]),
    ]:
        low = 0.088 if k == "hat" else 0.019
        base = (
            [
                bar([0, -h, 0], [0, 0.007 - h, 0], 0.092, color, sides=32),
                bar([0, 0.007 - h, 0], [0, low - h, 0], 0.074, color, 0.055, sides=32),
            ]
            if k == "hat"
            else [prop.slab([-0.032, -h, -0.075], [0.032, low - h, 0.075], color)]
        )
        for z in (-0.062, 0.062):
            base.append(
                bar(
                    [0, low - h - 0.015 if k == "hat" else low - h, z],
                    [0, 0, z],
                    0.008,
                    color,
                )
            )
        base.append(bar([0, 0, -0.067], [0, 0, 0.067], 0.0156, color))
        out[k] = prop.merge(base)
    return out


def plan():
    data = json.loads((BASE / "motion456/landmarks.json").read_bytes())
    check(data["actor_sha256"] == MODEL, "Actor mismatch")
    for k, (a, b) in CLIPS.items():
        row = data["catalog"][k]
        check(
            row["keys"] == b - a + 1 and abs(row["seconds"] - (b - a) / 30) < 1e-6,
            "Timing mismatch",
        )
    check(
        all(
            e[0]["frame"] == 10
            for e in data["catalog"]["chr_interact_pickup"]["modes"].values()
        ),
        "Lost event",
    )

    def tracks(name):
        return {
            o["frame"]: {k: np.array(p["xy"]) for k, p in o["points"].items()}
            for o in data["events"][name][0]["observations"]
        }

    floor = tracks("chr_interact_pickup")
    low = tracks("chr_pickup_kneeling")

    # Phase of the trunk and reaching hand is taken from visible screen travel.
    def trajectory(rows, field, frames, times, axis):
        vals = np.array([rows[f][field][axis] for f in frames])
        return PchipInterpolator(times, (vals - vals.min()) / np.ptp(vals))(
            np.arange(times[-1] + 1)
        )

    bend = trajectory(
        floor,
        "right_shoulder",
        [35, 42, 49, 54, 61, 64, 67, 71, 78, 86, 112],
        [0, 3, 6, 8, 10, 11, 12, 15, 18, 21, 23],
        1,
    )
    lower = trajectory(
        low,
        "right_shoulder",
        [589, 595, 599, 601, 603, 605, 607, 609, 615],
        [0, 12, 21, 26, 29, 32, 39, 46, 58],
        1,
    )
    check(
        floor[64]["object_center"][1] < floor[61]["object_center"][1]
        and low[605]["right_wrist"][0] < low[603]["right_wrist"][0],
        "Grip direction mismatch",
    )
    hip1 = np.column_stack(
        [
            -0.025 - 0.004 * bend,
            0.838 - 0.244 * bend,
            -0.011 - 0.109 * bend,
            5 + 2 * bend,
            6 + 99 * bend,
            2 - 4 * bend,
            1 + 67 * bend,
        ]
    )
    hip2 = np.column_stack(
        [
            0.004 + 0.047 * lower,
            0.409 - 0.032 * lower,
            -0.101 - 0.033 * lower,
            4 + 8 * lower,
            22 + 68 * lower,
            5 + 13 * lower,
            7 + 45 * lower,
        ]
    )
    return np.vstack([hip1, hip2])


def legs(B, c):
    P = {"Hips": c[:, :3]}
    D = {"Hips": rotate("y", c[:, 3, None]) @ rotate("x", c[:, 6, None])}
    for side, s in zip(SIDES, [1, -1]):
        keys = [side + k for k in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        a, b, d, e = [B[k][:3, 3] for k in keys]
        rest = b - a - unit(d - a) * ((b - a) @ unit(d - a))
        la, lb = np.linalg.norm(a - b), np.linalg.norm(b - d)
        for k in keys:
            P[k] = []
            D[k] = []
        for f, (pos, rot) in enumerate(zip(P["Hips"], D["Hips"])):
            if f < 24:
                ankle = np.array([s * 0.136, d[1] + 0.0018, -s * 0.047])
                orient = toe_orient = rotate("y", 17 if s == 1 else -14)
                pole = rotate("y", 26 if s == 1 else -21)[:, 2]
            elif s == 1:
                ankle = np.array([0.233, d[1] + 0.0018, 0.244])
                orient = toe_orient = rotate("y", 26)
                pole = rotate("y", 42)[:, 2]
            else:
                ankle = np.array([-0.141, 0.2341, -0.337])
                orient = rotate("y", 3) @ rotate("x", 59)
                toe_orient = rotate("y", 3)
                pole = rotate("y", -6)[:, 2]
            toe = ankle + orient @ (e - d)
            hip = pos + rot @ (a - B["Hips"][:3, 3])
            axis = unit(ankle - hip)
            length = np.linalg.norm(ankle - hip)
            check(abs(la - lb) < length < la + lb, "Leg reach")

            bend = unit(pole - axis * (pole @ axis))
            h = (la * la - lb * lb + length**2) / (2 * length)
            knee = hip + h * axis + np.sqrt(la * la - h * h) * bend
            U = frame(hip, knee, bend) @ frame(a, b, rest).T
            L = frame(knee, ankle, bend) @ frame(b, d, rest).T
            for k, v, q in zip(
                keys, [hip, knee, ankle, toe], [U, L, orient, toe_orient]
            ):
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

    valid = T([float(i != 24) for i in F[1:]])

    def smooth(x, v, a):
        d = (x[1:] - x[:-1]).reshape(len(F) - 1, -1)
        return sq(d * valid[:, None] / v) + sq(
            (d[1:] - d[:-1]) * (valid[1:] * valid[:-1])[:, None] / a
        )

    ref = T(poses)
    idx = F.copy()
    low = T(F >= 24)
    active = T(ramp(1, 7) * (1 - ramp(10, 20)) + ramp(30, 46) * (1 - ramp(53, 74)))
    held = T(ramp(10, 17) * (1 - ramp(23, 24)) + ramp(53, 71))
    lift = T(ramp(36, 43) * (1 - ramp(47, 49)))
    grip = T(ramp(5, 10) * (1 - ramp(23, 24)) + ramp(46, 53))
    fixed = T(
        np.where((F >= 24)[:, None], [0.068, 0.070, 0.377], [-0.216, 0.159, 0.395])
    )
    free = (1 - active)[:, None]
    offset = {
        k: T(B[k][:3, 3] - B[parents[k]][:3, 3])
        for k in parents
        if k in B and parents[k] in B
    }
    pos0, delta0 = map(lambda v: {k: T(p) for k, p in v.items()}, (P, D))
    x = t.zeros((len(F), 10), dtype=t.float64, requires_grad=True)
    solver = t.optim.LBFGS(
        [x], history_size=18, max_iter=240, line_search_fn="strong_wolfe"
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
        start = ref[:, 6] * np.pi / 180
        for k, w in [("Spine", 0.38), ("Chest", 0.74), ("UpperChest", 1)]:
            put(
                k,
                rot(1, yaw0 * (1 - w) + spin * w) @ rot(0, start + (lean - start) * w),
            )
        chest = G["UpperChest"]
        put("Neck", rot(1, 0.6 * spin - 0.045) @ rot(0, 0.81 * lean + 0.09))
        put("Head", rot(1, 0.33 * spin - 0.11) @ rot(0, 0.51 * lean + 0.29))
        head = pos["Head"] + mv(G["Head"], T([0, 0.065, 0.005]))
        cost = sq(y) + smooth(y, 1.3, 0.71)
        details = []
        for i, (side, s) in enumerate(zip(SIDES, [1, -1])):
            shoulder, upper, fore, hand = [
                side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            ]
            clavicle = (
                chest
                @ rot(1, -s * (0.10 + (0.29 * active if i else -0.09)))
                @ rot(2, s * (-0.064))
            )
            put(shoulder, clavicle)
            put(upper, chest)
            A = pos[upper]
            if i:
                pitch = (1.26 + 0.24 * y[:, 5] - 0.28 * low * held) * (
                    1 - active
                ) + active * np.pi / 2
                yaw = (0.12 * y[:, 7]) * (1 - active)
                handle = t.where(
                    (grip == 1)[:, None, None],
                    rot(1, yaw) @ rot(0, pitch - np.pi / 2),
                    T(np.eye(3)),
                )
                handrot = rot(1, yaw) @ rot(0, pitch)
                rest = (
                    A
                    + T([-0.073, -0.331, 0.080])
                    + y[:, 2:5] * T([0.046, 0.057, 0.046])
                    + held[:, None] * low[:, None] * T([-0.023, 0.122, 0.118])
                )
                rest = rest + (held * (1 - low))[:, None] * T([-0.068, 0.013, 0.10])
                target = (
                    fixed
                    + mv(handrot, T(hands[side]["wrist"]))
                    + (1 - grip)[:, None] * T([-0.031, 0.007, 0])
                    + ((1 - grip) * low)[:, None] * T([0.011, 0.004, 0])
                    + lift[:, None] * T([0, 0.012, 0])
                )
                wrist = (
                    rest * free
                    + target * (1 - free)
                    + ((1 - low) * held * (1 - held))[:, None] * T([0, 0.014, 0])
                )
                origin = t.where(
                    (grip == 1)[:, None],
                    wrist - mv(handrot, T(hands[side]["wrist"])),
                    fixed,
                )
                end = origin - 0.149 * handle[:, :, 1]
                for frac in (0, 0.33, 0.67, 1.0):
                    p = (1 - frac) * pos["RightUpperLeg"] + frac * pos["RightLowerLeg"]
                    cost += sq(
                        ((0.195 - norm(end - p)).relu()[:, 0] * held * (1 - low))
                        / 0.002
                    )
                palm = handrot @ T(hands[side]["palm"])
                pole = t.stack(
                    [-1.0 + active * 0.12, -0.33 - 0.11 * active, -1.1 + 0.14 * active],
                    1,
                )
                cost += sq((0.028 - origin[:, 1]).relu() / 0.001)
            else:
                wrist = (
                    A
                    + T([0.098, -0.291, 0.081])
                    + t.stack([0.056 * y[:, 6], 0.059 * y[:, 7], 0.066 * y[:, 8]], 1)
                    + low[:, None] * T([0.07, 0.118, 0.093])
                )
                palm = (
                    rot(0, 1.15 + 0.28 * y[:, 8] - 0.62 * low)
                    @ rot(1, 0.04 + 0.25 * y[:, 6])
                    @ T(hands[side]["palm"])
                )
                pole = t.stack(
                    [
                        active * 0.08 + 0.81,
                        -0.16 - 0.03 * active,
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
            for v in (0, 0.3, 0.6, 1.0):
                mid = (1 - v) * wrist + v * E
                for side2 in SIDES:
                    knee = pos[side2 + "LowerLeg"]
                    cost += sq((0.125 - norm(mid - knee)).relu() / 0.006)
                    thigh = 0.68 * knee + 0.32 * pos[side2 + "UpperLeg"]
                    cost += sq((0.129 - norm(mid - thigh)).relu() / 0.005)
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
                ramp(0, 5) * (1 - ramp(23, 24)) + ramp(31, 44)
                if "Thumb" in k
                else ramp(5, 10) * (1 - ramp(23, 24)) + ramp(46, 53)
            )
            q[k] = continuous(
                (
                    start
                    * R.from_rotvec(curl[:, None] * (start.inv() * end).as_rotvec())
                ).as_quat()
            )
    check(len(q) == 53, "Unexpected joint count")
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
    np.savez(OUT / "floor_world.npz", **pos, origin=origin, rotation=bow)
    return clips


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
