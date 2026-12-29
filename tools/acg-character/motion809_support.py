"""Raise all non-melee weapon guards on the 808B rig, keeping each mounted assembly rigid."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from motion797_travel import profile, m, read, write, quat, rot, tr, mv, step
from motion797_floor import fk

ROOT = Path(__file__).resolve().parents[2] / "Art/_incoming"
BASE = ROOT / "astraArt18/fitting/motion808b"
OUT = ROOT / "motion809/support"
SIDES = ("Right", "Left")


def unit(x):
    return x / np.maximum(1e-12, np.linalg.norm(x, axis=1, keepdims=True))


def swing(a, b):
    a, b = unit(a), unit(b)
    q = np.c_[np.cross(a, b), 1 + (a * b).sum(axis=1)]
    assert np.linalg.norm(q, axis=1).min() > 1e-6
    return Rotation.from_quat(q).as_matrix()


def aim_arm(q, world, side, goal, hand_frame, w):
    upper, lower, hand = [side + s for s in ("UpperArm", "LowerArm", "Hand")]
    u, elbow, h = [world[s][1] for s in (upper, lower, hand)]
    old = elbow - u
    new = goal - u
    a, b = np.linalg.norm(old, axis=1), np.linalg.norm(h - elbow, axis=1)
    d = np.linalg.norm(new, axis=1)
    assert np.all(d <= a + b + 1e-6) and np.all(d > abs(a - b)), (
        side,
        (d - a - b).max(),
        (d - abs(a - b)).min(),
    )
    axis = unit(new)
    # Retain the animated elbow plane at entry. Let the elbow drop outwards
    # as the grip comes up, instead of swinging the whole upper arm across the face.
    pole = old - axis * (axis * old).sum(axis=1, keepdims=True)
    out = np.array([-0.60 if side == "Right" else 0.60, -1, -0.32])
    out = unit(out - axis * (axis * out).sum(axis=1, keepdims=True))
    t = w[:, None]
    pole = unit(unit(pole) * (1 - t) + out * t)
    length = (d * d + a * a - b * b) / (2 * d)
    joint = (
        u
        + axis * length[:, None]
        + np.sqrt(np.maximum(0, a * a - length * length))[:, None] * pole
    )
    up = swing(old, joint - u) @ world[upper][0]
    low = swing(h - elbow, goal - joint) @ world[lower][0]
    q[upper] = quat(tr(world[side + "Shoulder"][0]) @ up)
    q[lower] = quat(tr(up) @ low)
    q[hand] = quat(tr(low) @ hand_frame @ world[hand][0])


def raise_guard(r, q, b, refined=False):
    t = q["time"] * 30
    k = r["clip"]
    tag = r["camera"]
    hold = r["mode"] == "guard"
    e = 30 if hold else r["event"]
    w = step(t, 0, 10 if hold else e - 2) * (
        1 - step(t, 44 if hold else e + 9, r["frames"] - 2)
    )
    shock = 0 * w if hold else step(t, e, e + 3) * (1 - step(t, e + 3, e + 10))
    W = fk(q, b)
    for side in SIDES:
        W.update(fk(q, b, side))
    spine = 0.60 * W["Neck"][1] + 0.40 * W["Chest"][1]
    left, right = [W[s + "Hand"][1] for s in ("Left", "Right")]
    middle = (
        spine + np.c_[0.018 * w, 0.018 * w - 0.017 * shock, 0.268 * w - 0.040 * shock]
    )
    if r["mode"] == "parry":
        middle[:, 0] += 0.058 * (step(t, e - 5, e + 4) - step(t, e + 4, e + 12))
    paired = tag == 612
    single = tag in (546, 605, 628) or (refined and r["held"] == "handle")
    if single or paired:
        A = rot("y", (29 if paired else 48) * w) @ rot("x", -28 * w)
        D = rot("y", -29 * w) @ rot("x", -28 * w) if paired else rot("x", -32 * w)
        goals = {
            "Right": right
            + w[:, None]
            * (middle + [-0.13 if paired else -0.055, -0.008, 0.01] - right),
            "Left": left
            + w[:, None]
            * (
                middle
                + [0.13 if paired else 0.12, 0.045, -0.025 if not paired else 0.018]
                - left
            ),
        }
    else:
        # Preserve the entire distance between hands. Rotate the assembly
        # from the original grip plane to a shallow diagonal across the torso.
        bow = refined and tag == 446
        cord = refined and r["held"] == "sickle"
        # Frame the bow limb, sickle haft or sling grip rather than the air
        # midway between the distant nocking or line-management hands.
        direction = (
            [0.8, 0.09, 0.59]
            if bow
            else ([0.935, -0.17, -0.32] if cord else [1.0, 0.19, 0.16])
        )
        target = unit(np.tile(direction, (len(w), 1)))
        dq = Rotation.from_matrix(swing(left - right, target)).as_rotvec()
        A = D = Rotation.from_rotvec(w[:, None] * dq).as_matrix()
        half = mv(A, (left - right) * 0.5)
        mid = (left + right) / 2
        c = mid + w[:, None] * (middle - mid)
        # Leave clearance between rear stocks and the forward shoulder.
        if tag in (609, 619, 633):
            c[:, 2] += w * 0.042
        if bow:
            c += w[:, None] * np.array([-0.267, -0.153, 0.003])
        elif cord:
            c += w[:, None] * np.array([0.223, -0.084, -0.07])
        goals = {"Right": c - half, "Left": c + half}
    # An indivisible two-hand grip uses the intersection of the two reach
    # spheres. A translation of both grips never changes the contact spacing.
    for _ in range(36 if refined else 20):
        for side in SIDES:
            u, elbow, h = [W[side + x][1] for x in ("UpperArm", "LowerArm", "Hand")]
            span = (
                np.linalg.norm(elbow - u, axis=1)
                + np.linalg.norm(h - elbow, axis=1)
                - 0.003 * w
            )
            v = goals[side] - u
            dist = np.linalg.norm(v, axis=1)
            minimum = (
                np.abs(
                    np.linalg.norm(elbow - u, axis=1)
                    - np.linalg.norm(h - elbow, axis=1)
                )
                + 0.11 * w
            )
            correction = (
                unit(v) * (dist - dist.clip(minimum, span))[:, None]
                if refined
                else unit(v) * np.maximum(0, np.linalg.norm(v, axis=1) - span)[:, None]
            )
            for other in [side] if single or paired else SIDES:
                goals[other] -= correction
    q.update(
        frame=A,
        delta=goals["Right"] - mv(A, right),
        idx=np.arange(len(t)),
        rate=np.array(1),
    )
    for side, M in [("Right", A), ("Left", D)]:
        aim_arm(q, W, side, goals[side], M, w)
        new = fk(q, b, side)[side + "Hand"]
        assert np.max(np.abs(new[1] - goals[side])) < 1e-5, k
        assert np.max(np.abs(new[0] - M @ W[side + "Hand"][0])) < 1e-5
    if not (single or paired):
        assert np.max(abs(mv(A, left) + q["delta"] - goals["Left"])) < 1e-6
    i = 4 * e
    focus = (goals["Left"] + goals["Right"]) / 2 if not single else goals["Right"]
    if refined and tag == 446:
        focus = goals["Left"]
    if refined and r["held"] in ("sickle", "handle"):
        focus = goals["Right"]
    anchor = (focus - spine)[i]
    assert (
        np.isfinite(anchor).all()
        and abs(anchor[0]) < 0.15
        and abs(anchor[1]) < 0.105
        and 0.135 < anchor[2] < 0.43
    ), (k, anchor)
    return dict(
        clip=k,
        frame=e,
        chestOffset=anchor.tolist(),
        wrist_min_height=float(min(x[i, 1] for x in goals.values())),
        paired=not single,
    )


def main(refined=False, folder=None):
    folder = folder or (OUT.with_name("supportB") if refined else OUT)
    pins = read(BASE / "808.json")["inputs"]
    for k in ["studio.js", m.MODEL]:
        assert m.digest(BASE / k) == pins[k]
    b = profile(*m.read(BASE / m.MODEL)[1:])
    folder.mkdir(parents=True, exist_ok=True)
    report = []
    rows = []
    for r in read(ROOT / "motion797/room807b/trial.json"):
        if r["family"] != "mobile" or r.get("mode") not in ("guard", "block", "parry"):
            continue
        src = ROOT / "motion807" / r["folder"] / r["file"]
        assert m.digest(src) == r["source"]
        q = dict(np.load(src))
        report.append(raise_guard(r, q, b, refined))
        dst = folder / r["file"]
        np.savez(dst, **q)
        rows.append(
            dict(r, folder=folder.name, source=m.digest(dst), source_frames=r["frames"])
        )
    assert len(rows) == 81
    write(folder / "trial.json", rows)
    write(folder / "guard.json", report)
    offsets = np.array([v["chestOffset"] for v in report])
    print(len(report), offsets.min(0), offsets.max(0))


if __name__ == "__main__":
    main()
