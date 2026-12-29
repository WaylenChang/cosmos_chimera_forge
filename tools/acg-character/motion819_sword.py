"""Brace the dull ridge of the greatsword with an open left palm."""

from motion818_brace import (
    h,
    np,
    grips,
    world,
    chest,
    tr,
    quat,
    unit,
    phase,
    ease,
    two_links,
    rot,
    balance,
    triangle,
    basis,
    swing,
)
from scipy.spatial.transform import Rotation as R
from motion819_glove import hand_cloud, profile, surface

STEM = "sword_2h"
SIDES = ("Left", "Right")


def open_hand(q, b):
    for finger in ("Thumb", "Index", "Middle", "Ring", "Little"):
        parent = "LeftHand"
        for j, seg in enumerate(("Proximal", "Intermediate", "Distal")):
            name = "Left" + finger + seg
            mount = b[parent][:3, :3].T @ b[name][:3, :3]
            if finger == "Thumb" and j == 0:
                mount = R.from_euler("zx", [14, 7], degrees=True).as_matrix() @ mount
            elif j == 0:
                mount = (
                    R.from_euler(
                        "zx",
                        [
                            {"Index": 3, "Middle": 1, "Ring": -1, "Little": -3}[finger],
                            -1.8,
                        ],
                        degrees=True,
                    ).as_matrix()
                    @ mount
                )
            q[name][:] = R.from_matrix(mount).as_quat()
            parent = name


def flat(tilt, bank=0):
    # Local X is the normal to the blade. Y runs from pommel to tip.
    return R.from_euler("zy", [-tilt, bank], degrees=True).as_matrix() @ np.array(
        [[0, 0, -1], [0, 1, 0], [1, 0, 0.0]]
    )


def contact(s, k, q, station, tilt, z, bank=0):
    cloud = hand_cloud(s, q, 0, side="Left")
    H = flat(tilt, bank)
    p = np.array([0.0, station, z])
    parts = {}
    for name, points in cloud.items():
        xyz = points @ H.T + p
        x, y, w = xyz.T
        depth = x + surface(s, k, y, w)
        half, width = profile(s, k, y)
        parts[name] = np.array(
            [np.nanmax(depth), np.nanmin(width - abs(w)), np.nanmax(abs(w))]
        )
    p[0] = -max(v[0] for v in parts.values()) - 0.00045
    return (p, H), parts


def direction(angle):
    return rot("z", np.rad2deg(angle) - 90) @ rot("y", angle * 0 - 90)


def solve(q, origin, M, sock, poles):
    W = world(q, h.b)
    C, B = chest(q)
    for j, d in enumerate(SIDES):
        upper, lower, palm = [d + v for v in ("UpperArm", "LowerArm", "Hand")]
        a, e, x = [W[v][1] for v in (upper, lower, palm)]
        p, H = sock[j]
        goal = origin + M @ p - a
        reach = np.linalg.norm(goal, axis=1)
        assert reach.max() < 0.37209, (d, reach.max())
        u, v = two_links(e - a, x - e, goal, B @ poles[j])
        hand = M @ H
        link = h.b[lower][:3, :3].T @ (h.b[palm][:3, 3] - h.b[lower][:3, 3])
        fore = swing(hand @ link, v) @ hand
        bone = h.b[lower][:3, 3] - h.b[upper][:3, 3]
        up = (
            basis(u, v)
            @ basis(np.tile(bone, (len(u), 1)), np.tile([0.0, 0.0, 1.0], (len(u), 1)))[
                0
            ].T
            @ h.b[upper][:3, :3]
        )
        q[upper] = quat(tr(W[d + "Shoulder"][0]) @ up)
        q[lower] = quat(tr(up) @ fore)
        q[palm] = quat(tr(fore) @ hand)
    q.update(rotation=M, origin=origin)


