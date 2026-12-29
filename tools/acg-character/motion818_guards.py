"""Center the uniform shell centroid in the moving sternum frame on 817E."""

import base64
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion810_blades import world, quat, matrix, mv, tr, swing, unit, HANDS
from motion817_carry import mount, blend
from motion812_blades import ease
from motion812_blades_check import triangle
from motion815_mobile import paired


def center(parts):
    f = np.concatenate([triangle(p) for p in parts])
    area = np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1)
    return np.average(f.mean(1), axis=0, weights=area)


def geo(s, r, t, side, head):
    cam = r["camera"]
    if cam == 446:
        slot = round(t[0]["draw"] * 32)
        return center(
            [
                dict(p, position=p["positions"][slot])
                for n, p in s.kit(cam)["geometry"].items()
                if n in ("grip", "limbs")
            ]
        ), 1
    if cam == 613:
        return center([head[side.lower()]]), 1
    if cam == 548 and r.get("variant"):
        name = {"short": "dagger", "medium": "axe"}.get(r["variant"], r["variant"])
        part = json.JSONDecoder().raw_decode(s.js.split("shield794=", 1)[1])[0][name]
    else:
        part = s.kit(cam)["parts"][t.get("profile", t["held"])]
    axis = (
        2
        if cam in (609, 612, 619) or t["held"] in ("sidearm", "revolver", "gun")
        else 1
    )
    return center([part]), axis


def pose(t, W, side):
    if isinstance(t, list):
        from scipy.spatial.transform import Slerp

        n = np.arange(len(t))
        u = np.arange(4 * (len(t) - 1) + 1) / 4
        return Slerp(n, R.from_quat([v["q"] for v in t]))(
            u
        ).as_matrix(), np.column_stack(
            [np.interp(u, n, c) for c in np.array([v["p"] for v in t]).T]
        )
    if "mount" in t:
        T = np.asarray(t["mount" if side == "Right" else "left_mount"]).reshape(4, 4).T
        H, P = W[side + "Hand"]
        return H @ R.from_matrix(T[:3, :3]).as_matrix(), P + H @ T[:3, 3]
    path = np.asarray(t["pose"])
    return matrix(path[:, 3:]), path[:, :3]


def norm(x):
    return np.linalg.norm(x, axis=1)


def dot(a, b):
    return np.sum(a * b, axis=1)


def arm(ray, forward, down, a=0.1836, c=0.1881):
    axis = unit(ray)
    size = np.clip(norm(ray), 0.025, a + c - 1e-8)
    d = (a * a - c * c + size * size) / (2 * size)
    pole = down - 2.5 * forward
    pole = unit(pole - axis * dot(pole, axis)[:, None])
    upper = axis * d[:, None] + pole * np.sqrt(np.maximum(0, a * a - d * d))[:, None]
    return upper, axis * size[:, None] - upper


def stance(slots, shoulders, axis, depth, sign):
    # Pose the entire grip assembly. The shaft or bore lies in the XY
    # plane of the chest by construction. Its roll is still free.
    angle, roll, z = np.meshgrid(
        np.arange(-80, 91, 10.0),
        np.arange(-180, 180, 12.0),
        np.arange(0.155, 0.371, 0.015),
    )
    angle, roll, z = angle.ravel(), roll.ravel(), z.ravel()
    M = (
        R.from_euler(
            "z", angle[:, None] + (180 if sign < 0 else 0), degrees=True
        ).as_matrix()
        @ R.from_euler(
            "z" if axis == 1 else "y", -90 if axis == 1 else 90, degrees=True
        ).as_matrix()
        @ R.from_euler(
            "y" if axis == 1 else "z", roll[:, None], degrees=True
        ).as_matrix()
    )
    cost = ((z - depth) * 20) ** 2 + ((angle - sign * 20) * 0.010) ** 2
    for side, (p, H) in slots.items():
        goal = M @ p
        goal[:, 2] += z
        ray = goal - shoulders[side]
        f = M @ H[:, 1]
        down = np.array([-0.58 if side == "Right" else 0.58, -1, -0.14])
        u, v = arm(ray, f, down)
        cost += (
            1e8 * np.maximum(0, norm(ray) - 0.365) ** 2
            + 1e4 * np.minimum(0, goal[:, 2] - 0.070) ** 2
        )
        cost += (
            20 * norm(unit(v) - f) ** 2
            + 0.45 * norm(unit(u) - down) ** 2
            + 100 * np.maximum(0, u[:, 1]) ** 2
        )
    i = np.argmin(cost)
    return M[i], z[i]


