"""Original 443 archery cycle. Character proportions come only from 428 inverse binds.

Use the 439 event observations for timing and intent. No sampled animation,
screen lengths or unobserved 3-D source joint rotations enter the solver.
"""

import json
from hashlib import sha256
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
import torch as t
from human_deformation import unit, read
from motion431_legs import profile, frame, rotate, check
from motion429_hands import BASE, SRC, MODEL
import motion439_grip as grip

OUT = BASE / "motion443/body"
CLIPS = {
    "chr_bow_notch": (0, 24),
    "chr_bow_2h_draw": (24, 48),
    "chr_bow_aim_idle": (48, 78),
    "chr_bow_2h_release": (78, 102),
}
SIDES = ("Left", "Right")
F = np.arange(103)


def cue(p):
    return PchipInterpolator(list(p), list(p.values()), axis=0)(F)


def ramp(a, b):
    x = np.clip((F - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def observations():
    events = json.loads((BASE / "motion439/observations.json").read_bytes())["events"]
    windows = json.loads((BASE / "motion439/windows.json").read_bytes())
    check(all(k in events for k in CLIPS) and bool(windows), "Missing observation")
    for name, start in zip(CLIPS, [34, 768, 787, 810]):
        check(events[name]["anchor"] == start, "Unreviewed reference change")
    return events


def legs(B):
    # Wide, planted stance. The left foot leads into the shot. The hips
    # rotate less than the shoulder line and both knees remain unlocked.
    c = cue(
        {
            0: [0.003, 0.799, -0.009, -35],
            10: [-0.008, 0.792, -0.016, -34],
            24: [0, 0.784, 0.005, -39],
            36: [0.005, 0.8, 0.018, -46],
            48: [0.004, 0.814, 0.014, -53],
            78: [0.004, 0.814, 0.014, -53],
            86: [0.002, 0.813, 0.009, -53],
            102: [0, 0.803, -0.002, -47],
        }
    )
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
        ankle = np.array([s * 0.126, d[1] + 0.0018, s * 0.166])
        orient = rotate("y", -26 if s == 1 else -60)
        toe = ankle + orient @ (e - d)
        for pos, rot in zip(P["Hips"], D["Hips"]):
            hip = pos + rot @ (a - B["Hips"][:3, 3])
            axis = unit(ankle - hip)
            length = np.linalg.norm(ankle - hip)
            check(abs(la - lb) < length < la + lb, "Leg reach")
            pole = rotate("y", -27 if s == 1 else -61)[:, 2]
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


def design():
    # Time and depth are authored. The right hand carries a loose arrow
    # until the converging hands seat it, then follows the string to anchor.
    open_hand = np.interp(F, [0, 83, 84, 85, 86, 102], [0, 0, 0.4, 0.7, 1, 1])
    draw = ramp(28, 48) * (1 - ramp(84, 86))
    free = 1 - ramp(10, 23)
    loose = cue(
        {
            0: [0.063, 0.22, -0.025],
            8: [0.155, 0.36, 0.008],
            12: [0.153, 0.35, 0.009],
            15: [0.097, 0.232, -0.027],
            17: [0.027, 0.171, -0.037],
            18: [-0.017, 0.127, -0.021],
            19: [-0.041, 0.085, 0.038],
            20: [-0.03, 0.047, 0.0175],
            21: [-0.021, 0.023, 0.012],
            22: [-0.009, 0.007, 0.0052],
            23: [0, 0, 0],
            102: [0, 0, 0],
        }
    )
    # World grip xyz, yaw, elevation, cant; torso yaw, pitch, roll.
    ref = cue(
        {
            0: [-0.075, 1.091, 0.351, 10, -10, 71, -33, 4, 0],
            9: [-0.05, 1.078, 0.353, 10, -10, 65, -32, 5, -2],
            24: [-0.066, 1.119, 0.386, 8, -7, 48, -41, 5, 1],
            31: [-0.078, 1.260, 0.408, 6, -1, 36, -48, 3, 2],
            39: [-0.115, 1.382, 0.469, 4, 4, 20, -58, 2, 2],
            48: [-0.131, 1.422, 0.482, 2, 7, 12, -65, 0, 1],
            78: [-0.131, 1.422, 0.482, 2, 7, 12, -65, 0, 1],
            84: [-0.131, 1.422, 0.482, 2, 7, 12, -65, 0, 1],
            90: [-0.123, 1.394, 0.488, 2, 3, 19, -63, 0, 1],
            102: [-0.076, 1.276, 0.462, 6, -6, 34, -55, 2, 0],
        }
    )
    breath = (np.sin(np.clip((F - 48) / 30, 0, 1) * np.pi)) ** 2
    ref[:, 1] += 0.0028 * breath
    ref[:, 4] += 0.22 * breath
    ref[:, 3] += 0.18 * breath
    arm_return = ramp(87, 102)
    states = [grip.mechanism(float(d), float(r)) for d, r in zip(draw, open_hand)]
    return draw, open_hand, free, loose, ref, arm_return, states


def optimize(B, parents, P, D, design):
    t.set_num_threads(1)
    draw, op, free, loose, ref, back, states = design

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

    def smooth(x, v, a):
        delta = x[1:] - x[:-1]
        return sq(delta / v) + sq((delta[1:] - delta[:-1]) / a)

    def distance(p, a, b):
        v = b - a
        s = ((p - a) * v).sum(-1, keepdim=True) / (v * v).sum(-1, keepdim=True).clamp(
            min=1e-8
        )
        return norm(p - a - v * s.clamp(0, 1))

    R0 = T(ref[:, 3:]) * np.pi / 180
    base = T(ref[:, :3])
    m = T(ramp(28, 48) * (1 - ramp(85, 102)))
    transfer = T(free)
    relax = T(back)
    idx = np.where(F <= 48, F, np.maximum(F - 30, 48))
    idx[(F >= 78) & (F <= 83)] = 48
    offset = {
        k: T(B[k][:3, 3] - B[parents[k]][:3, 3])
        for k in parents
        if k in B and parents[k] in B
    }
    state = {
        k: T([a[k] for a in states])
        for k in ["Left", "Right", "upper", "lower", "nock"]
    }
    pos0, delta0 = map(lambda a: {k: T(v) for k, v in a.items()}, (P, D))
    x = t.zeros((73, 15), dtype=t.float64, requires_grad=True)
    solver = t.optim.LBFGS(
        [x], history_size=24, max_iter=330, line_search_fn="strong_wolfe"
    )

    def run(final=False):
        solver.zero_grad()
        y = x[idx]
        yaw, elev, roll, spin, lean, bank = (
            R0 + y[:, 3:9] * T([0.103, 0.098, 0.16, 0.11, 0.06, 0.075])
        ).unbind(1)
        origin = base + y[:, :3] * T([0.053, 0.058, 0.041])
        bow = rot(1, yaw) @ rot(0, -elev) @ rot(2, roll)
        pos = pos0.copy()
        G = delta0.copy()

        def put(k, d):
            p = parents[k]
            pos[k] = pos[p] + mv(G[p], offset[k])
            G[k] = d

        h = G["Hips"]
        for k, w in [("Spine", 0.46), ("Chest", 0.8), ("UpperChest", 1)]:
            hip_yaw = t.atan2(h[:, 0, 2], h[:, 0, 0])
            put(
                k,
                rot(1, hip_yaw * (1 - w) + spin * w)
                @ rot(0, lean * w)
                @ rot(2, bank * w),
            )
        chest = G["UpperChest"]
        put("Neck", rot(1, 0.48 * spin) @ rot(0, 0.15 * transfer - 0.04 * m))
        put("Head", rot(1, 0.17 * spin * (1 - m)) @ rot(0, 0.33 * (1 - m) - 0.07 * m))
        head = pos["Head"] + mv(G["Head"], T([0, 0.065, 0.005]))
        points = {k: origin + mv(bow, state[k]) for k in ("nock", "lower", "upper")}
        nock = points["nock"]
        cost = sq(y[:, :9]) + sq(y[:, 9:]) * 0.22 + smooth(y, 1.15, 0.45)
        cost += sq((yaw - R0[:, 0]) * m / 0.044) + sq((elev - R0[:, 1]) * m / 0.047)
        cost += sq(
            (nock - head - T([-0.169, -0.070, 0.004]))
            * m[:, None]
            / T([0.026, 0.03, 0.046])
        )
        for c, r in [
            (head, 0.164),
            (pos["Neck"], 0.116),
            (pos["UpperChest"], 0.152),
            (pos["Chest"], 0.159),
        ]:
            for k in ("lower", "upper"):
                cost += sq((r - distance(c, nock, points[k])).relu() / 0.0035)
            cost += sq(
                (r - distance(c, points["lower"], points["upper"])).relu() / 0.007
            )
        details = []
        for i, (side, s) in enumerate(zip(SIDES, [1, -1])):
            shoulder, upper, fore, hand = [
                side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            ]
            clavicle = (
                chest
                @ rot(1, (-0.095 if i == 0 else -0.04) + 0.195 * y[:, 9 + i])
                @ rot(2, s * (0.048 + 0.115 * y[:, 11 + i]))
            )
            put(shoulder, clavicle)
            put(upper, chest)
            A = pos[upper]
            wrist = origin + mv(bow, state[side][:, :3, 3])
            palm = bow @ state[side][:, :3, :3]
            if i:
                orient = (
                    rot(1, -0.38 * T(1 - ramp(10, 17)) - 0.34 * relax)
                    @ bow
                    @ rot(1, 0.31 * T(ramp(12, 18) * (1 - ramp(19, 23))))
                    @ bow.transpose(1, 2)
                )
                diff = mv(bow, state["Right"][:, :3, 3] - state["nock"])
                wrist = (
                    wrist
                    + mv(bow, T(loose))
                    + (mv(orient, diff) - diff) * transfer[:, None]
                    + relax[:, None] * T([-0.07, 0.064, -0.023])
                )
                palm = orient @ palm
                pole = t.stack([-1 + 0.43 * m, -0.64 + 1.18 * m, -0.14 - 0.82 * m], 1)
            else:
                pole = t.stack([1 + m * 0, -0.57 + 0.24 * m, -0.35 + 0.05 * m], 1)
            axis = hat(wrist - A)
            dist = norm(wrist - A)
            tan = hat(t.linalg.cross(axis, pole))
            phi = 0.54 * y[:, 13 + i, None]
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
            cost += sq((dist - 0.368).relu() / 0.00048) + sq(
                (0.102 - dist).relu() / 0.003
            )
            cost += sq((L - dst) / 0.30) + sq(
                ((L * dst).sum(1).neg() + 0.79).relu() / 0.016
            )
            radial = (L * palm[:, :, 2]).sum(1)
            cost += sq((radial.abs() - 0.43).relu() / 0.023)
            cost += (
                smooth(E, 0.07, 0.013)
                + smooth(G[upper], 0.24, 0.072)
                + smooth(fore_rot, 0.24, 0.08)
                + smooth(palm, 0.24, 0.08)
            )
            cost += sq((0.17 - norm(E - pos["UpperChest"])).relu() / 0.004)
            for c, r in [
                (head, 0.167),
                (pos["Neck"], 0.113),
                (pos["Chest"], 0.158),
                (pos["UpperChest"], 0.133),
            ]:
                cost += sq((r - distance(c, E, wrist)).relu() / 0.003)
            if i:
                cost += sq(((E[:, 1] - A[:, 1] - 0.077) * m) / 0.052)
                cost += sq((E[:, 2] - A[:, 2] + 0.085).relu() * m / 0.035)
                cost += sq((wrist[:, 0] + 0.114).relu() * m / 0.01)
            else:
                for a1 in (0.18, 0.4, 0.62, 0.85):
                    sample = wrist + (E - wrist) * a1
                    for k in ("lower", "upper"):
                        cost += sq(
                            (0.050 - distance(sample, nock, points[k])).relu() / 0.003
                        )
                cost += sq((0.34 - dist[:, 0]).relu() * m / 0.012)
            details.append(
                (dist[:, 0], (L * dst).sum(1), radial, norm(pos[hand] - wrist)[:, 0])
            )
        if final:
            return pos, G, origin, bow, points, details
        cost.backward()
        return cost

    solver.step(run)
    with t.no_grad():
        pos, G, origin, bow, points, details = run(True)
    for side, (length, dot, radial, drift) in zip(SIDES, details):
        print(
            side,
            "d",
            round(float(length.min()), 4),
            round(float(length.max()), 4),
            "bend",
            round(float(t.rad2deg(dot.clamp(-1, 1).acos()).max()), 1),
            int(dot.argmin()),
            "side",
            round(float(t.rad2deg(radial.abs().max().asin())), 1),
            "error mm",
            round(float(drift.max()) * 1000, 3),
            int(drift.argmax()),
        )
    print(
        "bow",
        origin.numpy()[[0, 12, 24, 36, 48, 86, 102]].round(3),
        "nock",
        points["nock"][48].numpy().round(3),
    )
    return (
        {k: v.numpy() for k, v in pos.items()},
        {k: v.numpy() for k, v in G.items()},
        origin.numpy(),
        bow.numpy(),
        {k: v.numpy() for k, v in points.items()},
    )


def continuous(q):
    return (
        q * np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(1) < 0, -1, 1)])[:, None]
    )


