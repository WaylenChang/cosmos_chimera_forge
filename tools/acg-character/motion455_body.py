"""455 fishing. New stance and two-hand controls from 451 projected events and 428 binds."""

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
import motion455_rod as rod

OUT = BASE / "motion455/body"
CLIPS = {
    "chr_fish_cast": (0, 29),
    "chr_fish_wait": (30, 89),
    "chr_fish_reel": (90, 125),
    "chr_fish_catch": (126, 194),
}
SIDES = ("Left", "Right")
F = np.arange(195)


def ramp(a, b):
    u = np.clip((F - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def observations():
    obs = json.loads((BASE / "motion451/landmarks.json").read_bytes())
    check(obs["actor_sha256"] == MODEL, "Wrong character")
    for k, (a, b) in CLIPS.items():
        catalog = obs["catalog"][k]
        check(
            catalog["keys"] == b - a + 1
            and abs((b - a) / 30 - catalog["seconds"]) < 1e-6,
            "Wrong timing",
        )
    check(
        all(
            v[0]["frame"] == 16
            for v in obs["catalog"]["chr_fish_cast"]["modes"].values()
        ),
        "Release",
    )
    check(
        all(
            v[0]["frame"] == 20
            for v in obs["catalog"]["chr_fish_reel"]["modes"].values()
        ),
        "Pull",
    )
    return obs["events"]


def plan(events):
    phases = {
        e["phase"]: {o["frame"]: o["segments"] for o in e["observations"]}
        for seq in events.values()
        for e in seq
    }

    def inclination(phase, f):
        return next(
            v["screen_deg"]
            for k, v in phases[phase][f].items()
            if "rod_base to rod_" in k
        )

    check(
        inclination("cast_back", 61) < -90 and inclination("cast_forward", 75) < 90,
        "Cast change",
    )
    check("rod_tip to fish" in phases["z_catch"][83], "No hanging target")
    # Hips XYZ and yaw, spine pitch, torso yaw, world wrist XYZ, handle
    # elevation and azimuth. The native curved shaft lowers the tip by 14.7 deg.
    ready = [0, 0.808, 0, 0, 3, -3, -0.176, 1.172, 0.305, 79, -6]
    loaded = [0.016, 0.755, -0.035, -7, -8, -7, -0.077, 1.293, 0.242, 106, -7]
    cast = {
        0: [-0.01, 0.803, -0.012, -2, 4, -4, -0.197, 1.179, 0.292, 78, -7],
        4: [-0.027, 0.788, -0.028, -7, 0, -12, -0.247, 1.307, 0.259, 112, -10],
        9: [-0.052, 0.776, -0.052, -13, -9, -22, -0.290, 1.502, 0.114, 157, -11],
        12: [-0.046, 0.779, -0.054, -12, -10, -18, -0.288, 1.54, 0.074, 169, -8],
        15: [-0.019, 0.799, -0.008, 1, -2, 5, -0.255, 1.518, 0.223, 122, -2],
        16: [-0.004, 0.804, 0.022, 5, 3, 11, -0.221, 1.438, 0.342, 95, -2],
        19: [0.018, 0.787, 0.052, 10, 11, 16, -0.142, 1.233, 0.445, 62, -4],
        22: [0.019, 0.785, 0.044, 9, 9, 13, -0.128, 1.195, 0.408, 66, -5],
        26: [0.006, 0.8, 0.017, 4, 5, 4, -0.15, 1.188, 0.35, 77, -6],
        29: ready,
    }
    wait = {0: ready, 3: ready, 56: ready, 59: ready}
    for j, f in zip([11, 20, 29, 43], [199, 246, 275, 328]):
        d = 0.33 * (inclination("wait", f) - 65)
        wait[j] = [
            0.002,
            0.808 + d * 0.0006,
            0,
            0,
            3 - 0.18 * d,
            -3,
            -0.176,
            1.172 + d * 0.002,
            0.305 - d * 0.001,
            79 + d,
            -6 + d * 0.15,
        ]
    reel = {
        0: ready,
        5: [-0.003, 0.769, 0.02, 1, 11, 5, -0.139, 1.118, 0.317, 73, -6],
        11: [0.005, 0.739, 0.021, -2, 13, 4, -0.090, 1.159, 0.343, 83, -4],
        16: [0.014, 0.758, -0.026, -6, -4, -8, -0.078, 1.284, 0.25, 102, -7],
        20: [0.022, 0.772, -0.060, -11, -14, -14, -0.106, 1.37, 0.167, 123, -10],
        24: [0.022, 0.773, -0.046, -10, -9, -10, -0.098, 1.32, 0.193, 113, -8],
        29: [0.013, 0.749, 0.018, -2, 6, -2, -0.083, 1.211, 0.319, 89, -3],
        35: loaded,
    }
    check(inclination("reel", 633) > inclination("reel", 457) + 35, "Pull direction")
    catch = {
        0: loaded,
        6: [0.014, 0.748, -0.026, -6, -4, -5, -0.078, 1.242, 0.291, 99, -7],
        15: [0.020, 0.775, -0.058, -9, -12, -13, -0.119, 1.381, 0.177, 124, -14],
        24: [0.018, 0.789, -0.042, -9, -8, -13, -0.127, 1.379, 0.229, 110, -26],
        35: [0.003, 0.807, 0.012, -4, 1, -10, -0.123, 1.306, 0.286, 86, -36],
        45: [0, 0.813, 0.008, -4, 0, -9, -0.114, 1.282, 0.305, 73, -43],
        56: [0, 0.811, 0.003, -4, 1, -8, -0.110, 1.27, 0.311, 72, -43],
        68: [0, 0.805, 0, -3, 2, -9, -0.119, 1.261, 0.304, 74, -43],
    }
    return np.concatenate(
        [
            PchipInterpolator(sorted(v), [v[k] for k in sorted(v)], axis=0)(
                np.arange(max(v) + 1)
            )
            for v in (cast, wait, reel, catch)
        ]
    )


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
        ankle = np.array([s * 0.151, d[1] + 0.0018, s * 0.080])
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

    valid = T([float(i not in (30, 90, 126)) for i in F[1:]])

    def smooth(x, v, a):
        d = (x[1:] - x[:-1]).reshape(len(F) - 1, -1)
        return sq(d * valid[:, None] / v) + sq(
            (d[1:] - d[:-1]) * (valid[1:] * valid[:-1])[:, None] / a
        )

    ref = T(poses)
    idx = F.copy()
    idx[[30, 89, 90]] = 29
    idx[126] = 125
    active = T(ramp(92, 103))
    free = (1 - active)[:, None]
    sweep = T(ramp(1, 9) * (1 - ramp(12, 22)))
    splay = T(ramp(92, 98) * (1 - ramp(98, 103)))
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
        pitch = (90 - ref[:, 9]) * np.pi / 180 + y[:, 5] * 0.067
        azimuth = ref[:, 10] * np.pi / 180 + y[:, 6] * 0.08
        handle = rot(1, azimuth) @ rot(0, pitch)
        put("Neck", rot(1, 0.46 * spin + 0.20 * azimuth) @ rot(0, 0.5 * lean + 0.05))
        put("Head", rot(1, 0.12 * spin + 0.56 * azimuth) @ rot(0, 0.18 - 0.24 * sweep))
        head = pos["Head"] + mv(G["Head"], T([0, 0.065, 0.005]))
        W = ref[:, 6:9] + y[:, 2:5] * T([0.043, 0.054, 0.051])
        right = handle @ rot(1, 0.065 + 0.28 * y[:, 7])
        origin = W - mv(right, T(hands["Right"]["wrist"]))
        cost = sq(y) + smooth(y, 1.2, 0.57) + smooth(origin, 0.085, 0.044)
        cost += sq((0.208 - norm(origin - head)).relu() / 0.006)
        for f0 in (-0.155, 0.0, 0.14, 0.29, 0.42):
            point = origin + handle[:, :, 1] * f0
            cost += sq((0.151 - norm(point - head)).relu() / 0.004)
            cost += sq((0.144 - norm(point - pos["Chest"])).relu() / 0.004)
        details = []
        for i, (side, s) in enumerate(zip(SIDES, [1, -1])):
            shoulder, upper, fore, hand = [
                side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            ]
            clavicle = (
                chest
                @ rot(1, -s * (0.11 + (0.16 * active if not i else 0.10)))
                @ rot(2, s * (0.02 + (0.21 * sweep if i else 0.01)))
            )
            put(shoulder, clavicle)
            put(upper, chest)
            A = pos[upper]
            if i:
                wrist = W
                palm = right @ T(hands[side]["palm"])
                pole = t.stack(
                    [sweep * 0.25 - 1.0, sweep * 1.3 - 0.92, sweep * 1.3 - 0.18], 1
                )
            else:
                grasp = handle @ rot(1, -0.47 + 0.24 * y[:, 8])
                grip = origin + mv(grasp, T(hands[side]["wrist"]))
                rest = (
                    A
                    + mv(chest, T([0.071, -0.332, 0.087]))
                    + sweep[:, None] * T([0.018, 0.026, -0.035])
                )
                wrist = (
                    rest * free
                    + grip * (1 - free)
                    + splay[:, None] * T([0.047, -0.015, 0.01])
                )
                wrist = wrist + mv(
                    grasp,
                    T((ramp(96, 102) * (1 - ramp(102, 108)))[:, None])
                    * T([0.009, 0, -0.002]),
                )
                palm = (
                    rot(1, azimuth * active)
                    @ rot(0, 1.20 * (1 - active) + pitch * active)
                    @ rot(1, (-0.47 + 0.24 * y[:, 8]) * active)
                    @ T(hands[side]["palm"])
                )
                pole = t.stack(
                    [
                        active * 0.44 + 0.76,
                        -0.19 - 0.67 * active,
                        -0.98 + 0.68 * active,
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
    events = observations()
    B = profile(doc, arr)
    rig = json.loads((BASE / "motion429/rig.json").read_bytes())
    parents = {k: v["parent"] for k, v in rig["bones"].items()}
    data = plan(events)
    P, D = legs(B, data)
    h = rod.hands(doc, arr)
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
        elif k.startswith("Right"):
            q[k] = np.tile(h["Right"]["closed"][k], (len(F), 1))
        else:
            start = R.from_quat(h["Left"]["free"][k])
            end = R.from_quat(h["Left"]["closed"][k])
            q[k] = continuous(
                (
                    start
                    * R.from_rotvec(
                        (ramp(93, 100) if "Thumb" in k else ramp(101, 108))[:, None]
                        * (start.inv() * end).as_rotvec()
                    )
                ).as_quat()
            )
    check(len(q) == 53, "Unexpected joint count")
    for k, v in {**q, **pos, "origin": origin, "rotation": bow}.items():
        check(
            np.allclose(v[[30, 89, 90]], v[29], atol=1e-7)
            and np.allclose(v[125], v[126], atol=1e-7),
            "Pose seam " + k,
        )
    OUT.mkdir(parents=True, exist_ok=True)
    clips = {}
    for name, (a, b) in CLIPS.items():
        sl = slice(a, b + 1)
        times = np.arange(b - a + 1, dtype=float) / 30
        curves = {k: v[sl].astype("<f4") for k, v in q.items()}
        clips[name] = (times.astype("<f4"), pos["Hips"][sl].astype("<f4"), curves)
        info = rod.tackle(name, origin[sl], bow[sl])
        np.savez(
            OUT / (name + ".npz"), time=times, hip=pos["Hips"][sl], **info, **curves
        )
    np.savez(OUT / "world.npz", **pos, origin=origin, rotation=bow)
    (OUT / "events.json").write_text(
        json.dumps(
            {
                k: dict(
                    source="motion451/landmarks.json",
                    observed={
                        s["phase"]: [o["frame"] for o in s["observations"]] for s in v
                    },
                    target_keys=CLIPS[k],
                )
                for k, v in events.items()
            },
            indent=2,
        ),
        encoding="utf8",
    )
    return clips


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
