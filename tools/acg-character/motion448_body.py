"""Fresh 448 archery from 447 event cues. Read 428 binds, never sampled clips.

The paths are original, not recorded 3-D coordinates. A common ready stance
branches into explicit line, fan and elevated shots. Arrow splitting and any
secondary landing effects belong to gameplay after the authored spawn event.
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
from motion443_body import continuous
import motion439_grip as grip

OUT = BASE / "motion448/body"
KEYS = {
    "chr_wpn_bow_idle": (60, None),
    "chr_atk_bow_line": (26, 12),
    "chr_atk_bow_cone": (28, 13),
    "chr_atk_bow_arc": (30, 15),
}
CLIPS = {}
count = 0
for key, (size, fx) in KEYS.items():
    CLIPS[key] = (count, count + size - 1)
    count += size
F = np.arange(count)
SIDES = ("Left", "Right")


def observations():
    data = json.loads((BASE / "motion447/windows.json").read_bytes())
    check(data["actor_sha256"] == MODEL, "Actor mismatch")
    for k, (n, event) in KEYS.items():
        v = data["catalog"][k]
        check(
            n == v["keys"]
            and v["spawn_fx"] == event
            and abs(v["seconds"] - (n - 1) / 30) < 1e-7,
            "Event mismatch",
        )
    events = json.loads((BASE / "motion447/observations.json").read_bytes())["events"]
    for k, anchor in zip(KEYS, (787, 810, 61, 14)):
        check(
            events[k]["anchor"] == anchor and events[k]["spawn_fx"] == KEYS[k][1],
            "Unreviewed observation",
        )
    return events


def landmarks():
    data = json.loads((BASE / "motion447/landmarks.json").read_bytes())["events"]
    by_source = {}
    for k, studies in data.items():
        for study in studies:
            frames = {o["frame"]: o["segments"] for o in study["observations"]}
            by_source[k, study["source"]] = frames
    return by_source


def plan():
    obs = landmarks()

    def bow_angle(key, source, frame_id):
        return next(
            d["screen_deg"]
            for name, d in obs[key, source][frame_id].items()
            if "bow_high" in name
        )

    # These are silhouette priors, not recovered world roll. The near-horizontal
    # projected bow is moderated to leave space for the character's clavicle.
    idle_cant = 0.81 * (
        90
        - np.median(
            [bow_angle("chr_wpn_bow_idle", "akkala", k) for k in (780, 790, 801)]
        )
    )
    line_after = 0.82 * (90 - bow_angle("chr_atk_bow_line", "akkala", 810))
    transverse = 0.79 * (
        90 - min(bow_angle("chr_atk_bow_cone", "power_shot", k) for k in (55, 59))
    )
    fan_shot = 90 - bow_angle("chr_atk_bow_cone", "power_shot", 61)
    arc = obs["chr_atk_bow_arc", "fiery_rain"]
    check(
        {8, 12, 14, 18, 25}.issubset(arc)
        and {222, 231, 241, 244, 252}.issubset(obs["chr_atk_bow_arc", "arc_shot"]),
        "Arc evidence changed",
    )
    # XYZ and yaw of hips, pitch forward around fixed world X, upper body
    # yaw and bank, then target yaw, elevation and bow cant, all in degrees.
    ready = [0.001, 0.8, 0.012, -49, 1, -61, 1, 2, 2, idle_cant]
    idle1 = [0.002, 0.803, 0.013, -49.4, 1.3, -61.5, 1, 2.3, 2.4, idle_cant + 0.4]
    idle2 = [-0.001, 0.798, 0.011, -48.8, 0.9, -60.7, 0.85, 1.85, 1.7, idle_cant - 0.4]
    profiles = [
        {0: ready, 4: ready, 18: idle1, 30: ready, 44: idle2, 55: ready, 59: ready},
        {
            0: ready,
            4: [0, 0.793, 0.014, -51, 2, -63, 1, 1.6, 1.5, 41],
            9: [0, 0.808, 0.021, -55, 0, -69, 1, 1, 0.8, 40],
            12: [0.001, 0.807, 0.023, -55, 0, -69, 1, 1, 0.8, 40],
            16: [0.002, 0.804, 0.023, -54, 0.8, -67, 1, 1, 0, line_after],
            25: [0.002, 0.8, 0.013, -49, 2, -58, 0, 4, -6, 50],
        },
        {
            0: ready,
            6: [-0.013, 0.744, -0.005, -55, 10, -63, 4, 0, -2, 61],
            10: [-0.02, 0.708, -0.011, -58, 16, -67, 6, 0, -3, transverse],
            13: [-0.015, 0.714, 0.033, -59, 14, -70, 6, 1, -2, fan_shot],
            17: [-0.006, 0.725, 0.05, -56, 13, -69, 5, 3, -5, 60],
            27: [0.002, 0.77, 0.019, -48, 6, -56, 2, 6, -11, 50],
        },
        {
            0: ready,
            5: [0.024, 0.746, 0.041, -53, -7, -66, 2, 2, 16, 30],
            10: [0.070, 0.783, 0.103, -57, -23, -69, 3, 2, 37, 13],
            13: [0.098, 0.755, 0.141, -58, -31, -71, 3, 2, 45, 10],
            15: [0.121, 0.715, 0.176, -58, -31, -72, 3, 2, 46, 10],
            18: [0.116, 0.719, 0.170, -58, -29, -71, 3, 2, 44, 11],
            24: [0.050, 0.759, 0.075, -55, -17, -64, 1, 2, 28, 19],
            29: [0.002, 0.789, 0.005, -49, -4, -58, 1, 4, 8, 24],
        },
    ]
    poses = []
    draw = []
    opening = []
    settle = []
    tension = []
    events = []
    visible = []
    for (n, fx), profile0 in zip(KEYS.values(), profiles):
        u = np.arange(n)
        poses.append(
            PchipInterpolator(list(profile0), list(profile0.values()), axis=0)(u)
        )

        def ramp(a, b):
            f = np.clip((u - a) / (b - a), 0.0, 1.0)
            return f * f * (3 - 2 * f)

        load = np.zeros(n) if fx is None else ramp(1, fx - 3)
        opening.append(
            np.zeros(n)
            if fx is None
            else np.interp(u, [fx - 3, fx - 2, fx - 1, fx], [0, 0.4, 0.7, 1])
        )
        draw.append((0.81 + 0.19 * load) * (1 if fx is None else 1 - ramp(fx - 2, fx)))
        settle.append(np.zeros(n) if fx is None else ramp(fx + 1, n - 1))
        tension.append(
            0.65 + 0.35 * load
            if fx is None
            else (0.65 + 0.35 * load) * (1 - ramp(fx, fx + 8))
        )
        events.append(np.zeros(n, bool) if fx is None else u == fx)
        visible.append(np.ones(n, bool) if fx is None else u < fx)
    return tuple(
        np.concatenate(v)
        for v in (poses, draw, opening, settle, tension, events, visible)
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
        ankle = np.array([s * 0.138, d[1] + 0.0018, s * 0.174])
        orient = rotate("y", -31 if s == 1 else -65)
        toe = ankle + orient @ (e - d)
        for pos, rot in zip(P["Hips"], D["Hips"]):
            hip = pos + rot @ (a - B["Hips"][:3, 3])
            axis = unit(ankle - hip)
            length = np.linalg.norm(ankle - hip)
            check(abs(la - lb) < length < la + lb, "Leg reach")
            pole = rotate("y", -31 if s == 1 else -67)[:, 2]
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


def optimize(B, parents, P, D, design):
    t.set_num_threads(1)
    poses, draw, op, back, hold, _, _ = design
    states = [grip.mechanism(float(d), float(r)) for d, r in zip(draw, op)]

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

    valid = T([float(i not in (60, 86, 114)) for i in F[1:]])

    def smooth(x, v, a):
        d = (x[1:] - x[:-1]).reshape(len(F) - 1, -1)
        return sq(d * valid[:, None] / v) + sq(
            (d[1:] - d[:-1]) * (valid[1:] * valid[:-1])[:, None] / a
        )

    def distance(p, a, b):
        v = b - a
        s = ((p - a) * v).sum(-1, keepdim=True) / (v * v).sum(-1, keepdim=True).clamp(
            min=1e-8
        )
        return norm(p - a - v * s.clamp(0, 1))

    R0 = T(poses[:, [7, 8, 9, 5, 4, 6]]) * np.pi / 180
    m = T(hold)
    relax = T(back)
    idx = F.copy()
    idx[:60] = 0
    idx[[60, 86, 114]] = 0
    flex = T(np.clip((poses[:, 8] - 15) / 32, 0, 1))
    fan = T(np.clip((poses[:, 9] - 40.5) / 27, 0, 1) * ((F >= 86) & (F <= 113)))
    hand_sweep = T(
        PchipInterpolator(
            [0, 98, 100, 104, 109, 113, 114, 143], [0, 0, 0.13, 0.77, 1, 0.9, 0, 0]
        )(F)
    )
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
    x = t.zeros((len(F), 15), dtype=t.float64, requires_grad=True)
    solver = t.optim.LBFGS(
        [x], history_size=24, max_iter=400, line_search_fn="strong_wolfe"
    )

    def run(final=False):
        solver.zero_grad()
        y = x[idx]
        yaw, elev, roll, spin, lean, bank = (
            R0 + y[:, 3:9] * T([0.103, 0.098, 0.16, 0.11, 0.06, 0.075])
        ).unbind(1)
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
                rot(0, lean * w)
                @ rot(1, hip_yaw * (1 - w) + spin * w)
                @ rot(2, bank * w),
            )
        chest = G["UpperChest"]
        put("Neck", rot(0, lean * 0.85 - elev * 0.13) @ rot(1, 0.49 * spin))
        put("Head", rot(0, lean * 0.33 - elev * 0.53) @ rot(1, 0.13 * spin))
        # Place the grip relative to the moving rib cage. Reaching upward
        # uses the rib cage and scapula together instead of stretching a hand.
        ref = t.stack(
            [
                -0.149 + 0.064 * fan + 0.045 * relax,
                0.178 + 0.105 * flex + 0.015 * fan - 0.092 * relax,
                0.486 + 0.017 * m - 0.022 * flex + 0.025 * fan,
            ],
            1,
        )
        origin = pos["UpperChest"] + mv(
            rot(0, lean), ref + y[:, :3] * T([0.055, 0.065, 0.048])
        )
        head = pos["Head"] + mv(G["Head"], T([0, 0.065, 0.005]))
        points = {k: origin + mv(bow, state[k]) for k in ("nock", "lower", "upper")}
        nock = points["nock"]
        cost = sq(y[:, :9]) + sq(y[:, 9:]) * 0.22 + smooth(y, 1.15, 0.45)
        cost += (
            sq((yaw - R0[:, 0]) * m / 0.037)
            + sq((elev - R0[:, 1]) * m / 0.028)
            + sq((roll - R0[:, 2]) * m / 0.044)
        )
        anchor = t.stack(
            [-0.164 - 0.02 * fan, -0.067 - 0.026 * flex, 0.086 - 0.078 * m], 1
        )
        cost += sq(
            (nock - head - mv(rot(0, lean), anchor))
            * m[:, None]
            / T([0.024, 0.04, 0.044])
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
        # The low string crosses the clavicle on a strongly rolled bow.
        # Cover the actual 428 anterior shoulder envelope, including the fold.
        for local, radius in [
            ([0.110, 0.072, 0.010], 0.080),
            ([0.076, 0.044, 0.043], 0.075),
            ([0.12, 0.065, -0.014], 0.068),
        ]:
            centre = pos["UpperChest"] + mv(chest, T(local))
            cost += sq(
                (radius - distance(centre, nock, points["lower"])).relu() / 0.0017
            )
        details = []
        for i, (side, s) in enumerate(zip(SIDES, [1, -1])):
            shoulder, upper, fore, hand = [
                side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            ]
            clavicle = (
                chest
                @ rot(1, (-0.095 if i == 0 else -0.04) + 0.195 * y[:, 9 + i])
                @ rot(2, (0.05 + 0.12 * flex + 0.135 * y[:, 11 + i]) * s)
            )
            put(shoulder, clavicle)
            put(upper, chest)
            A = pos[upper]
            wrist = origin + mv(bow, state[side][:, :3, 3])
            palm = bow @ state[side][:, :3, :3]
            if i:
                wrist = wrist + mv(
                    rot(0, lean), relax[:, None] * T([-0.05, 0.064, -0.029])
                )
                wrist = wrist + hand_sweep[:, None] * T([-0.086, -0.172, 0.043])
                palm = (
                    rot(0, 0.48 * hand_sweep)
                    @ rot(1, -0.25 * relax - 0.23 * hand_sweep)
                    @ palm
                )
                pole = mv(
                    rot(0, lean),
                    t.stack([-0.61 + 0.08 * m, 0.33 + 0.12 * m, -0.88 - 0.02 * m], 1),
                )
            else:
                pole = mv(
                    rot(0, lean),
                    t.stack([1 + m * 0, -0.49 + 0.20 * m, -0.26 + 0.05 * m], 1),
                )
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
            cost += smooth(clavicle.transpose(1, 2) @ G[upper], 0.112, 0.066)
            cost += smooth(G[upper].transpose(1, 2) @ fore_rot, 0.112, 0.06)
            cost += smooth(fore_rot.transpose(1, 2) @ palm, 0.11, 0.062)
            if not i:
                # Preserve the bow arm on the same side of the string plane
                # throughout the cant and snap, including intermediate keys.
                for shoulder_point, limit in [(A, 0.062), (E, 0.054)]:
                    signed = ((shoulder_point - nock) * bow[:, :, 0]).sum(1)
                    cost += sq((limit - signed).relu() / 0.0015)
                for f0 in (0.0, 0.28, 0.54, 0.8, 1.0):
                    centre = A + f0 * (E - A)
                    cost += sq(
                        (0.061 - distance(centre, nock, points["lower"])).relu() / 0.002
                    )
            if i:
                cost += sq(
                    (((E - A) * rot(0, lean)[:, :, 1]).sum(1) - 0.068) * m / 0.052
                )
                cost += sq(
                    (((E - A) * rot(0, lean)[:, :, 2]).sum(1) + 0.085).relu()
                    * m
                    / 0.035
                )
                cost += sq((wrist[:, 0] + 0.114).relu() * m / 0.01)
            else:
                for a1 in (0.12, 0.24, 0.4, 0.62, 0.85):
                    sample = wrist + (E - wrist) * a1
                    for k in ("lower", "upper"):
                        cost += sq(
                            (0.051 - distance(sample, nock, points[k])).relu() / 0.002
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
        "FX axes",
        bow.numpy()[[72, 99, 129], :, 2].round(3),
        "nock",
        points["nock"][[72, 99, 129]].numpy().round(3),
    )
    return (
        {k: v.numpy() for k, v in pos.items()},
        {k: v.numpy() for k, v in G.items()},
        origin.numpy(),
        bow.numpy(),
        {k: v.numpy() for k, v in points.items()},
    )


def solve(doc, arr):
    events = observations()
    B = profile(doc, arr)
    rig = json.loads((BASE / "motion429/rig.json").read_bytes())
    parents = {k: v["parent"] for k, v in rig["bones"].items()}
    data = plan()
    P, D = legs(B, data[0])
    pos, G, origin, bow, points = optimize(B, parents, P, D, data)
    _, draw, op, _, _, effects, visible = data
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
    info = dict(
        origin=origin,
        rotation=bow,
        draw=draw,
        release=op,
        nock=points["nock"],
        upper=points["upper"],
        lower=points["lower"],
        arrow_nock=points["nock"],
        arrow_tip=points["nock"] + grip.LENGTH * bow[:, :, 2],
        arrow_visible=visible,
        spawn_fx=effects,
    )
    for k, v in {**q, **info, **pos}.items():
        check(np.allclose(v[[59, 60, 86, 114]], v[0], atol=1e-7), "Entry mismatch " + k)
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
                    source="motion447/landmarks.json",
                    observed_frames={
                        source: sorted(v)
                        for (name, source), v in landmarks().items()
                        if name == k
                    },
                    window=events[k]["window"],
                    anchor=events[k]["anchor"],
                    fx=events[k]["spawn_fx"],
                    target_keys=CLIPS[k],
                )
                for k in CLIPS
            },
            indent=2,
        ),
        encoding="utf8",
    )
    return clips


def inspect(
    doc, arr, samples=(0, 18, 65, 70, 72, 84, 92, 97, 99, 112, 119, 124, 127, 129, 140)
):
    from motion434_screen import fk, skin_mesh
    from motion432_fist import tile_view
    from PIL import Image, ImageDraw

    clips = [dict(np.load(OUT / (k + ".npz"))) for k in CLIPS]
    q = {k: np.concatenate([s[k] for i, s in enumerate(clips)]) for k in clips[0]}
    m, delta = fk(doc, arr, q)
    names, x, n, c, faces, j, w = skin_mesh(doc, arr)
    coords = dict(np.load(OUT / "world.npz"))
    error = max(
        np.linalg.norm(m[k][:, :3, 3] - v, axis=1).max()
        for k, v in coords.items()
        if k in m
    )
    peak = {
        k: max(
            float(
                np.degrees(
                    (
                        R.from_quat(part[k][1:]) * R.from_quat(part[k][:-1]).inv()
                    ).magnitude()
                ).max()
            )
            for part in clips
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
    q = {k: np.concatenate([s[k] for i, s in enumerate(clips)]) for k in clips[0]}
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