def solve(doc, arr):
    events = observations()
    B = profile(doc, arr)
    rig = json.loads((BASE / "motion429/rig.json").read_bytes())
    parents = {k: v["parent"] for k, v in rig["bones"].items()}
    data = design()
    P, D = legs(B)
    pos, G, origin, bow, points = optimize(B, parents, P, D, data)
    draw, op, free, loose, ref, back, states = data
    G["Root"] = np.tile(np.eye(3), (len(F), 1, 1))
    grasp = grip.solve(doc, arr)
    q = {}
    for k in rig["core"]:
        if k in G:
            p = parents[k]
            world = G[k] @ B[k][:3, :3]
            if p:
                world = (G[p] @ B[p][:3, :3]).transpose(0, 2, 1) @ world
            q[k] = continuous(R.from_matrix(world).as_quat())
        elif k.startswith("Left"):
            q[k] = np.tile(grasp["Left"][k], (len(F), 1))
        else:
            start = R.from_quat(grasp["Right"][k])
            end = R.from_quat(grasp["Open"][k])
            q[k] = continuous(
                (
                    start * R.from_rotvec(op[:, None] * (start.inv() * end).as_rotvec())
                ).as_quat()
            )
    check(len(q) == 53, "Unexpected joint count")
    for k, r in q.items():
        check(abs((r[48] * r[78]).sum()) > 1 - 1e-9, "Idle seam " + k)
    # Carry the arrow from the right hand. From seating to separation its
    # axis coincides with the bow's guide. Projectile travel belongs to gameplay.
    arrow = points["nock"].copy()
    axis = bow[:, :, 2].copy()
    for i in np.where(free > 0)[0]:
        state = states[i]
        change = G["RightHand"][i] @ state["Right"][:3, :3].T
        arrow[i] = pos["RightHand"][i] + change @ (
            state["nock"]
            - state["Right"][:3, 3]
            + np.array([0.005, -0.0079, -0.011]) * (1 - ramp(19, 23)[i])
        )
        axis[i] = change[:, 2]
    info = dict(
        origin=origin,
        rotation=bow,
        draw=draw,
        release=op,
        nock=points["nock"],
        upper=points["upper"],
        lower=points["lower"],
        arrow_nock=arrow,
        arrow_tip=arrow + grip.LENGTH * axis,
        arrow_visible=F <= 85,
    )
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
            **{k: v[sl] for k, v in info.items()},
            **curves,
        )
    np.savez(OUT / "world.npz", **pos, **info)
    (OUT / "events.json").write_text(
        json.dumps(
            {
                k: dict(
                    source=events[k]["source"],
                    window=events[k]["window"],
                    anchor=events[k]["anchor"],
                    target_keys=CLIPS[k],
                )
                for k in CLIPS
            },
            indent=2,
        ),
        encoding="utf8",
    )
    return clips


