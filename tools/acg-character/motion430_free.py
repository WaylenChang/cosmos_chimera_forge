"""Hand intent for 428 free actions. Keep the elbow and wrist centres fixed."""

import csv
import json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import lsq_linear

import motion429_hands as audit
from motion429_rig import require

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = BASE / "motion430/free"
EXTRA = {
    "climb_idle",
    "climb_move",
    "moveset_switch",
    "moveset_forced_switch",
    "revive_ally",
}
# Finger base curl, intermediate curl, distal curl, fan, opposition and thumb flexion.
SHAPE = {
    "loose": (13, 22, 10, 2, 16, 13),
    "balance": (9, 13, 6, 6, 10, 9),
    "scull": (4, 7, 4, 1, 20, 9),
    "brush": (5, 10, 5, 3, 12, 8),
    "offer": (10, 14, 6, 4, 10, 10),
    "brace": (3, 5, 3, 8, 6, 5),
    "cup": (22, 32, 14, 3, 27, 16),
    "ready": (24, 43, 20, 1, 24, 20),
    "close": (37, 60, 31, 0, 30, 25),
    "hook": (17, 63, 34, 2, 14, 18),
    "point": (43, 73, 38, 1, 30, 23),
    "beckon": (35, 53, 26, 2, 18, 18),
    "display": (4, 6, 3, 10, 7, 8),
    "rest": (17, 26, 14, 1, 20, 14),
}


# Each row is a rest pose, a loaded pose, and the target palm facing.
def intent(k, side):
    active = side == "Right"
    if k in ("command_attack", "command_point"):
        return ("ready", "point", "down") if active else ("loose", "ready", "in")
    if k == "command_overload":
        return ("loose", "display", "out")
    if k == "command_recall":
        return ("offer", "beckon", "up") if active else ("loose", "rest", "in")
    if k.startswith("pet_"):
        if not active and k == "pet_xs":
            return ("loose", "cup", "up")
        if active or k == "pet_xl":
            return ("loose", "brush", "down")
        return ("rest", "balance" if k == "pet_s" else "loose", "in")
    if k in ("idle", "idle_long", "talk_idle"):
        return ("loose", "rest", "in")
    if k == "walk":
        return ("loose", "rest", "in")
    if k == "run":
        return ("ready", "close", "in")
    if k in ("sneak_move", "sneak_idle", "crouch_move"):
        return ("loose", "balance", "balance")
    if k.startswith(("roll_dodge", "crouch_roll")):
        return ("balance", "cup", "in")
    if k.startswith(("jump", "crouch_jump")):
        return ("ready", "balance", "balance")
    if k.startswith(("swim", "dive")):
        return ("brush", "scull", "water")
    if k.startswith("fly"):
        return ("loose", "balance", "balance")
    if k.startswith("climb"):
        return ("brace", "hook", "out")
    if k.startswith("moveset_"):
        return ("loose", "cup", "in")
    if k == "victory":
        return ("loose", "display", "out") if not active else ("loose", "ready", "in")
    if k in ("getup", "defeated", "knockdown"):
        return ("loose", "brace", "down")
    if k == "revive_ally":
        return ("loose", "brace", "down")
    if k in ("stagger", "dodge_miss", "hit_react"):
        return ("ready", "balance", "in")
    if k == "talk_gesture":
        return ("loose", "offer", "offer")
    if k == "sup_self":
        return ("loose", "brush", "chest")
    if k == "sup_ally":
        return ("loose", "display", "out")
    if k == "summon":
        return ("cup", "display", "out")
    if k == "recall":
        return ("balance", "cup", "in")
    raise ValueError(k)


def phase(k, t, side, world):
    x = t / t[-1]

    def ease(x):
        u = np.clip(x, 0, 1)
        return u * u * (3 - 2 * u)

    def pulse(a, b, c, d):
        return ease((x - a) / (b - a)) * (1 - ease((x - c) / (d - c)))

    if k.startswith("command_"):
        c = (14 if k == "command_overload" else 10) / 30 / t[-1]
        return pulse(0.07, c - 0.04, c + 0.13, 0.97)
    if k.startswith("pet_"):
        return pulse(0.08, 0.35, 0.72, 0.96) * (0.96 + 0.04 * np.cos(4 * np.pi * x))
    if k in ("idle", "idle_long", "talk_idle", "sneak_idle", "fly_idle"):
        return 0.20 + 0.12 * np.sin(2 * np.pi * x)
    if k.startswith("climb"):
        if k == "climb_idle":
            return 0.93 + 0.05 * np.cos(2 * np.pi * x)
        # Close fingers on a planted hand. The character root also travels.
        speed = np.linalg.norm(
            np.gradient(world[side + "Hand"][:, :3, 3], t, axis=0), axis=1
        )
        return np.clip(
            1 - gaussian_filter1d(speed, 1.3) / max(0.1, speed.max()), 0.1, 0.98
        )
    if k in (
        "walk",
        "run",
        "crouch_move",
        "sneak_move",
        "fly_move",
        "swim_move",
        "swim_idle",
        "dive_move",
        "dive_idle",
    ):
        z = world[side + "Hand"][:, 2, 3] - world["Hips"][:, 2, 3]
        f = (z - z.min()) / max(0.025, np.ptp(z))
        return 0.42 + 0.5 * f
    if k == "defeated":
        return pulse(0, 0.17, 0.32, 0.66)
    if k == "getup":
        return pulse(0, 0.12, 0.25, 0.59)
    if k == "knockdown":
        return pulse(0.05, 0.35, 0.5, 0.90)
    if k == "victory":
        return pulse(0.15, 0.33, 0.77, 0.94)
    if k.startswith(("jump", "crouch_jump")):
        y = world["Hips"][:, 1, 3]
        return 0.25 + 0.72 * (y - y.min()) / max(0.02, np.ptp(y))
    return pulse(0.06, 0.37, 0.6, 0.96)