def solve(q, W, b, side, goal, H, C, w, rescue, stock):
    upper, lower, hand = [side + v for v in ("UpperArm", "LowerArm", "Hand")]
    U, A = W[upper]
    L, E = W[lower]
    P = W[hand][1]
    ray = goal - A
    carrier = C @ C[0].T
    down = C @ np.array([-0.58 if side == "Right" else 0.58, -1, -0.14])
    u, v = arm(
        ray, H[:, :, 1], down * (0.125 if stock else 1), norm(E - A), norm(P - E)
    )
    i = len(w) // 2
    hint = (1 - w[:, None]) * (carrier @ (E[0] - A[0])) + w[:, None] * (
        C @ (C[i].T @ u[i])
    )
    if side == "Left" and rescue:
        hint += C[:, :, 2] * (0.75 * w * (1 - w))[:, None]
    from motion817_carry import two_links

    u, v = two_links(E - A, P - E, ray, hint)
    U2 = swing(carrier @ (E[0] - A[0]), u) @ carrier @ U[0]
    L2 = swing(carrier @ (P[0] - E[0]), v) @ carrier @ L[0]
    link = b[lower][:3, :3].T @ (b[hand][:3, 3] - b[lower][:3, 3])
    free = swing(H @ link, v) @ H
    theta = np.unwrap(dot(R.from_matrix(free @ tr(L2)).as_rotvec(), unit(v)))
    theta -= 2 * np.pi * round(theta[len(theta) // 2] / (2 * np.pi))
    L2 = R.from_rotvec(unit(v) * (w * theta)[:, None]).as_matrix() @ L2
    q[upper] = quat(tr(W[side + "Shoulder"][0]) @ U2)
    q[lower] = quat(tr(U2) @ L2)
    q[hand] = quat(tr(L2) @ H)


def fit(s, k, head=None):
    r = s.menu[k]
    walk = "chr_adv_" + r["stem"] + "_walk"
    q = s.read(k)
    W = world(q, s.b)
    V = world(s.read(walk), s.b)
    C = W["UpperChest"][0] @ s.b["UpperChest"][:3, :3].T
    chest = 0.4 * W["Chest"][1] + 0.6 * W["Neck"][1]
    t = s.track(k)
    f = q["time"] * 30
    e = (s.clips[k].get("extras", {}).get("events30", []) or [f[-1] / 2])[0]
    hold = r["mode"] == "guard"
    w = ease(f, 0, 10 if hold else e - 1) * (
        1 - ease(f, f[-1] - 10 if hold else e + 5, f[-1])
    )
    shock = (ease(f, e, e + 2) - ease(f, e + 2, e + 8)) if not hold else f * 0
    dual = r["camera"] in (612, 613)
    pair = paired(r)
    report = {}
    for side in ("Right", "Left") if dual else ("Right",):
        sides = ("Right", "Left") if pair else (side,)
        mid, axis = geo(s, r, t, side, head)
        M, origin = pose(t, W, side)
        B, o = pose(s.track(walk), V, side)
        slots = {}
        shoulders = {}
        for d in sides:
            H, P = V[d + "Hand"]
            slots[d] = (B[0].T @ (P[0] - o[0]) - mid, B[0].T @ H[0])
            shoulders[d] = C[4 * int(e)].T @ (
                W[d + "UpperArm"][1][4 * int(e)] - chest[4 * int(e)]
            )
        offset = 0.0
        if r["camera"] == 612:
            offset = 0.08 if side == "Right" else -0.08
        if head is not None:
            tri = triangle(head[side.lower()])
            area = (
                norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])).sum() / 2
            )
            offset = (1 if side == "Right" else -1) * 0.022 / area
        for d in shoulders:
            shoulders[d][0] -= offset
        # A long barrel leaves both wrists on the butt side of its center.
        # Bring the butt up beside the head and roll the stock into the hands.
        # The selected plane shares flexion between the two wrists.
        stock = (
            pair
            and axis == 2
            and r["stem"] not in ("smg_2h_line", "rocket_launcher_2h_line")
        )
        if stock:
            rotation = R.from_euler("ZYZ", [-57, 90, 99], degrees=True).as_matrix()
            z = 0.315
        else:
            rotation, z = stance(
                slots,
                shoulders,
                axis,
                (0.345 if side == "Right" else 0.215) if dual else 0.295,
                1 if side == "Right" else -1,
            )
        target = C @ rotation
        if r["mode"] == "parry":
            target = (
                C
                @ R.from_euler("z", shock[:, None] * 7, degrees=True).as_matrix()
                @ rotation
            )
        A = blend(C @ (C[0].T @ M[0]), target, w)
        p = origin + M @ mid
        start = chest + C @ (C[0].T @ (p[0] - chest[0]))
        center = start + w[:, None] * (
            chest
            + C[:, :, 0] * offset
            + C[:, :, 2] * (z - 0.012 * shock)[:, None]
            - start
        )
        for _ in range(12):
            for d, (x, _) in slots.items():
                a = W[d + "UpperArm"][1]
                ray = center + A @ x - a
                center -= unit(ray) * np.maximum(0, norm(ray) - 0.370)[:, None]
        for d, (x, H) in slots.items():
            solve(
                q,
                W,
                s.b,
                d,
                center + A @ x,
                A @ H,
                C,
                w,
                r["stem"] == "rocket_launcher_2h_line",
                stock,
            )
        if not dual and r["family"] == "mobile":
            delta = A @ tr(M)
            # The opposite hand owns the separate chain spool.
            other = t.pop("parts") if r["camera"] == 627 else None
            mount(t, delta, center - A @ mid - mv(delta, origin))
            if other is not None:
                t["parts"] = other
        measured = world(q, s.b)
        F, P = pose(t, measured, side)
        diff = mv(tr(C), P + F @ mid - chest)
        mask = w > 0.999999
        if r["camera"] == 446:
            mask &= np.arange(len(mask)) % 4 == 0
        report[side] = [
            float(norm(diff[mask, :2] - [offset, 0]).max() * 1000),
            float(abs(dot(F[:, :, axis], C[:, :, 2])[mask]).max()),
            float(diff[mask, 2].min()),
            float(diff[mask, 2].max()),
        ]
    return q, report


def apply(s):
    from motion816_stage import catalog

    heads = catalog(s.js, "paired794")[2]
    out = {}
    tables = {}
    for k, r in s.menu.items():
        if (
            r.get("mode") not in ("guard", "block", "parry")
            or r["family"] in ("heavy", "unarmed")
            or r["stem"] in ("sword_shield_guard", "axe_1h")
        ):
            continue
        if r["family"] == "dual":
            table = {}
            for name, head in heads.items():
                q, report = fit(s, k, head)
                table[name] = {
                    side + suffix: base64.b64encode(
                        q[side + suffix].astype("<f4").tobytes()
                    ).decode()
                    for side, _ in HANDS
                    for suffix in ("UpperArm", "LowerArm", "Hand")
                }
                if name == "twin":
                    s.put(k, q)
                out[k + "_" + name] = report
            tables[k] = dict(regular=table, mixed=table)
        else:
            q, out[k] = fit(s, k)
            s.put(k, q)
    i = s.js.index("const arms814=") + len("const arms814=")
    prior, j = json.JSONDecoder().raw_decode(s.js, i)
    assert prior.keys() == tables.keys()
    s.js = s.js[:i] + json.dumps(tables, separators=(",", ":")) + s.js[j:]
    return out
