"""Verify the 576 hammer idle against 486 and both playback grids."""

import json
from hashlib import sha256
import numpy as np
from motion562_sync import traces
from motion576_body import OUT, BASE, SRC, CLIPS, prop, check, read
from motion434_screen import fk


def slip(doc, arr, seq, bones):
    q = traces(seq, bones)
    m, d = fk(doc, arr, q)
    out = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        wrist = m[side + "Hand"][:, :3, 3]
        palm = d[side + "Hand"][:, :3, :3]
        w, r = prop.palm(s)
        center = np.array([0.0, prop.LEFT * s, 0.0])
        desired = q["origin"] + q["rotation"] @ center
        actual = wrist + palm @ (r.T @ (center - w))
        gap = np.linalg.norm(actual - desired, axis=1) * 1000
        axis = palm[:, :, 2] * -s
        errors = np.degrees(
            np.arccos((axis * q["rotation"][:, :, 1]).sum(1).clip(-1, 1))
        )
        foot = m[side + "Foot"][:, :3, 3]
        out[side] = {
            "key_error_mm": float(gap[::2].max()),
            "midpoint_error_mm": float(gap[1::2].max()),
            "midpoint_axis_deg": float(errors[1::2].max()),
            "midpoint_foot_mm": float(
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
    evidence = json.loads((BASE / "motion486/landmarks.json").read_bytes())
    feet = readback("feet.json")
    out = {}
    events = {}
    for k in CLIPS:
        paths = [OUT / (k + f"_{n}.npz") for n in (60, 237)]
        b, q = [dict(np.load(p)) for p in paths]
        check(
            set(b)
            == set(q)
            == set(core) | {"origin", "rotation", "time", "hip", "visible", "held"},
            "Channels",
        )
        check(all(np.array_equal(q[n][::4], v) for n, v in b.items()), "Decimation")
        check(
            all(
                np.allclose(v[0], v[-1], atol=1e-5) for n, v in q.items() if n != "time"
            ),
            "Seam",
        )
        check(np.max(abs(np.linalg.det(q["rotation"]) - 1)) < 1e-5, "Rotation")
        kin = readback(k + "_kinematics.json")
        contacts = list(readback(k + "_contact.json").values())
        check(
            len(contacts) == 237 and not any(r["crossings"] for r in contacts),
            "Contact",
        )
        p = evidence["events"][k][0]
        center = q["origin"] + q["rotation"] @ np.array([0, 1.006 - prop.PIVOT, 0])
        ray = q["rotation"][:, :, 1]
        angle = np.rad2deg(np.arctan2(ray[:, 1], -ray[:, 0]))
        check(
            max(angle) < -5
            and min(angle) > -40
            and np.max(center[:, 0]) < -0.4
            and min(center[:, 1]) > 0.5,
            "Hammer direction",
        )
        events[k] = dict(
            loop=True,
            root_motion=False,
            event=None,
            target=None,
            attention=[0, 0, 1],
            head_center_m=center[::4].round(6).tolist(),
            projected_tilt_deg=[min(angle), max(angle)],
            source=p["page"],
            url=p["url"],
            frame_indices=[row["frame"] for row in p["observations"]],
            source_limit=p["limit"],
        )
        report = out[k] = dict(
            keys=len(q["time"]),
            asset_hash=prop.PIN,
            hashes={p.name: sha256(p.read_bytes()).hexdigest() for p in paths},
            interpolation={
                "120Hz": slip(doc, arr, q, core),
                "30Hz": slip(doc, arr, b, core),
            },
            peak_step_deg=max(kin["peak_step_deg"].values()),
            prop_crossings=0,
        )
        check(report["peak_step_deg"] < 1.5 and kin["fk_error_mm"] < 0.001, "FK")
        for s in ("Left", "Right"):
            gaps = [
                v
                for r in contacts
                for n, v in r["digits_mm"].items()
                if n.startswith(s)
            ]
            check(
                len(gaps) == 237 * 5 and min(gaps) > 0 and max(gaps) < 2, "Finger fit"
            )
            check(not any(row["arm_core"][s] for row in contacts), "Arm")
            arm = kin[s]
            check(
                len(arm["finger_checks"]) == 237
                and not any(arm["finger_checks"].values()),
                "Finger crossing",
            )
            check(
                arm["wrist_peak_deg"] < 25 and arm["wrist_lateral_peak_deg"] < 20,
                "Wrist angles",
            )
            check(
                10 < min(arm["axial_hinge_frame_range_deg"])
                and max(arm["axial_hinge_frame_range_deg"]) < 160,
                "Arm swivel",
            )
            lower = feet[k][s]
            for name, limit in [
                ("floor_mm", 0.02),
                ("lateral_deg", 15),
                ("sagittal_deg", 33),
                ("lower_leg_yaw_deg", 19),
            ]:
                check(max(map(abs, lower[name])) < limit, "Boot support")
            report[s] = dict(
                digit_clearance_mm=[min(gaps), max(gaps)],
                wrist_deg=arm["wrist_peak_deg"],
                lateral_deg=arm["wrist_lateral_peak_deg"],
                swivel_deg=arm["axial_hinge_frame_range_deg"],
                elbow_deg=arm["elbow_flexion_min_max_deg"],
                arm_core_crossing_frames=0,
                interdigit_crossing_frames=0,
            )
        print(k, report)
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")
    (OUT.parent / "audit.json").write_text(json.dumps(out, indent=2), encoding="utf8")


if __name__ == "__main__":
    run()