def fit(q, com, left, right):
    W = world(q, h.b)
    C, B = chest(q)
    i = 48
    # Search inclination and depth only. Keep the projected center fixed.
    ang, dep = np.meshgrid(np.arange(-20.0, 49.0, 1.0), np.arange(0.166, 0.316, 0.004))
    a, depth = np.radians(ang.ravel()), dep.ravel()
    M = direction(a)
    origin = -M @ com
    origin[:, 2] += depth
    cost = ((depth - 0.246) * 10) ** 2 + ((a - 0.48) * 2.25) ** 2
    poles = []
    pivot = None
    for j, (d, (p, H)) in enumerate(zip(SIDES, [left, right])):
        A = B[i].T @ (W[d + "UpperArm"][1][i] - C[i])
        sign = 1 - 2 * j
        best = np.full_like(cost, 1e10)
        saved = np.zeros_like(origin)
        roll = np.zeros_like(depth)
        for x in [0.0] if not j else range(-180, 180, 5):
            G = rot("y", np.array([x]))[0]
            P = origin + M @ (G @ p)
            f = M @ (G @ H)[:, 1]
            ray = P - A
            reach = np.linalg.norm(ray, axis=1)
            pole = np.array([sign * 0.74, -0.95, -0.22]) - 1.67 * f
            u, v = two_links(
                np.broadcast_to([0.0, -0.184, 0.0], ray.shape),
                np.broadcast_to([0.0, -0.188096, 0.0], ray.shape),
                ray,
                pole,
            )
            E = A + u
            bend = np.arccos(np.clip((unit(v) * f).sum(1), -1, 1))
            safe = sign * E[:, 0] + 0.77 * np.maximum(0.0, E[:, 2] - 0.07)
            # Keep the guard ahead of the hilt-side forearm and the palm
            # on the rear face. Allow both elbows to open beside the ribs.
            loss = (
                np.maximum(0, reach - 0.358) ** 2 * 3e6
                + np.minimum(safe - 0.168, 0) ** 2 * 3e4
                + np.minimum(P[:, 2] - 0.108, 0) ** 2 * 2e4
                + np.maximum(E[:, 1] - 0.055, 0) ** 2 * 680
                + np.minimum(E[:, 2] + 0.035, 0) ** 2 * 720
                + np.maximum(E[:, 2] - depth + 0.06, 0) ** 2 * 8000
                + bend**2 * 3.2
                + np.maximum(0, bend - 0.97) ** 2 * 120
                + np.minimum(0, v[:, 2] - 0.025) ** 2 * 300
            )
            win = loss < best
            roll[win] = x
            saved[win] = pole[win]
            best[win] = loss[win]
        if d == "Left":
            saved[:, 0] += 0.38
        poles.append(saved)
        cost += best
        if j:
            pivot = roll
    idx = cost.argmin()
    G = rot("y", np.array([pivot[idx]]))[0]
    a, dep = a[idx], depth[idx]
    return a, dep, [left, (G @ right[0], G @ right[1])], [p[idx] for p in poles]


def apply(s):
    h.b = h.source.b = s.b
    init = None
    for mode in ("guard", "block", "parry"):
        k = "chr_def_sword_2h_" + mode
        q = s.read(k)
        open_hand(q, s.b)
        if init is None:
            com = balance(STEM, triangle(s.kit(499)["parts"][s.track(k)["held"]]))
            left, _ = contact(s, k, q, 0.605, 6.5, -0.006)
            g = grips(q)["Right"]
            init = fit(q, com, left, (g[0][0], g[1][0]))
        angle, depth, sockets, poles = init
        t = phase(q)
        C, B = chest(q)
        hold = ease(t, 0, 8) * (1 - ease(t, t[-1] - 9, t[-1]))
        impact = ease(t, 7, 12) * (1 - ease(t, 13, 21)) if mode != "guard" else t * 0
        a = angle + impact * (0.077 if mode == "parry" else 0.027) - 0.036 * (1 - hold)
        M = B @ direction(a)
        origin = C + B[:, :, 2] * (depth - 0.016 * impact)[:, None] - M @ com
        origin -= B[:, :, 1] * (0.006 * (1 - hold))[:, None]
        W = world(q, s.b)
        # Absorb the recoil in depth. Keep the mass on the sternum normal.
        for d, (p, _) in zip(SIDES, sockets):
            ray = origin + M @ p - W[d + "UpperArm"][1]
            n = B[:, :, 2]
            front = (ray * n).sum(1)
            side = ray - n * front[:, None]
            allowed = np.sqrt(np.maximum(0, 0.364**2 - (side * side).sum(1)))
            origin -= n * np.maximum(0, front - allowed)[:, None]
        solve(q, origin, M, sockets, poles)
        s.put(k, q)
    return init
