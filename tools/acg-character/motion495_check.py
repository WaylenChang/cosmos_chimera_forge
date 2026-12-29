"""Check current body and prop grids against 486 ID contracts and 495 inspection output."""

import json
from hashlib import sha256
import numpy as np
from motion495_body import OUT, CLIPS, BLOCK, check, study, prop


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
            all(kin[s]["foot_drift_mm"] < 0.001 for s in ("Left", "Right")),
            "Foot drift",
        )
        p = point[k]
        check(max(p["corrected_peak_mm"].values()) < 0.60, "Drift")
        d = p["travel_at_event_m_s"]
        if k != BLOCK:
            check(d[1] < -8 if k.endswith("front") else d[0] > 5, "Attack direction")
        f = p["frame"]
        tip = q["origin"][f] + q["rotation"][f, :, 1] * p["blade_y_m"]
        check(np.linalg.norm(tip - p["actor_space_m"]) < 1e-6 and tip[2] > 0, "Aim")
        check(geometry[:, 1].max() > p["blade_y_m"] > 0, "Point on sword")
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
    print("Verified", len(results), "great sword pairs")


if __name__ == "__main__":
    audit()
