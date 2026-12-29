"""817. Release the blade outside the rolling shield and articulate defensive wrists."""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
from motion810_blades import HANDS, world, matrix, quat, tr, mv, unit, swing
from motion812_blades import ease


def turn(axis, degrees):
    return Rotation.from_rotvec(axis * np.radians(degrees)[:, None]).as_matrix()


def separate(q, b):
    # The 815 right roll lifted the shield over the sword to avoid the floor.
    # Make room on both sides using the rotating shoulder line. The shield
    # has much less room to open before its lower rim contacts the ground.
    W = world(q, b)
    outward = unit(W["RightUpperArm"][1] - W["LeftUpperArm"][1])
    t = np.arange(len(q["time"])) / 4
    w = ease(t, 15.5, 25) - ease(t, 31, 39)
    for side, angle in [("Right", 55), ("Left", -12)]:
        parent = W[side + "Shoulder"][0]
        key = side + "UpperArm"
        arm = unit(W[side + "Hand"][1] - W[key][1])
        # Clear the torso as the rim passes the shoulder, then yield to
        # the floor before the hand reaches the bottom of its arc.
        bend = w * angle
        if side == "Left":
            bend -= 9 * (ease(t, 21, 25) - ease(t, 26, 28.5))
        d = turn(unit(np.cross(arm, outward)), bend)
        q[key][w > 0] = quat(tr(parent) @ d @ W[key][0])[w > 0]


def dot(x, y):
    return (x * y).sum(1)


def length(x):
    return np.linalg.norm(x, axis=1)


def wrist(W, side):
    H, P = W[side + "Hand"]
    return np.degrees(
        np.arccos(dot(unit(P - W[side + "LowerArm"][1]), H[:, :, 1]).clip(-1, 1))
    )


def defend(q, b, r, table):
    W = world(q, b)
    t = np.arange(len(q["time"])) / 4
    w = ease(t, 0, 7) * (1 - ease(t, t[-1] - 8, t[-1]))
    single = r["stem"] in ("sword_1h", "dagger_wand_1h")
    heavy = r["family"] == "heavy"
    changed = False
    for side, prefix in HANDS:
        angle = wrist(W, side)
        if angle.max() < 42:
            continue
        u, l, h = [side + i for i in ("UpperArm", "LowerArm", "Hand")]
        U, A = W[u]
        L, E = W[l]
        H, P = W[h]
        upper, lower = E - A, P - E
        a, c = length(upper), length(lower)
        # A circular handle permits a palm to roll around its longitudinal
        # axis while preserving thumb direction and station. Keep world
        # mounts and non-circular stocks fixed during elbow adjustment.
        if heavy:
            axis, origin = q["rotation"][:, :, 1], q["origin"]
        elif single and side == "Right":
            T = np.asarray(table["mount"]).reshape(4, 4).T
            axis, origin = H @ T[:3, 1], P + H @ T[:3, 3]
        else:
            axis, origin = None, P

        def solve(roll):
            if axis is not None:
                B = turn(axis, roll)
                palm = B @ H
                goal = origin + mv(B, P - origin)
            else:
                palm, goal = H, P
            d = goal - A
            n = unit(d)
            dist = length(d)
            limit = np.maximum(a + c - 0.003, length(P - A))
            span = np.minimum(dist, limit)
            x = (span**2 + a**2 - c**2) / (2 * span)
            y = np.sqrt(np.maximum(0, a * a - x * x))
            shoulder = swing(P - A, d)
            pole = mv(shoulder, upper)
            pole = unit(pole - n * dot(pole, n)[:, None])
            # Change the elbow plane gently on its reach circle. Keep a
            # soft angular limit so the arm cannot swivel over the shoulder.
            f = palm[:, :, 1]
            delta = -np.degrees(
                np.arctan2(dot(np.cross(pole, f), n), 1.03 - dot(f, pole))
            )
            correction = gaussian_filter1d(40 * np.tanh(delta / 40), 3)
            pole = mv(turn(n, correction * w), pole)
            elbow = x[:, None] * n + y[:, None] * pole
            fore = n * span[:, None] - elbow
            cost = np.degrees(np.arccos(dot(unit(fore), f).clip(-1, 1))) ** 2
            cost += 0.055 * roll**2 + 2.2e6 * np.maximum(0, dist - limit) ** 2
            return cost, elbow, fore, palm, shoulder

        roll = np.zeros_like(w)
        if axis is not None:
            # Compare a continuous family of turns, then smooth in native
            # time before re-solving. Both the weapon and wrist constrain
            # reach. The shaft itself does not rotate on two-hand guards.
            candidates = np.arange(-110, 111, 10)
            costs = np.stack([solve(np.full_like(w, d))[0] for d in candidates])
            roll = gaussian_filter1d(candidates[costs.argmin(0)].astype(float), 5) * w
        _, up, lo, palm, B = solve(roll)
        U2 = swing(mv(B, upper), up) @ B @ U
        L2 = swing(mv(B, lower), lo) @ B @ L
        if axis is not None:
            # Share palm roll with the forearm so the wrist carries flexion.
            link = b[l][:3, :3].T @ (b[h][:3, 3] - b[l][:3, 3])
            natural = swing(palm @ link, lo) @ palm
            around = Rotation.from_matrix(natural @ tr(L2)).as_rotvec()
            angle = dot(around, unit(lo))
            delta = gaussian_filter1d(np.degrees(np.unwrap(angle)), 3)
            delta -= 360 * np.round(delta[0] / 360)
            L2 = turn(unit(lo), w * delta) @ L2
        active = w > 0
        for key, frame in [
            (u, tr(W[side + "Shoulder"][0]) @ U2),
            (l, tr(U2) @ L2),
            (h, tr(L2) @ palm),
        ]:
            q[key][active] = quat(frame)[active]
        changed = True
    return changed


def apply(s):
    for k, r in s.menu.items():
        roll = (
            r.get("mode") == "roll"
            and r.get("direction") == "right"
            and r["stem"] in ("sword_shield_guard", "axe_1h")
        )
        defense = (
            r.get("mode") in ("guard", "block", "parry") and r["family"] != "unarmed"
        )
        if not (roll or defense):
            continue
        q = s.edits.get(k)
        if q is None:
            q = s.read(k)
        if roll:
            separate(q, s.b)
        elif not defend(q, s.b, r, s.track(k)):
            continue
        if k not in s.edits:
            s.put(k, q)
