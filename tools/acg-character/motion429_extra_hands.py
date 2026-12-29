"""Preflight only the 55 selected Drive conversion examples, without retargeting."""

import csv
import json
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming"
INDEX = BASE / "motion-study-20261226/coverage.csv"
DRIVE = BASE / "astraArt18/fitting/drive83"
OUT = BASE / "motion429/expansion/hands"
DIGITS = ("Thumb", "Index", "Middle", "Ring", "Little")
LINKS = ("Proximal", "Intermediate", "Distal")
BATCHES = dict(S1=3, S2=6, B1=6, B2=6, L1=1, L2=9, M1=11, M2=9)
BATCHES["M1-alt"] = 4
TOL = 0.01


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def inputs():
    with INDEX.open(encoding="utf-8-sig") as f:
        refs = [r for r in csv.DictReader(f) if r["review_batch"]]
    require(
        Counter(r["review_batch"] for r in refs) == BATCHES, "Batch membership changed"
    )
    require(len(set(r["action_id"] for r in refs)) == 55, "Duplicate ID")
    index = defaultdict(list)
    for entry in json.loads((DRIVE / "motions.json").read_bytes())["clips"]:
        index[entry["path"], entry["key"]].append(entry)
    for r in refs:
        path, key = r["example_reference_path"], r["converted_track_sha256"]
        (item,) = index[path, key]
        raw = (DRIVE / "tracks" / (key + ".bin")).read_bytes()
        require(sha256(raw).hexdigest() == key, "Changed take")
        bones = item["bones"]
        n = item["frames"]
        require(
            n == int(r["example_samples"]) and len(set(bones)) == len(bones),
            "Invalid metadata",
        )
        table = np.frombuffer(raw, "<f4").reshape(n, 4 + len(bones) * 4).astype(float)
        t = table[:, 0]
        require(
            np.isfinite(table).all() and n > 1 and np.all(np.diff(t) > 0),
            "Invalid times or values",
        )
        q = table[:, 4:].reshape(n, len(bones), 4)
        require(
            np.max(abs(np.linalg.norm(q, axis=2) - 1)) < 0.001, "Invalid quaternion"
        )
        yield r, t, {k: Rotation.from_quat(q[:, j]) for j, k in enumerate(bones)}


def relative(q, parent, bone):
    # drive_motion.js stores global bind deltas, including inherited arm motion.
    if parent in q and bone in q:
        return q[parent].inv() * q[bone]
    return None


def excursion(rot):
    q = rot.as_quat()
    return float(np.degrees(2 * np.arccos(abs(q @ q.T).min().clip(0, 1))))


def peak(row, prefix, values, t, offset=0):
    i = int(np.argmax(abs(values)))
    row[prefix + "_deg"] = float(values[i])
    row[prefix + "_key"] = i + offset
    row[prefix + "_s"] = float(t[i + offset])


