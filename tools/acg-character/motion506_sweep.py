"""506. A single hammer sweep from rear-view landmarks using 428 rest offsets."""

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
CLIP = "chr_atk_axe_hammer_2h_sweep"
F = np.arange(36)


def plan():
    from scipy.interpolate import PchipInterpolator

    samples = json.loads((BASE / "motion486/landmarks.json").read_bytes())["events"][
        CLIP
    ][0]
    check(samples["source"] == "video_105", "Sweep reference changed")
    mapping = {46: 2, 55: 6, 70: 12, 77: 16, 83: 18, 88: 21, 101: 26, 113: 31}
    obs = {
        p["frame"]: {k: np.array(v["xy"]) for k, v in p["points"].items()}
        for p in samples["observations"]
    }
    pelvis = np.array([obs[i]["pelvis"][1] for i in mapping])
    fall = (pelvis - pelvis.min()) / np.ptp(pelvis)
    run = np.array([(obs[i]["tool_end"] - obs[i]["grip_area"])[0] for i in mapping])
    check((run[:4] > 0).all() and (run[5:7] < 0).all(), "Direction")
    keys = [0, *mapping.values(), 35]

    def track(a):
        return PchipInterpolator(keys, a)(F)

    y = track([0.791, *(0.829 - 0.089 * fall), 0.792])
    from scipy.ndimage import gaussian_filter1d

    y = gaussian_filter1d(y, 1.02)
    lift = track([0, 0, 2, 4, 9, 13, 18, 16, 6, 0])
    turn = track([-9, -17, -26, -28, -12, 8, 26, 32, 13, 0])
    x = track(
        [-0.02, -0.051, -0.062, -0.051, -0.021, 0.018, 0.057, 0.058, 0.031, 0.005]
    )
    z = track([0, -0.004, -0.01, -0.009, 0.012, 0.028, 0.032, 0.023, 0.008, 0.002])
    lean = track([10, 12, 7, 8, 10, 20, 17, 13, 9, 8])
    spin = track([-23, -34, -47, -54, -24, 23, 59, 60, 28, 6])
    data = np.column_stack([x, y, z, turn, lean, spin, lift])
    # Screen right is the actor's right in this rear view. The camera clock
    # gives a swing order but no shaft yaw in depth.
    heading = track([-72, -100, -121, -129, -82, -23, 29, 59, 14, -25])
    elev = track([16, 4, -4, -9, -3, 0, 4, 9, 28, 36])
    tilt = track([48, 55, 62, 67, 72, 74, 71, 60, 36, 19])
    hx = track(
        [-0.342, -0.419, -0.461, -0.46, -0.301, -0.048, 0.333, 0.403, 0.208, -0.04]
    )
    hz = track([0.224, 0.162, 0.049, 0.022, 0.295, 0.398, 0.259, 0.144, 0.311, 0.369])
    hy = track([1.016, 0.943, 1.062, 1.031, 1.051, 0.985, 1.003, 1.045, 1.142, 1.13])
    return data, np.column_stack([hx, hy, hz, heading, elev, tilt])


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
        plant = np.array([s * 0.201, d[1] + 0.0018, 0.083 if s == 1 else -0.093])
        orient = rotate("y", 22 if s == 1 else -23)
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
            pole = rotate("y", 24 if s == 1 else -24)[:, 2]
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
        put("Head", rot(1, 0.36 * spin) @ rot(0, 0.38 * lean + 0.04))
        head = pos["Head"] + mv(G["Head"], T([0, 0.065, 0.005]))
        cost = sq(y) + smooth(y, 1.2, 0.57)
        center = target[:, :3] + y[:, 10:13] * T([0.053, 0.062, 0.061])
        heading = target[:, 3] * np.pi / 180 + 0.22 * y[:, 13]
        up = target[:, 4] * np.pi / 180 + 0.17 * y[:, 14]
        tilt = target[:, 5] * np.pi / 180 + 0.22 * y[:, 15]
        handle = rot(1, heading) @ rot(0, np.pi / 2 - up) @ rot(1, tilt)
        origin = center - prop.MID * handle[:, :, 1]
        elevation = 0 * up
        cost += smooth(center, 0.125, 0.043) + smooth(handle, 0.53, 0.26)
        for d in [-0.158, -0.09, 0.0, 0.10, 0.25, 0.41]:
            middle = center + d * handle[:, :, 1]
            cost += sq((0.19 - norm(middle - head)).relu() / 0.002)
            for k in ("Chest", "Spine", "UpperChest", "Hips"):
                cost += sq((0.174 - norm(middle - pos[k])).relu() / 0.002)
        face = origin + mv(handle, T(prop.face()))
        cost += sq((face[18] - T([0.0, 1.07, 1.173])) / 0.004)
        cost += sq((0.60 - face[:, 1]).relu() / 0.004)
        cost += sq((heading[18] + 0.49) / 0.055) + sq((tilt[18] - 1.31) / 0.035)
        cost += (
            sq((up - 0.14) / 0.135)
            + sq((tilt - 1.17) / 0.215)
            + sq((0.77 - handle[18, 0, 2]).relu() / 0.012)
        )
        cost += sq((0.29 - face[19, 0]).relu() / 0.01) + sq(
            (face[17, 0] + 0.3).relu() / 0.01
        )
        travel = face[19] - face[17]
        cost += sq((hat(travel) - handle[18, :, 2]) / 0.031)
        cost += sq((hat(face[18] - face[17]) - handle[18, :, 2]) / 0.09)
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
                [elevation * 0 + s, -0.77 + 0.18 * elevation, -0.48 + 0.2 * elevation],
                1,
            )
            pole = mv(rot(1, spin), pole)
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
            # Chest and arm volumes measured in the 428 rest mesh.
            delta = G["UpperChest"].transpose(1, 2)
            entry = mv(delta, A - pos["UpperChest"])
            along = mv(delta, U)
            proxies = T(
                [
                    [s * 0.058, -0.012, 0.045],
                    [s * 0.085, -0.012, 0.031],
                    [s * 0.071, 0.014, 0.036],
                    [s * 0.068, -0.058, 0.021],
                    [s * 0.064, -0.012, -0.015],
                ]
            )
            radius = T([0.064, 0.056, 0.057, 0.055, 0.062])
            span = (
                ((proxies - entry[:, None]) * along[:, None])
                .sum(-1)
                .clamp(0.065, 0.179)
            )
            dist_to_arm = norm(
                entry[:, None] + span[..., None] * along[:, None] - proxies
            ).squeeze(-1)
            cost += sq((radius + 0.039 - dist_to_arm).relu() / 0.0014)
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
            cost += sq((0.865 - (L * dst).sum(1)).relu() / 0.014)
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
        OUT / (CLIP + ".npz"),
        time=times,
        hip=hip,
        origin=origin,
        rotation=hammer,
        **q,
    )
    np.savez(OUT / "sweep_world.npz", **pos, origin=origin, rotation=hammer)
    return {CLIP: (times, hip, q)}


if __name__ == "__main__":
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "Expected 428")
    solve(doc, arr)
