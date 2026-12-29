"""471. Fit open palms to observed 445 hand axes while keeping the 428 joint centres."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import csv
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.optimize import minimize
from motion445_stage import STAGE, MODEL, OUT as OBS
from motion429_hands import rig, read, clips, pose, check
from motion430_free import phase, intent, facing, axis_rotation
from motion432_extra import unit

OUT = OBS.parent / "motion471"
NAMES = [
    "chr_command_overload",
    "chr_command_recall",
    "chr_sup_self",
    "chr_sup_ally",
    "chr_pet_xs",
]
SIDES = ["Left", "Right"]
SKIP = {
    ("chr_command_recall", "Left"): "resting hand",
    ("chr_sup_self", "Right"): "mounted forearm clearance",
}


def continuous(rot):
    q = rot.as_quat()
    return (
        q
        * np.r_[1, np.cumprod(np.where(np.sum(q[:-1] * q[1:], axis=1) < 0, -1, 1))][
            :, None
        ]
    )


def observed(k):
    view = json.loads((OBS / "views" / (k + ".json")).read_bytes())
    check(view["bare"] and view["clip"] == k, "Need mounted bare hand")
    return {
        b: np.array([f["joints"][b] for f in view["frames"]])
        for b in view["frames"][0]["joints"]
    }


def basis(joints):
    def p(key):
        return joints[key][:, :3]

    x = unit(p("LeftShoulder") - p("RightShoulder"))
    z = unit(np.cross(x, p("UpperChest") - p("Spine")))
    return np.stack([x, np.cross(z, x), z], axis=-1)


def palm(joints, side, inv):
    k = side + "Hand"
    tips = [side + d + "Proximal" for d in ("Index", "Middle", "Ring", "Little")]
    fan = np.stack([joints[b][:, :3] - joints[k][:, :3] for b in tips], axis=1)
    ref = np.array(
        [np.linalg.inv(inv[b])[:3, 3] - np.linalg.inv(inv[k])[:3, 3] for b in tips]
    )
    return R.from_matrix(
        np.array([R.align_vectors(v, ref)[0].as_matrix() for v in fan])
    )


def fit(k, t, tracks, order, doc, inv, joints, side):
    m = len(joints["Root"])
    n = len(t)
    check(m == n - 1 and np.max(np.abs(t - np.arange(n) / 30)) < 1e-6, "Sample map")
    sign = 1 if side == "Left" else -1
    arm, fore, hand = [side + v for v in ("UpperArm", "LowerArm", "Hand")]
    ba, bf, bh = [
        R.from_matrix(np.linalg.inv(inv[v])[:3, :3]) for v in (arm, fore, hand)
    ]
    Q, H = [R.from_quat(tracks[v, "rotation"]) for v in (fore, hand)]

    def observed_delta(key, rotation):
        return float(
            np.rad2deg(
                (R.from_quat(joints[key][:, 3:]) * rotation[:m].inv()).magnitude()
            ).max()
        )

    world = palm(joints, side, inv)
    mode = intent(k[4:], side)[2]
    w = phase(k[4:], np.arange(m) / 30, side, None)
    use = np.flatnonzero(w >= 0.90)
    target = unit(np.array(facing(mode, sign), dtype=float))
    goal = (
        basis(joints) @ target
        if mode in ("out", "chest", "in")
        else np.tile(target, (m, 1))
    )

    def error(p):
        return np.rad2deg(np.arccos((p * goal).sum(1).clip(-1, 1)))

    old = error(world.apply([0, -1, 0]))
    source = next(
        v
        for v in csv.DictReader(
            (OBS.parent / "motion463/facing.csv").read_text().splitlines()
        )
        if v["clip"] == k and v["side"] == side
    )
    check(
        abs(np.median(old[use]) - float(source["median_deg"])) < 0.051, "463 baseline"
    )
    raw = tracks.get(
        (hand, "translation"),
        np.tile(doc["nodes"][order[hand][0]]["translation"], (n, 1)),
    )
    axis = unit(raw)
    check(np.max(np.ptp(axis, axis=0)) < 1e-6, "Animated shaft direction")
    shaft = unit(bf.apply(axis))
    _, roll = axis_rotation(ba * Q * bf.inv(), shaft)
    wrist = bf * H * bh.inv()
    swing, twist = axis_rotation(wrist, shaft)
    rest = swing.as_rotvec()
    hinge = unit(np.cross(shaft, [0, -1, 0]))
    axial = R.from_rotvec(shaft * twist[:, None])
    df = world * wrist[:m].inv()

    def local(x):
        return R.from_rotvec(rest + x[:, 1, None] * hinge) * axial

    def normals(x):
        rot = df * R.from_rotvec(shaft[:m] * x[:m, 0, None]) * local(x)[:m]
        return rot.apply([0, -1, 0])

    skip = SKIP.get((k, side))
    if not skip:
        check(
            observed_delta(fore, Q) < 0.001 and observed_delta(hand, H) < 0.001,
            "Mounted local discrepancy",
        )
    # Keep the 432 roll cap and the 430 posterior wrist swing envelope.
    base = (rest * hinge).sum(1)
    radius = np.sqrt(np.maximum(0, np.deg2rad(24) ** 2 - (rest**2).sum(1) + base**2))
    lower = np.stack([np.minimum(-1.41 - roll, 0), np.minimum(-radius - base, 0)], 1)
    upper = np.stack([np.maximum(1.41 - roll, 0), np.maximum(radius - base, 0)], 1)
    scale = np.r_[w, 0.0]
    bound = np.minimum(scale[:, None] * 1.6, 1) * np.deg2rad([35, 34])
    lower = np.maximum(lower, -bound)
    upper = np.minimum(upper, bound)
    d = np.diff(np.eye(n), axis=0)
    dd = d[1:] - d[:-1]
    v0 = np.stack([roll, base], 1)
    cap = np.maximum(np.deg2rad([12, 7]), abs(d @ v0))

    def obj(vec):
        x = vec.reshape(n, 2)
        normal = normals(x)
        e = (normal - goal) * w[:, None] ** 2
        loss = (e * (normal - goal)).sum()
        grad = np.zeros_like(x)
        for j in [0, 1]:
            dX = np.zeros_like(x)
            dX[:, j] = 1e-6
            grad[:m, j] = ((normals(x + dX) - normal) * e).sum(1) * 1e6
        for e1, op, r in (
            (x, None, np.array([0.14, 0.18])),
            (d @ x, d, np.array([1.18, 1.12])),
            (dd @ x, dd, np.array([2.1, 1.8])),
        ):
            loss += np.sum((e1 * r) ** 2)
            grad += e1 * r * r if op is None else op.T @ (e1 * r * r)
        velocity = d @ (v0 + x)
        over = np.sign(velocity) * np.maximum(0, abs(velocity) - cap)
        loss += 20 * np.sum(over**2)
        grad += 20 * d.T @ over
        return loss * 0.5, grad.ravel()

    x = np.zeros((n, 2))
    if not skip:
        result = minimize(
            obj,
            x.ravel(),
            method="L-BFGS-B",
            jac=True,
            bounds=list(zip(lower.ravel(), upper.ravel())),
            options={"maxiter": 360, "ftol": 1e-11},
        )
        check(result.success, str(result.message))
        x = result.x.reshape(n, 2)
    updated = Q * R.from_rotvec(axis * x[:, 0, None])
    newhand = bf.inv() * local(x) * bh
    changed = {} if skip else {fore: continuous(updated), hand: continuous(newhand)}

    def peak(q):
        return round(float(np.rad2deg((q[1:] * q[:-1].inv()).magnitude()).max()), 3)

    new = error(normals(x))

    def deg(v):
        return float(np.rad2deg(np.max(abs(v))))

    row = dict(
        clip=k,
        side=side,
        policy=skip or "fit",
        samples=n,
        first=int(use[0]),
        last=int(use[-1]),
        before=float(np.median(old[use])),
        after=float(np.median(new[use])),
        before_peak=float(old[use].max()),
        after_peak=float(new[use].max()),
        roll_before=deg(roll),
        roll_after=deg(roll + x[:, 0]),
        wrist_before=deg(swing.magnitude()),
        wrist_after=deg((local(x) * axial.inv()).magnitude()),
        twist=deg(twist),
        fore_step_before=peak(Q),
        fore_step_after=peak(updated),
        hand_step_before=peak(H),
        hand_step_after=peak(newhand),
        mounted_fore_delta_deg=observed_delta(fore, Q),
    )
    check(
        row["roll_after"] <= max(row["roll_before"], np.rad2deg(1.41)) + 0.001,
        "Forearm limit",
    )
    check(row["wrist_after"] <= max(row["wrist_before"], 24) + 0.001, "Wrist limit")
    if changed:
        check(row["after"] < row["before"], "Palm did not improve")
    print(
        k,
        side,
        *(
            round(row[j], 2)
            for j in [
                "before",
                "after",
                "before_peak",
                "after_peak",
                "roll_after",
                "wrist_after",
                "fore_step_before",
                "fore_step_after",
                "hand_step_before",
                "hand_step_after",
            ]
        ),
        flush=True,
    )
    return changed, row


def solve(doc, arr):
    order, inv, _ = rig(doc, arr)
    rows = []
    updates = {}
    OUT.mkdir(exist_ok=True)
    for k, t, tracks in clips(doc, arr, order):
        if k not in NAMES:
            continue
        joints = observed(k)
        change = {}
        for side in SIDES:
            patch, row = fit(k, t, tracks, order, doc, inv, joints, side)
            rows.append(row)
            change.update(patch)
        before = pose(doc["nodes"], order, tracks, len(t))
        clean = {bone: q.astype("<f4") for bone, q in change.items()}
        after = pose(
            doc["nodes"],
            order,
            tracks | {(b, "rotation"): q for b, q in clean.items()},
            len(t),
        )
        for side, row in zip(SIDES, rows[-2:]):
            row["anchor_drift_mm"] = 1000 * max(
                float(
                    np.linalg.norm(
                        after[side + b][:, :3, 3] - before[side + b][:, :3, 3], axis=1
                    ).max()
                )
                for b in ["Shoulder", "UpperArm", "LowerArm", "Hand"]
            )
            check(row["anchor_drift_mm"] < 0.001, "Moved limb centre")
        updates[k] = clean
        np.savez(OUT / (k + ".npz"), time=t, **clean)
    check(set(updates) == set(NAMES), "Missing free action")
    with (OUT / "facing.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return updates


if __name__ == "__main__":
    _, d, a = read(STAGE / MODEL)
    solve(d, a)