def inspect(doc, arr, samples=(0, 9, 17, 19, 22, 24, 36, 48, 84, 85, 87, 94, 102)):
    from motion434_screen import fk, skin_mesh
    from motion432_fist import tile_view
    from PIL import Image, ImageDraw

    clips = [dict(np.load(OUT / (k + ".npz"))) for k in CLIPS]
    q = {
        k: np.concatenate([s[k][int(i > 0) :] for i, s in enumerate(clips)])
        for k in clips[0]
    }
    m, delta = fk(doc, arr, q)
    names, x, n, c, faces, j, w = skin_mesh(doc, arr)
    coords = dict(np.load(OUT / "world.npz"))
    error = max(
        np.linalg.norm(m[k][:, :3, 3] - v, axis=1).max()
        for k, v in coords.items()
        if k in m
    )
    peak = {
        k: float(
            np.degrees(
                (R.from_quat(q[k][1:]) * R.from_quat(q[k][:-1]).inv()).magnitude()
            ).max()
        )
        for k in m
        if k in q
    }
    print(
        "FK max m",
        error,
        "rot peak",
        sorted(peak.items(), key=lambda p: -p[1])[:9],
        flush=True,
    )
    (OUT / "kinematics.json").write_text(
        json.dumps(
            dict(
                fk_max_m=float(error),
                local_peak_delta_degrees=peak,
                samples=list(samples),
            ),
            indent=2,
        ),
        encoding="utf8",
    )
    sheet = Image.new("RGB", (336 * 4, 196 * len(samples)), (12, 16, 24))
    dr = ImageDraw.Draw(sheet)
    for row, i in enumerate(samples):
        transform = np.stack([delta[k][i, :3] for k in names])
        mat = np.einsum("ntij,nt->nij", transform[j], w)
        v = np.einsum("nij,nj->ni", mat[:, :, :3], x) + mat[:, :, 3]
        normal = np.einsum("nij,nj->ni", mat[:, :, :3], n)
        verts = [v]
        normals = [normal]
        cols = [c]
        indices = [faces]
        for k, (p, color, idx) in grip.geometry(q["draw"][i]).items():
            if k in ("shaft", "tip", "fletching"):
                if not q["arrow_visible"][i]:
                    continue
                ray = unit(q["arrow_tip"][i] - q["arrow_nock"][i])
                z = unit(np.cross([0, 1, 0], ray))
                basis = np.column_stack([z, np.cross(ray, z), ray])
                p = (p - grip.mechanism(q["draw"][i])["nock"]) @ basis.T + q[
                    "arrow_nock"
                ][i]
            else:
                p = p @ q["rotation"][i].T + q["origin"][i]
            pts = p[idx]
            N = unit(np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0]))
            indices.append(
                sum(map(len, verts)) + np.arange(len(pts) * 3).reshape(-1, 3)
            )
            verts.append(pts.reshape(-1, 3))
            normals.append(np.repeat(N, 3, axis=0))
            cols.append((color[idx].reshape(-1, 3).clip(0, 1) ** 0.4545) * 255)
        V, N, C, idx = map(np.concatenate, (verts, normals, cols, indices))
        for col, yaw in enumerate([0, -90, 180, 90]):
            ax = rotate("y", yaw)
            im = tile_view(
                (V - [0, 1.01, 0.2]) * 0.185 / 3.73,
                N,
                (None, idx, C),
                ax[:, 0],
                ax[:, 2],
                np.zeros(3),
            )
            sheet.paste(im, (336 * col, 196 * row))
            dr.text((336 * col + 8, 196 * row + 8), str(i), fill="white")
        sheet.crop((0, 0, sheet.width, (row + 1) * 196)).save(OUT / "views.png")