def inspect(r, t, q, side, sign):
    row = dict(
        clip=r["action_id"],
        side=side,
        batch=r["review_batch"],
        review="",
        keys=len(t),
        duration_s=float(t[-1] - t[0]),
        path=r["example_reference_path"],
        sha256=r["converted_track_sha256"],
    )
    flags = []
    tracks = {}
    for parent, bone, label, limit in (
        ("UpperArm", "LowerArm", "forearm", 45),
        ("LowerArm", "Hand", "wrist", 30),
    ):
        rot = relative(q, side + parent, side + bone)
        if rot is None:
            flags.append("missing_" + label)
            continue
        tracks[label] = rot.as_quat()
        z = rot.as_quat(canonical=True)
        valid = np.hypot(z[:, 0], z[:, 3]) > 1e-6
        if valid.all():
            twist = np.degrees(2 * np.arctan2(sign * z[:, 0], z[:, 3]))
            peak(row, label + "_signed_twist_peak", twist, t)
            if abs(twist).max() > 120:
                flags.append(label + "_twist")
        else:
            flags.append(label + "_twist_singular")
        steps = np.degrees((rot[1:] * rot[:-1].inv()).magnitude())
        peak(row, label + "_step_peak", steps, t, 1)
        if steps.max() > limit:
            flags.append(label + "_step")
        row[label + "_span_deg"] = excursion(rot)
        row[label + "_max_relative_deg"] = float(np.max(np.degrees(rot.magnitude())))
        if row[label + "_max_relative_deg"] <= TOL:
            flags.append(label + "_follows_parent")
        swing = np.degrees(np.arccos(np.clip(rot.as_matrix()[:, 0, 0], -1, 1)))
        peak(row, label + "_swing_peak", swing, t)
        if label == "wrist" and swing.max() > 80:
            flags.append("wrist_swing_over_80")
        if row[label + "_span_deg"] <= TOL:
            flags.append("static_" + label)
    active = 0
    missing = 0
    identical = 0
    reversed_fingers = set()
    for digit in DIGITS:
        parent = side + "Hand"
        states = []
        for part in LINKS:
            target = side + digit + part
            rot = relative(q, parent, target)
            parent = target
            if rot is None:
                missing += 1
                states.append("absent")
                continue
            col = digit + "_" + part
            tracks[col] = rot.as_quat()
            span = excursion(rot)
            row[col + "_span_deg"] = span
            moving = span > TOL
            states.append("active" if moving else "constant")
            active += int(moving)
            identical += int(np.max(np.degrees(rot.magnitude())) <= TOL)
            m = rot.as_matrix()
            bend = np.degrees(np.arctan2(-sign * m[:, 1, 0], m[:, 0, 0]))
            row[col + "_min_deg"] = float(bend.min())
            row[col + "_max_deg"] = float(bend.max())
            if digit != "Thumb" and bend.min() < -10:
                reversed_fingers.add(col)
        row[digit + "_state"] = "/".join(states)
    row.update(
        active_finger_links=active,
        missing_finger_links=missing,
        near_identity_links=identical,
        dorsal_links="|".join(sorted(reversed_fingers)),
    )
    if missing:
        flags.append("missing_digits")
    if active == 0 and missing == 0:
        flags.append("static_digits")
    elif active and active + missing < 15:
        flags.append("partial_digit_activity")
    if reversed_fingers:
        flags.append("dorsal_projection")
    if identical == 15:
        flags.append("all_digits_follow_hand")
    row["review"] = flags
    return row, tracks


def duplicates(rows, curves):
    # Match on actual grids only. The same bind pose with a different
    # duration is described as static, never assumed to be a copied curve.
    found = defaultdict(lambda: defaultdict(list))
    for a, b in combinations(range(len(rows)), 2):
        t, x = curves[a]
        u, y = curves[b]
        if (
            all(
                rows[i]["active_finger_links"] == rows[i]["missing_finger_links"] == 0
                for i in (a, b)
            )
            and rows[a]["side"] == rows[b]["side"]
        ):
            # Static posture comparison only, irrespective of key times.
            links = [d + "_" + j for d in DIGITS for j in LINKS]
            if all(
                abs(x[k][0] @ y[k][0]) >= np.cos(np.deg2rad(TOL) / 2) for k in links
            ):
                for src, other in [(a, b), (b, a)]:
                    found[src]["static_pose"].append(rows[other]["clip"])
        if not np.array_equal(t, u):
            continue
        for region, keys in [
            ("digits", [d + "_" + j for d in DIGITS for j in LINKS]),
            ("arm", ["forearm", "wrist"]),
            *((d, [d + "_" + j for j in LINKS]) for d in DIGITS),
        ]:
            if any(k not in x or k not in y for k in keys):
                continue
            if all(
                np.min(abs((x[k] * y[k]).sum(1))) >= np.cos(np.deg2rad(TOL) / 2)
                for k in keys
            ):
                for src, other in [(a, b), (b, a)]:
                    found[src][region].append(
                        rows[other]["clip"] + "/" + rows[other]["side"]
                    )
    for i, row in enumerate(rows):
        row["same_side_static_pose"] = "|".join(found[i]["static_pose"])
        if row["same_side_static_pose"]:
            row["review"].append("shared_static_pose")
        for k in ["digits", "arm", *DIGITS]:
            matches = found[i][k]
            row["same_grid_" + k] = "|".join(matches)
            if matches and k in ("digits", "arm"):
                row["review"].append("repeat_" + k)
        row["review"] = "|".join(row["review"]) or "unreviewed"


def main():
    rows = []
    curves = []
    for r, t, q in inputs():
        for side, sign in (("Left", 1), ("Right", -1)):
            row, tracks = inspect(r, t, q, side, sign)
            rows.append(row)
            curves.append((t, tracks))
    duplicates(rows, curves)
    OUT.mkdir(parents=True, exist_ok=True)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with (OUT / "hands.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()}
            )
    print(len(rows), sum(r["keys"] for r in rows[::2]))
    print(Counter(r["active_finger_links"] for r in rows))
    print(Counter(k for r in rows for k in r["review"].split("|")))


if __name__ == "__main__":
    main()