def facing(mode, s):
    return {
        "in": [-s, -0.12, 0.03],
        "out": [-s * 0.1, -0.04, 1],
        "down": [-s * 0.08, -1, 0.02],
        "up": [-s * 0.12, 1, 0.06],
        "offer": [-s * 0.53, 0.72, 0.48],
        "balance": [-s * 0.62, -0.78, 0],
        "chest": [0, -0.1, -1],
        "water": [0, -1, -0.3],
    }[mode]


def axis_rotation(q, a):
    # Swing-twist decomposition with continuity near the principal angle boundary.
    c = q.as_quat()
    dot = np.sum(c[:, :3] * a, axis=1)
    ang = np.unwrap(2 * np.arctan2(dot, c[:, 3]))
    ang -= 2 * np.pi * np.round(np.median(ang) / (2 * np.pi))
    return q * R.from_rotvec(-a * ang[:, None]), ang


def digits(side, s, bind, start, peak, weight):
    n = len(weight)
    params = (
        np.array(SHAPE[start])
        + (np.array(SHAPE[peak]) - np.array(SHAPE[start])) * weight[:, None]
    )
    result = {}
    for d, digit in enumerate(audit.DIGITS):
        for j, part in enumerate(audit.LINKS):
            k = side + digit + part
            if d == 0:
                if j == 0:
                    # Thumb starts on the radial side. Oppose toward the index pad.
                    rot = R.from_euler(
                        "xy",
                        np.column_stack((s * params[:, 4], s * (params[:, 5] * 0.47))),
                        degrees=True,
                    )
                else:
                    rot = R.from_euler(
                        "z",
                        -s * params[:, 5:6] * (0.65 if j == 1 else 0.43),
                        degrees=True,
                    )
            else:
                curl = params[:, j] * [0.81, 0.94, 1.06, 1.16][d - 1]
                spread = (
                    params[:, 3] * [0.64, 0.16, -0.23, -0.8][d - 1]
                    if j == 0
                    else np.zeros(n)
                )
                if peak == "point" and d == 1:
                    curl = (1 - weight) * np.array(SHAPE[start])[j] * 0.81 + weight * [
                        2.0,
                        3.0,
                        2.0,
                    ][j]
                    spread *= 1 - weight
                rot = R.from_euler(
                    "zy", np.stack([-s * curl, -s * spread], axis=1), degrees=True
                )
            parent = side + digit + audit.LINKS[j - 1] if j else side + "Hand"
            result[k] = (bind[parent].inv() * rot * bind[k]).as_quat()
    return result


