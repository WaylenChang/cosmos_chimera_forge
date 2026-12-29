"""Verify the reconstructed roll arm overlays with the original 120 Hz clock."""

from motion666_roll import (
    h,
    ROOT,
    tracks,
    cases,
    contacts,
    points,
    sample,
    heights,
    read,
    digest,
    order_all,
)
import motion676_candidate as arms
from scipy.spatial.transform import Rotation as R
import numpy as np
import json
import csv

OUT = ROOT / "motion677"
P = ROOT / "astraArt18/fitting/motion667/amemori_sumiha.glb"


def setup():
    assert digest(P) == read(P.parent / "667.json")["inputs"][P.name]
    arms.skin.setup()
    _, d, a = h.read(P)
    body = contacts(d, a)
    order, inv, _ = h.rig(d, a)
    order_all(d, order)
    return d, a, order, inv, body


def inject(d, a, clip):
    trial, state = arms.propose(clip)
    t, q = tracks(d, a, clip)
    assert np.array_equal(trial["time"], t)
    for k, v in trial.items():
        if k != "time":
            assert k in arms.ARMS
            q[k, "rotation"] = v
    return t, q, trial, state


def fk(rig, q, div=1):
    d, a, order, inv, body = rig
    n = len(q["Hips", "translation"])
    m = h.pose(
        d["nodes"], order, sample(q, n, div) if div > 1 else q, (n - 1) * div + 1
    )
    return m, points(m, inv, body)


def steer(rig, q, side, angle, peak, span, endpoint="LowerArm"):
    from scipy.spatial.transform import Rotation as R

    # Keep the correction axis in the same shoulder frame across the window.
    m, _ = fk(rig, q)
    bone = side + "UpperArm"
    parent = side + "Shoulder"
    axis = np.cross(m[side + endpoint][peak, :3, 3] - m[bone][peak, :3, 3], [0, -1, 0])
    axis = m[parent][peak, :3, :3].T @ axis
    axis /= np.linalg.norm(axis)
    wt = (
        np.cos(np.clip((np.arange(len(m[bone])) - peak) / span, -1, 1) * np.pi / 2) ** 2
    )
    rot = R.from_rotvec(np.radians(wt[:, None] * angle) * axis)
    out = q.copy()
    out[bone, "rotation"] = (rot * R.from_quat(q[bone, "rotation"])).as_quat()
    return out


def sweep(q, angle, peak, span, axis=(0.48, 0.22, 1.0)):
    wt = (
        np.cos(
            np.clip(
                (np.arange(len(q["LeftUpperArm", "rotation"])) - peak) / span, -1, 1
            )
            * np.pi
            / 2
        )
        ** 2
    )
    rot = R.from_rotvec(np.radians(wt[:, None] * angle) * axis / np.linalg.norm(axis))
    out = q.copy()
    out["LeftUpperArm", "rotation"] = (
        rot * R.from_quat(q["LeftUpperArm", "rotation"])
    ).as_quat()
    return out


def check_hits(rig, q, span, div=1, all_regions=False):
    _, (skin, mat) = fk(rig, q, div)
    chunks, checks = arms.skin.surface[-2:]
    if not all_regions:
        checks = [("Left", "LeftLeg")]
        chunks = {k: chunks[k] for k in checks[0]}
    records = {}
    for i in span:
        z = arms.skin.hits(skin(i), chunks, checks)
        if z:
            records[i / div] = z
    return records


def edit(rig, clip):
    t, q, trial, state = inject(*rig[:2], clip)
    lift = np.load(ROOT / "motion666" / (clip + ".npz"))
    assert np.array_equal(t, lift["time"])
    out = q.copy()
    out["Hips", "translation"] = lift["hip"]
    if clip == "chr_roll_dodge":
        out = steer(rig, out, "Left", -4, 28, 9, "Hand")
        out = sweep(out, 12, 48, 11)
    elif clip != "chr_crouch_roll":
        out = steer(rig, out, "Left", -3.6, 17, 7, "Hand")
        out = steer(rig, out, "Right", 10.5, 20, 7)
        out = sweep(out, 7.5, 31, 11)
    return t, q, out, state


def build(rig, clip):
    t, q, r, state = edit(rig, clip)
    paths = {"time": t, "hip": r["Hips", "translation"]}
    report = {"clip": clip, "recovered": state, "angles": {}}
    for k in arms.ARMS:
        delta = R.from_quat(r[k, "rotation"]) * R.from_quat(q[k, "rotation"]).inv()
        v = r[k, "rotation"].astype("<f4")
        for i in range(1, len(v)):
            if np.dot(v[i], v[i - 1]) < 0:
                v[i] *= -1
        r[k, "rotation"] = v
        paths[k] = v
        local = R.from_quat(v)
        report["angles"][k] = dict(
            correction_deg=float(np.max(np.degrees(delta.magnitude()))),
            step_deg=float(
                np.max(np.degrees((local[1:] * local[:-1].inv()).magnitude()))
            ),
        )
    assert all(
        k in [(n, "rotation") for n in arms.ARMS] + [("Hips", "translation")]
        or np.array_equal(v, r[k])
        for k, v in q.items()
    )
    assert np.array_equal(q["Hips", "translation"][:, [0, 2]], paths["hip"][:, [0, 2]])
    _, (_, mat) = fk(rig, r, 4)
    z = heights(mat, rig[-1])
    report["height_mm"] = {
        k: [round(float(v.min()), 4), float(v.argmin() / 4)] for k, v in z.items()
    }
    elbow = np.minimum(z["RightLowerArm"], z["RightUpperArm"])
    assert (
        z["All"].min() > 0
        and z["Head"].min() > 15
        and z["LeftFingers"].min() > 10
        and z["RightFingers"].min() > 10
    )
    assert elbow.min() < 3.0
    with (OUT / (clip + ".csv")).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["k120", "f30", *z])
        for i in range(len(elbow)):
            w.writerow([i / 4, i / 16, *[round(float(v[i]), 4) for v in z.values()]])
    print(
        clip,
        {
            k: report["height_mm"][k]
            for k in ("Head", "LeftFingers", "RightUpperArm", "All")
        },
        flush=True,
    )
    np.savez(OUT / (clip + ".npz"), **paths)
    (OUT / (clip + ".json")).write_text(json.dumps(report, indent=2))


def check(rig, clip):
    _, q, _, _ = inject(*rig[:2], clip)
    with np.load(OUT / (clip + ".npz")) as f:
        for k in arms.ARMS:
            q[k, "rotation"] = f[k]
        q["Hips", "translation"] = f["hip"]
    base = check_hits(rig, q, range(len(q["Hips", "translation"])), 1, True)
    peak = 47 if clip == "chr_roll_dodge" else 30
    dense = check_hits(
        rig, q, [i for i in range((peak - 4) * 4, (peak + 9) * 4) if i % 4], 4
    )
    print(clip, base, dense, flush=True)
    (OUT / (clip + "_check.json")).write_text(
        json.dumps(dict(native=base, recovery=dense), indent=2)
    )


if __name__ == "__main__":
    import sys

    OUT.mkdir(exist_ok=True)
    rig = setup()
    for clip in cases:
        if "--check" in sys.argv:
            check(rig, clip)
        else:
            build(rig, clip)
