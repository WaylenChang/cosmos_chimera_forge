"""Check current body and prop grids against 503 ID contracts and 524 inspection output."""

import json
from hashlib import sha256
import numpy as np
from motion524_body import OUT, CLIPS, DASH, check, study, prop


def audit():
    results = {}
    point = json.loads((OUT.parent / "targets.json").read_bytes())
    geometry = prop.geometry()[0]
    for k in CLIPS:
        n = len(study(k))
        paths = [OUT / (k + s + ".npz") for s in ("", "_prop")]
        q, g = [dict(np.load(p)) for p in paths]
        check(
            len(q) == 57 and len(g) == 3 and len(g["time"]) == (n - 1) * 8 + 1,
            "Incomplete",
        )
        check(
            all(np.isfinite(v).all() for row in (q, g) for v in row.values()), "Finite"
        )
        for key in g:
            check(np.array_equal(g[key][::8], q[key]), "30 Hz registration")
        check(np.max(abs(np.linalg.det(g["rotation"]) - 1)) < 1e-6, "Handedness")
        kin, contact = [
            json.loads((OUT.parent / (k + "_" + s + ".json")).read_bytes())
            for s in ("kinematics", "contact")
        ]
        check(
            len(contact) == n and not any(d["crossings"] for d in contact.values()),
            "Prop intersection",
        )
        check(
            all(not any(kin[s]["finger_checks"].values()) for s in ("Left", "Right")),
            "Finger crossing",
        )
        check(
            kin["fk_error_mm"] < 0.001 and max(kin["peak_step_deg"].values()) < 18,
            "FK or step",
        )
        check(
            k == DASH
            or all(kin[s]["foot_drift_mm"] < 0.001 for s in ("Left", "Right")),
            "Foot drift",
        )
        p = point[k]
        check(max(p["corrected_peak_mm"].values()) < 0.60, "Drift")
        foot = json.loads((OUT.parent / (k + "_feet.json")).read_bytes())
        check(foot["body_keys"] == n, "Boot data")
        if k == DASH:
            d = p["travel_at_event_m_s"]
            check(
                d[2] > 2 and abs(d[0]) < 0.45 and p["direction"][2] > 0.95,
                "Thrust direction",
            )
            check(
                p["mark"] == "ev_hit" and p["frame"] == 12 and p["seconds"] == 0.4,
                "Hit event",
            )
        else:
            check(p["mark"] is None, "Idle has no event")
        f = p.get("frame", 0)
        tip = q["origin"][f] + q["rotation"][f, :, 1] * p["blade_y_m"]
        check(np.linalg.norm(tip - p["actor_space_m"]) < 1e-6 and tip[2] > 0, "Aim")
        check(geometry[:, 1].max() == p["blade_y_m"] > 0, "Spear tip")
        rows = json.loads((OUT.parent / "arms.json").read_bytes())[k]
        check(
            len(rows) == n
            and not any(row[s] for row in rows for s in ("Left", "Right")),
            "Arm core",
        )
        check(
            all(len(kin[s]["finger_checks"]) == n for s in ("Left", "Right")),
            "Per key fingers",
        )
        for s in ("Left", "Right"):
            check(
                kin[s]["wrist_peak_deg"] < 30 and kin[s]["wrist_lateral_peak_deg"] < 20,
                "Wrist",
            )
            lo, hi = kin[s]["axial_hinge_frame_range_deg"]
            check(15 < lo <= hi < 160, "Swivel")
        for r in rows:
            gap = list(r["digit_to_shaft_radial_mm"].values())
            check(len(gap) == 10 and min(gap) > 0 and max(gap) < 2, "Digit clearance")
        all_rows = list(contact.values())
        peak_gap = {
            s: max(row[s]["contact_distance_mm"] for row in all_rows)
            for s in ("Left", "Right")
        }
        check(max(peak_gap.values()) < 0.50, "Grip gap")
        results[k] = dict(
            sha256={p.name: sha256(p.read_bytes()).hexdigest() for p in paths},
            body_keys=n,
            prop_keys=len(g["time"]),
            max_contact_proxy_mm=peak_gap,
            interdigit_hand_samples=sum(
                len(kin[s]["finger_checks"]) for s in ("Left", "Right")
            ),
            minimum_interarm_vertices_mm=min(
                row["left_to_right_forearm_and_hand_vertices_mm"] for row in all_rows
            ),
            minimum_distal_arm_to_core_vertices_mm=min(
                row[s]["arm_to_trunk_nearest_vertices_mm"]
                for row in all_rows
                for s in ("Left", "Right")
            ),
        )
    (OUT.parent / "audit.json").write_text(
        json.dumps(results, indent=2), encoding="utf8"
    )
    print("Verified", len(results), "spear pairs")


if __name__ == "__main__":
    audit()
