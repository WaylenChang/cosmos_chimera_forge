"""Verify the 620 hook and tether against the video evidence and both playback grids."""

import json
from hashlib import sha256
import numpy as np
from motion562_sync import traces
from motion620_body import OUT, BASE, SRC, CLIPS, CHAIN, KEY, prop, check, read
from motion434_screen import fk


def slip(doc, arr, seq, bones, k, step):
    q = traces(seq, bones)
    m, d = fk(doc, arr, q)
    out = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        wrist = m[side + "Hand"][:, :3, 3]
        palm = d[side + "Hand"][:, :3, :3]
        w, r = prop.palm(s, k)
        center = np.array([0.0, prop.seat(side, k), 0.0])
        source = q
        if side == "Left" and k == CHAIN:
            cord = np.load(OUT / f"{k}_chain.npz")
            source = traces(
                dict(
                    seq,
                    origin=cord["origin"][::step],
                    rotation=cord["rotation"][::step],
                ),
                bones,
            )
        desired = source["origin"] + source["rotation"] @ center
        actual = wrist + palm @ (r.T @ (center - w))
        gap = np.linalg.norm(actual - desired, axis=1) * 1000
        axis = palm[:, :, 2]
        errors = np.degrees(
            np.arccos((axis * source["rotation"][:, :, 1]).sum(1).clip(-1, 1))
        )
        foot = m[side + "Foot"][:, :3, 3]
        out[side] = {
            "key_error_mm": float(gap[::2].max()),
            "midpoint_error_mm": float(gap[1::2].max()),
            "midpoint_axis_deg": float(errors[1::2].max()),
            "total_foot_motion_mm": float(
                np.linalg.norm(foot - foot[0], axis=1).max() * 1000
            ),
        }
        check(gap[::2].max() < 0.001, "Bad hand alignment")
    return out


def readback(name):
    return json.loads((OUT.parent / name).read_bytes())


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    core = json.loads((BASE / "motion429/rig.json").read_bytes())["core"]
    evidence = json.loads((BASE / "motion620/landmarks.json").read_bytes())
    feet = readback("feet.json")
    out = {}

    events = json.loads((OUT / "events.json").read_bytes())
    for k in CLIPS:
        N = 4 * max(KEY[k]) + 1
        paths = [OUT / (k + f"_{n}.npz") for n in (max(KEY[k]) + 1, N)]
        b, q = [dict(np.load(p)) for p in paths]
        check(
            set(b)
            == set(q)
            == set(core) | {"origin", "rotation", "time", "hip", "visible", "held"},
            "Channels",
        )
        check(all(np.array_equal(q[n][::4], v) for n, v in b.items()), "Decimation")
        if k == CHAIN:
            paths.append(OUT / f"{k}_chain.npz")
        for name, v in q.items():
            if name == "time":
                continue

            check(np.allclose(v[0], v[-1], atol=1e-5), "Seam " + name)
        check(np.max(abs(np.linalg.det(q["rotation"]) - 1)) < 1e-5, "Rotation")
        kin = readback(k + "_kinematics.json")
        contacts = list(readback(k + "_contact.json").values())
        check(
            len(contacts) == N and not any(r["crossings"] for r in contacts), "Contact"
        )
        contract = evidence["catalog"][k]["game"]
        check(
            not contract["loop"]
            and contract["frames"] == len(b["time"])
            and not contract["root_motion"],
            "Game contract",
        )
        (a,) = [a for a in doc["animations"] if a["name"] == k]
        check(
            all(
                np.allclose(arr(t["input"]).ravel(), b["time"], atol=1e-6)
                for t in a["samplers"]
            ),
            "Original 428 input time grid",
        )
        check(events[k]["events"] == contract["events"], "Events")
        sides = readback("clearance.json")[k]["120"]
        check(
            all(
                not row["crossings"] and row["min_envelope_mm"] > 0
                for row in sides.values()
            ),
            "Interpolated grip",
        )
        report = out[k] = dict(
            keys=len(q["time"]),
            asset_hash=prop.model(k).PIN,
            hashes={p.name: sha256(p.read_bytes()).hexdigest() for p in paths},
            interpolation={
                "120Hz": slip(doc, arr, q, core, k, 1),
                "30Hz": slip(doc, arr, b, core, k, 4),
            },
            peak_step_deg=max(kin["peak_step_deg"].values()),
            prop_crossings=0,
        )
        check(report["peak_step_deg"] < 11 and kin["fk_error_mm"] < 0.001, "FK")
        for s in ("Left", "Right"):
            gaps = [
                v
                for r in contacts
                for n, v in r["digits_mm"].items()
                if n.startswith(s)
            ]
            check(len(gaps) == N * 5 and min(gaps) > 0 and max(gaps) < 2, "Finger fit")
            arm_hits = {
                i: len(row["arm_core"][s])
                for i, row in enumerate(contacts)
                if row["arm_core"][s]
            }
            arm = kin[s]
            check(
                len(arm["finger_checks"]) == N
                and not any(arm["finger_checks"].values()),
                "Finger crossing",
            )
            check(
                arm["wrist_peak_deg"] < 25 and arm["wrist_lateral_peak_deg"] < 20,
                "Wrist angles",
            )
            check(
                10 < min(arm["axial_hinge_frame_range_deg"])
                and max(arm["axial_hinge_frame_range_deg"]) < 165,
                "Arm swivel",
            )
            lower = feet[k][s]
            for name, limit in [
                ("floor_mm", 0.1),
                ("support_drift_mm", 0.12),
                ("lateral_deg", 15),
                ("sagittal_deg", 35),
                ("lower_leg_yaw_deg", 19),
            ]:
                check(max(map(abs, lower[name])) < limit, "Boot support")
            report[s] = dict(
                digit_clearance_mm=[min(gaps), max(gaps)],
                wrist_deg=arm["wrist_peak_deg"],
                lateral_deg=arm["wrist_lateral_peak_deg"],
                swivel_deg=arm["axial_hinge_frame_range_deg"],
                elbow_deg=arm["elbow_flexion_min_max_deg"],
                arm_core_crossing_frames=len(arm_hits),
                arm_contact_samples=arm_hits,
                interdigit_crossing_frames=0,
            )
        if k == CHAIN:
            for n in ("weight_margin_mm", "cord_margin_mm"):
                report[n] = min(r[n] for r in contacts)
                check(report[n] > 0, "Chain margin")
        report["arm_core_clear"] = not any(
            report[s]["arm_core_crossing_frames"] for s in ("Left", "Right")
        )
        print(
            k,
            report["arm_core_clear"],
            report["peak_step_deg"],
            report["Left"]["swivel_deg"],
            report["Right"]["swivel_deg"],
        )

    (OUT.parent / "audit.json").write_text(json.dumps(out, indent=2), encoding="utf8")
    check(
        all(r["arm_core_clear"] for r in out.values()),
        "Arm contact requires separate review. Inspect audit.json.",
    )


if __name__ == "__main__":
    run()