def contacts(doc, arr, samples=F):
    from motion434_screen import fk, skin_mesh
    from motion430_fist import crossing
    from collections import Counter

    clips = [dict(np.load(OUT / (k + ".npz"))) for k in CLIPS]
    q = {
        k: np.concatenate([s[k][int(i > 0) :] for i, s in enumerate(clips)])
        for k in clips[0]
    }
    m, delta = fk(doc, arr, q)
    names, x, n, c, faces, j, w = skin_mesh(doc, arr)
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    report = {}
    for i in samples:
        transform = np.stack([delta[k][i, :3] for k in names])
        mat = np.einsum("ntij,nt->nij", transform[j], w)
        v = np.einsum("nij,nj->ni", mat[:, :, :3], x) + mat[:, :, 3]
        state = grip.mechanism(q["draw"][i])
        arrow = unit(q["arrow_tip"][i] - q["arrow_nock"][i])
        ortho = unit(np.cross([0, 1, 0], arrow))
        local = (v - q["origin"][i]) @ q["rotation"][i]

        def test(p, idx, body):
            lo, hi = p.min(0), p.max(0)
            selected = np.arange(len(faces))
            for axis in np.argsort(hi - lo):
                coord = body[faces[selected], axis]
                selected = selected[
                    (coord.min(1) <= hi[axis]) & (coord.max(1) >= lo[axis])
                ]
                if not len(selected):
                    return {}
            if not selected.size:
                return {}
            a = p[idx]
            b = body[faces[selected]]
            low, high = a.min(1), a.max(1)
            small, big = b.min(1), b.max(1)
            found = Counter()
            for k0 in range(0, len(small), 192):
                sl = slice(k0, k0 + 192)
                ii, jj = np.where(
                    ((small[sl, None, :] <= high) & (big[sl, None, :] >= low)).all(2)
                )
                if not len(ii):
                    continue
                ii += k0
                aa = a[jj] * 1000
                bb = b[ii] * 1000
                hit = crossing(aa, bb) | crossing(bb, aa)
                found.update(labels[faces[selected[ii[hit]], 0]].tolist())
            return dict(found)

        for k, (p, _, idx) in grip.geometry(q["draw"][i]).items():
            body = local
            if k in ("shaft", "tip", "fletching"):
                if not q["arrow_visible"][i]:
                    continue
                basis = np.column_stack([ortho, np.cross(arrow, ortho), arrow])
                body = (v - q["arrow_nock"][i]) @ basis
                p = p - state["nock"]
            elif k in ("upper", "lower"):
                ray = unit(state[k] - state["nock"])
                basis = np.column_stack([[1, 0, 0], np.cross(ray, [1, 0, 0]), ray])
                body = (local - state["nock"]) @ basis
                p = (p - state["nock"]) @ basis
            hits = test(p, idx, body)
            if hits:
                report.setdefault(k, {})[int(i)] = hits
    print({k: list(v) for k, v in report.items()}, flush=True)
    (OUT / "crossings.json").write_text(
        json.dumps(dict(samples=list(map(int, samples)), crossings=report), indent=2),
        encoding="utf8",
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--views", action="store_true", help="Review existing NPZ without solving"
    )
    parser.add_argument(
        "--contacts",
        action="store_true",
        help="Check tool vs fitting surface and shoe soles on existing NPZ",
    )
    args = parser.parse_args()
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428 control")
    if args.contacts:
        contacts(doc, arr)
    if args.views:
        inspect(doc, arr)
    if not args.contacts and not args.views:
        solve(doc, arr)
