"""Measure signed flexion and swing/twist on each exported 428 clip at 120 Hz."""

import csv
import json
import sys
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion670_parity import PACK, ART, sample, channels, skeleton, require
from motion429_hands import SIDES, DIGITS, LINKS, rig, read, unit
from motion430_free import axis_rotation


def audit(pack):
    manifest = json.loads((pack / "manifest.json").read_bytes())
    raw, d, a = read(pack / "Amemori-428-motions.glb")
    require(sha256(raw).hexdigest() == manifest["sha256"], "GLB")
    model, doc, arr = read(
        ART / f"astraArt18/fitting/motion{manifest['stage']}/amemori_sumiha.glb"
    )
    require(sha256(model).hexdigest() == manifest["source"], "fitting")
    _, inv, _ = rig(doc, arr)
    bind = {k: np.linalg.inv(m) for k, m in inv.items()}
    nodes, slot = skeleton(d)
    names = {n["name"]: i for i, n in enumerate(nodes)}
    with (ART / "motion639/visual.csv").open(encoding="utf-8-sig") as f:
        bare = {r["clip"] for r in csv.DictReader(f)}
    rows = []
    for clip in d["animations"]:
        k = clip["name"]
        tracks = channels(clip, slot)
        end = max(float(a(s["input"]).max()) for s in tracks.values())
        t = np.linspace(0, end, round(end * 120) + 1)

        def delta(parent, bone):
            i = names[bone]
            return (
                R.from_matrix(bind[parent][:3, :3])
                * R.from_quat(sample(tracks, i, nodes[i], a, t, "rotation"))
                * R.from_matrix(inv[bone][:3, :3])
            )

        for side, sign in zip(SIDES, [1, -1]):
            upper, lower, hand = [side + s for s in ("UpperArm", "LowerArm", "Hand")]
            axis = unit(bind[hand][:3, 3] - bind[lower][:3, 3])
            arm = delta(upper, lower)
            wrist = delta(lower, hand)
            _, roll = axis_rotation(arm, axis)
            bend, twist = axis_rotation(wrist, axis)
            info = dict(clip=k, bare=k in bare, side=side, keys=len(t))

            def record(name, x):
                y = np.degrees(x)
                require(np.isfinite(y).all(), name)
                info[name + "_min"] = round(float(y.min()), 2)
                info[name + "_max"] = round(float(y.max()), 2)
                info[name + "_peak_s"] = round(float(t[abs(y).argmax()]), 4)

            # Thumb-side axis relative to the flexion plane. The plane becomes unstable at extension.
            u = unit(bind[lower][:3, 3] - bind[upper][:3, 3])
            f = arm.apply(axis)
            flex = np.arccos((f @ u).clip(-1, 1))
            radial = arm.apply([0.0, 0.0, 1.0])
            ang = np.arctan2(
                np.sum(np.cross(-u, radial) * f, axis=1),
                (radial @ (-u)) + (f @ u) * np.sum(radial * f, axis=1),
            )
            active = flex > np.radians(25)
            info["plane_keys"] = int(active.sum())
            record("plane", np.where(active, ang * sign, 0.0))
            record("flex", flex)
            record("forearm", roll)
            record("wrist_twist", twist)
            record("wrist_swing", bend.magnitude())
            for digit in DIGITS:
                parent = hand
                for link in LINKS:
                    bone = side + digit + link
                    rot = delta(parent, bone)
                    # In the 428 T pose the left hand points along +X. Positive closing is toward -Y.
                    record(digit + "_" + link, rot.as_rotvec()[:, 2] * (-sign))
                    if digit == "Thumb":
                        record("Thumb_" + link + "_axis", rot.magnitude())
                    parent = bone
            rows.append(info)
    require(len(rows) == 426 and sum(r["bare"] for r in rows) == 188, "inventory")
    dst = pack / "axes.csv"
    with dst.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    for flag in (True, False):
        subset = [r for r in rows if r["bare"] == flag]
        print(flag, len(subset), sum(r["keys"] for r in subset))
        for prefix in (
            "forearm",
            "wrist_twist",
            "wrist_swing",
            "Index_Proximal",
            "Index_Intermediate",
            "Index_Distal",
            "Thumb_Proximal_axis",
        ):
            print(
                prefix,
                [
                    (r["clip"], r["side"], r[prefix + suffix])
                    for suffix, fn in [("_min", min), ("_max", max)]
                    for r in [fn(subset, key=lambda r: r[prefix + suffix])]
                ],
            )


if __name__ == "__main__":
    audit(PACK / (sys.argv[1] if len(sys.argv) > 1 else "gear"))
