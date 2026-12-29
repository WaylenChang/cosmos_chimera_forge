"""Verify the 603 shoulder series against the video evidence and both playback grids."""

import json
from hashlib import sha256
import numpy as np
from motion562_sync import traces
from motion603_body import OUT, BASE, SRC, CLIPS, IDLE, KEY, prop, check, read
from motion603_events import inspect
from motion434_screen import fk


def slip(doc, arr, seq, bones):
    q = traces(seq, bones)
    m, d = fk(doc, arr, q)
    out = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        wrist = m[side + "Hand"][:, :3, 3]
        palm = d[side + "Hand"][:, :3, :3]
        w, r = prop.palm(s)
        center = prop.seat(s)
        desired = q["origin"] + q["rotation"] @ center
        actual = wrist + palm @ (r.T @ (-w))
        gap = np.linalg.norm(actual - desired, axis=1) * 1000
        axis = palm[:, :, 2]
        errors = np.degrees(
            np.arccos((axis * (q["rotation"] @ prop.tilt(s)[:, 1])).sum(1).clip(-1, 1))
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
    evidence = json.loads((BASE / "motion603/landmarks.json").read_bytes())
    feet = readback("feet.json")
    out = {}
    rest = {}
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
        for name, v in q.items():
            if name == "time":
                continue
            check(np.allclose(v[0], v[-1], atol=1e-5), "Seam " + name)
            if k == IDLE:
                rest[name] = v[0]
            else:
                check(np.allclose(v[0], rest[name], atol=1e-5), "Mismatch " + name)
        check(np.max(abs(np.linalg.det(q["rotation"]) - 1)) < 1e-5, "Rotation")
        kin = readback(k + "_kinematics.json")
        contacts = list(readback(k + "_contact.json").values())
        check(
            len(contacts) == N and not any(r["crossings"] for r in contacts), "Contact"
        )
        contract = evidence["catalog"][k]["game"]
        check(
            contract["frames"] == len(b["time"])
            and contract["loop"] == (k == IDLE)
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
        entry = inspect(k, q, contract)
        check(
            all(events[k][field] == item for field, item in entry.items()),
            "FX contract",
        )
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
            asset_hash=prop.PIN,
            hashes={p.name: sha256(p.read_bytes()).hexdigest() for p in paths},
            interpolation={
                "120Hz": slip(doc, arr, q, core),
                "30Hz": slip(doc, arr, b, core),
            },
            peak_step_deg=max(kin["peak_step_deg"].values()),
            prop_crossings=0,
        )
        pad = [r["pad_to_skin_mm"] for r in contacts]
        report["pad_center_to_skin_mm"] = [min(pad), max(pad)]
        check(report["peak_step_deg"] < 4 and kin["fk_error_mm"] < 0.001, "FK")
        for s in ("Left", "Right"):
            gaps = [
                v
                for r in contacts
                for n, v in r["digits_mm"].items()
                if n.startswith(s)
            ]
            check(len(gaps) == N * 5 and min(gaps) > 0 and max(gaps) < 2, "Finger fit")
            check(not any(row["arm_core"][s] for row in contacts), "Arm")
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
                and max(arm["axial_hinge_frame_range_deg"]) < 160,
                "Arm swivel",
            )
            lower = feet[k][s]
            for name, limit in [
                ("floor_mm", 0.05),
                ("ankle_delta_mm", 0.01),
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

    (OUT.parent / "audit.json").write_text(json.dumps(out, indent=2), encoding="utf8")


if __name__ == "__main__":
    run()
