"""Gate the 562 V2 bare rig and record numerical limits for each ID."""

from hashlib import sha256
import json
import numpy as np
from motion562_body import OUT, CLIPS, BASE, KEY, IDLE, ARC, MODEL, prop, check


def load(name):
    return json.loads((OUT.parent / name).read_bytes())


def run():
    index = load("body/events.json")
    clearance = load("clearance.json")
    feet = load("feet.json")
    evidence = json.loads((BASE / "motion550/landmarks.json").read_bytes())
    check(MODEL == evidence["actor_sha256"], "Source drift")
    check(set(index) == set(CLIPS) == set(feet) == set(clearance), "Coverage")
    geometry = prop.geometry()[0]
    check(
        len(geometry) == 1104 and abs(geometry[:, 2].max() - prop.FOCUS[2]) < 1e-6,
        "Ring convention",
    )
    out = dict(
        bind=MODEL,
        project_asset=prop.ASSET,
        asset_sha256=prop.PIN,
        length_m=float(np.ptp(geometry[:, 1])),
        shaft_radius_m=prop.GRIP,
        hand_span_m=prop.LEFT - prop.RIGHT,
        clips={},
    )
    total = 0
    for k in CLIPS:
        n = max(KEY[k]) + 1
        keys = 4 * (n - 1) + 1
        kin = load(k + "_kinematics.json")
        a = list(load(k + "_contact.json").values())
        e = index[k]
        paths = [OUT / f"{k}_{count}.npz" for count in (n, keys)]
        q, h = [dict(np.load(p)) for p in paths]
        check(len(a) == len(h["time"]) == keys and len(q["time"]) == n, "Key coverage")
        check(all(np.array_equal(h[t][::4], q[t]) for t in q), "Decimation")
        check(np.max(abs(np.diff(h["time"]) - 1 / 120)) < 1e-6, "Timing")
        check(e["game_frames"] == n and e["loop"] == (k == IDLE), "Contract")
        check(not any(r["crossings"] for r in a), "Shaft hit")
        if k != IDLE:
            ref = evidence["catalog"][k]["game"]["events"]
            check([e["event"]] == ref, "Event")
            i = 4 * ref[0]["frame"]
            focus = h["origin"][i] + h["rotation"][i] @ prop.FOCUS
            check(np.allclose(focus, e["actor_space_m"]), "Focus drift")
            check(np.allclose(h["rotation"][i, :, 2], e["direction"]), "Aim drift")
        r = out["clips"][k] = dict(
            keys=keys,
            sha256={p.name: sha256(p.read_bytes()).hexdigest() for p in paths},
            finger_surface_checks=2 * keys,
            peak_angular_step_deg=max(kin["peak_step_deg"].values()),
            fk_error_mm=kin["fk_error_mm"],
        )
        check(
            r["fk_error_mm"] < 0.001 and r["peak_angular_step_deg"] < 8,
            "Kinematic discontinuity",
        )
        for s in ["Left", "Right"]:
            body = kin[s]
            check(
                len(body["finger_checks"]) == keys
                and not any(body["finger_checks"].values()),
                "Hand self-contact",
            )
            check(not any(row["arm_core"][s] for row in a), "Arm crosses trunk")
            check(
                body["foot_drift_mm"] < 0.001
                and body["wrist_peak_deg"] < 25
                and body["wrist_lateral_peak_deg"] < 20,
                "Ankle or wrist",
            )
            low, high = body["axial_hinge_frame_range_deg"]
            check(15 < low < high < 160, "Arm orientation")
            g = [
                v
                for row in a
                for name, v in row["digits_mm"].items()
                if name.startswith(s)
            ]
            check(len(g) == 5 * keys and min(g) > 0 and max(g) < 2, "Five-finger fit")
            mid = clearance[k]["120"][s]
            check(
                mid["samples"] == 2 * keys - 1
                and mid["min_envelope_mm"] > 0
                and not mid["crossings"],
                "Interpolated grip",
            )
            lower = feet[k][s]
            for key, limit in [
                ("floor_mm", 0.02),
                ("lateral_deg", 15),
                ("sagittal_deg", 33),
                ("lower_leg_yaw_deg", 19),
            ]:
                check(max(map(abs, lower[key])) < limit, "Boot support")
            r[s] = dict(
                digits_min_max_mm=[min(g), max(g)],
                shaft_envelope_min_mm_240=mid["min_envelope_mm"],
                wrist_deg=body["wrist_peak_deg"],
                lateral_deg=body["wrist_lateral_peak_deg"],
                swivel_deg=[low, high],
                elbow_flexion_deg=body["elbow_flexion_min_max_deg"],
                midpoint_slip_mm=e["interpolation"]["120Hz"][s]["midpoint_error_mm"],
                forearm_hand_to_core_vertex_mm=min(
                    v[s]["arm_to_trunk_nearest_vertices_mm"] for v in a
                ),
                arm_core_intersection_frames=0,
                hand_crossing_frames=0,
                shaft_intersection_frames=0,
            )
        total += keys
        print(k, "ok", keys)
    check(total == 604, "Total")
    helper = load("arc_comparison.json")
    check(
        not any(helper[s]["samples_with_hits"] for s in ["Left", "Right"]),
        "Comparison arc",
    )
    helper_path = OUT.parent / helper["prop"]
    helper["sha256"] = sha256(helper_path.read_bytes()).hexdigest()
    old = dict(np.load(OUT / (ARC + "_34.npz")))
    p = dict(np.load(helper_path))
    check(all(np.allclose(p[k][::8], old[k], atol=1e-6) for k in p), "Comparison match")
    out["optional_comparison"] = helper
    out["sample_total"] = total
    (OUT.parent / "audit.json").write_text(json.dumps(out, indent=2), encoding="utf8")


if __name__ == "__main__":
    run()