def forearm(tracks, world, bind, inv, side, s, k, w, mode):
    lower, hand = side + "LowerArm", side + "Hand"
    upper = side + "UpperArm"
    n = len(w)
    a = tracks.get((hand, "translation"))
    if a is None:
        a = np.tile((inv[lower] @ np.linalg.inv(inv[hand]))[:3, 3], (n, 1))
    a = bind[lower].apply(a)
    a /= np.linalg.norm(a, axis=1)[:, None]

    def diff(key):
        return R.from_matrix((world[key] @ inv[key])[:, :3, :3])

    upper_pose = diff(upper)
    b = upper_pose.inv() * diff(lower)
    swing, base = axis_rotation(b, a)
    hand_pose = diff(lower).inv() * diff(hand)
    # Bound wrist swing, moving longitudinal rotation up the forearm.
    ws, _ = axis_rotation(hand_pose, a)
    rv = ws.as_rotvec()
    rv *= np.minimum(1, np.radians(24) / np.maximum(1e-9, np.linalg.norm(rv, axis=1)))[
        :, None
    ]
    if mode in ("out", "down", "up", "chest"):
        rv *= 1 - 0.52 * w[:, None]
    if k in ("command_point", "command_attack") and side == "Right":
        rv *= 1 - 0.85 * w[:, None]
    rv = gaussian_filter1d(rv, 1.05, axis=0, mode="nearest")
    ws = R.from_rotvec(rv)
    default = diff(hand).apply([0, -1, 0])
    target = np.tile(facing(mode, s), (n, 1))
    if mode in ("in", "balance", "out", "chest", "water"):
        target = diff("UpperChest").apply(target)
    blend = (0.19 + 0.78 * w)[:, None]
    if mode == "in":
        blend[:] = (
            0.57 if k in ("run", "command_attack", "command_point", "recall") else 0.25
        )
    if k.startswith("command_"):
        blend = np.maximum(0.72, blend)
    if k in ("walk", "idle", "idle_long", "talk_idle"):
        blend[:] = 0.12
    if mode == "water":
        blend[:] = 0.18
    to = (upper_pose * swing).inv().apply(target * blend + default * (1 - blend))
    start = ws.apply([0, -1, 0])
    proj = to - a * np.sum(to * a, axis=1)[:, None]
    c = np.sum(start * proj, axis=1)
    v = np.sum(np.cross(start, proj) * a, axis=1)
    # Track the palm target continuously, penalizing large twist and acceleration.
    # A target parallel to the forearm gives no useful roll information.
    angle = np.unwrap(np.arctan2(v, c))
    angle -= 2 * np.pi * np.round(np.median(angle) / (2 * np.pi))
    q = np.clip(np.linalg.norm(proj, axis=1), 0, 1)
    D = np.diff(np.eye(n), axis=0)
    D2 = np.diff(D, axis=0)
    A = np.vstack([np.diag(q), 0.25 * np.eye(n), 1.12 * D, 1.05 * D2])
    rhs = np.r_[
        q * np.clip(angle, -1.78, 1.78),
        0.25 * np.clip(base, -1.2, 1.2),
        np.zeros(len(D) + len(D2)),
    ]
    if k in (
        "walk",
        "run",
        "idle",
        "idle_long",
        "talk_idle",
        "crouch_move",
        "sneak_move",
        "swim_move",
        "swim_idle",
        "fly_move",
        "fly_idle",
        "dive_move",
        "dive_idle",
        "climb_move",
        "climb_idle",
    ):
        A = np.vstack((A, 8 * (np.eye(n)[0] - np.eye(n)[-1])))
        rhs = np.r_[rhs, 0]
    roll = lsq_linear(A, rhs, bounds=(-1.64, 1.64)).x
    fore = swing * R.from_rotvec(a * roll[:, None])
    require(
        np.max(np.linalg.norm(fore.apply(a) - b.apply(a), axis=1)) < 1e-6,
        "forearm moved hand",
    )
    return {
        lower: (bind[upper].inv() * fore * bind[lower]).as_quat(),
        hand: (bind[lower].inv() * ws * bind[hand]).as_quat(),
    }


def solve(doc, arr):
    order, inv, patches = audit.rig(doc, arr)
    bind = {k: R.from_matrix(np.linalg.inv(m)[:3, :3]) for k, m in inv.items()}
    with (BASE / "motion429/queue.csv").open(encoding="utf-8-sig") as f:
        wanted = {r["clip"] for r in csv.DictReader(f) if r["route"] == "free"} | {
            "chr_" + k for k in EXTRA
        }
    changes = {}
    report = []
    for name, t, tracks in audit.clips(doc, arr, order):
        if name not in wanted:
            continue
        k = name[4:]
        world = audit.pose(doc["nodes"], order, tracks, len(t))
        local = {}
        purposes = {}
        for side, s in zip(audit.SIDES, [1, -1]):
            start, peak, mode = intent(k, side)
            purposes[side] = [start, peak, mode]
            w = phase(k, t, side, world)
            local.update(digits(side, s, bind, start, peak, w))
            local.update(forearm(tracks, world, bind, inv, side, s, k, w, mode))
        recorded = tracks | {(b, "rotation"): q for b, q in local.items()}
        modified = audit.pose(doc["nodes"], order, recorded, len(t))
        out = {}
        hand_metrics = audit.measure(
            name, t, recorded, modified, order, inv, patches, out
        )
        for h in hand_metrics:
            side = h["side"]
            bone = side + "Hand"
            gap = np.linalg.norm(
                modified[bone][:, :3, 3] - world[bone][:, :3, 3], axis=1
            ).max()
            require(gap < 0.00001, name + " wrist drift")
            hand_metrics_row = {
                key: float(val) if isinstance(val, np.floating) else val
                for key, val in h.items()
            }
            report.append(
                dict(
                    **hand_metrics_row,
                    intent=purposes[side],
                    wrist_drift_mm=float(gap * 1000),
                )
            )
        changes[name] = local
    require(set(changes) == wanted, "missing action")
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "screen.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    return changes


if __name__ == "__main__":
    _, doc, arr = audit.read(BASE / "astraArt18/fitting/motion429/amemori_sumiha.glb")
    changes = solve(doc, arr)
    print("Free and situational previews", len(changes))
