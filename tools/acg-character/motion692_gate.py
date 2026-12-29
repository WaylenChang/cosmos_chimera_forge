"""Acceptance checks for the 692 stance branch. Reject incomplete inspections."""

import json
import csv
import numpy as np
from hashlib import sha256
from motion692_stance import OUT
from motion692_body import CLIP, ROOT, check


def main():
    def read(name):
        return json.loads((OUT.parent / name).read_bytes())

    audit = read("audit.json")
    angles = read(CLIP + "_kinematics.json")
    hits = list(read(CLIP + "_contact.json").values())
    feet = read("feet.json")[CLIP]
    clearance = read("clearance.json")[CLIP]["120"]
    check(
        audit["hash"] == sha256((OUT / f"{CLIP}_141.npz").read_bytes()).hexdigest(),
        "Digest",
    )
    check(len(hits) == 141 and not any(v["crossings"] for v in hits), "Weapon/skin")
    check(
        max(angles["peak_step_deg"].values()) < 4 and angles["fk_error_mm"] < 0.001,
        "FK",
    )
    sight = audit["blocked_trajectory_rays"]
    check(
        not set(sight[0]) & set(sight[1]), "Complete occlusion on the line of emission"
    )
    ground = audit["blocked_ground_rays"]
    check(18 not in set(ground[0]) & set(ground[1]), "Ground preview cue")
    summary = {}
    for s in ["Left", "Right"]:
        r = angles[s]
        check(
            len(r["finger_checks"]) == 141 and not any(r["finger_checks"].values()),
            "Finger crossing",
        )
        check(r["wrist_peak_deg"] < 25 and r["wrist_lateral_peak_deg"] < 20, "Wrist")
        check(
            min(r["axial_hinge_frame_range_deg"]) > 10
            and max(r["axial_hinge_frame_range_deg"]) < 160,
            "Roll",
        )
        check(not any(v["arm_core"][s] for v in hits), "Upper arm")
        gaps = [
            x
            for v in hits
            for label, x in v["digits_mm"].items()
            if label.startswith(s)
        ]
        check(len(gaps) == 705 and min(gaps) > 0 and max(gaps) < 2, "Distal fit")
        check(
            not clearance[s]["crossings"] and clearance[s]["min_envelope_mm"] > 0,
            "Grip",
        )
        check(
            0 < min(audit[s + "_smoothed_grip_mm"])
            and max(audit[s + "_smoothed_grip_mm"]) < 2,
            "Smooth grip",
        )
        for key, limit in [
            ("floor_mm", 0.05),
            ("ankle_delta_mm", 0.01),
            ("lateral_deg", 15),
            ("sagittal_deg", 33),
            ("lower_leg_yaw_deg", 19),
        ]:
            check(max(map(abs, feet[s][key])) < limit, "Foot support")
        summary[s] = dict(
            range_mm=[min(gaps), max(gaps)],
            **{k: v for k, v in r.items() if k != "finger_checks"},
        )
    with (ROOT / "observations.csv").open() as f:
        rows = list(csv.DictReader(f))
    summary["samples"] = len(rows)
    summary["near_chains"] = sum(
        all(r[k] for k in ["R_shoulder", "R_elbow", "R_wrist"]) for r in rows
    )
    summary["bilateral"] = sum(
        all(
            r[k]
            for k in [
                "R_shoulder",
                "R_elbow",
                "R_wrist",
                "L_shoulder",
                "L_elbow",
                "L_wrist",
            ]
        )
        for r in rows
    )
    event = json.loads((OUT / "events.json").read_bytes())[CLIP]["attack"]
    a, b, c = np.array(event["control_points_m"])
    check(
        np.isclose(c[1], 0)
        and np.linalg.norm(np.cross(b - a, event["direction"])) < 1e-6,
        "Curve",
    )
    check(event["frame_30"] == 18 and event["index_120"] == 72, "FX event")
    summary.update(
        ground_occlusion=sorted(set(ground[0]) & set(ground[1])),
        min_butt_center_mm=min(r["pad_to_skin_mm"] for r in hits),
    )
    print(summary)
    (OUT.parent / "gate.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
