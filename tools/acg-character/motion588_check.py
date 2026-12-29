"""Verify the 588 great sword against the video evidence and both playback grids."""

import json
from hashlib import sha256
import numpy as np
from motion562_sync import traces
from motion588_body import OUT, BASE, SRC, CLIPS, DASH, IDLE, KEY, prop, check, read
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
        axis = palm[:, :, 2]
        errors = np.degrees(
            np.arccos((axis * q["rotation"][:, :, 1]).sum(1).clip(-1, 1))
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


def target_distance(q, point):
    # Nearest point on the skinned-in-world sword triangle soup. Transform the
    # stationary review target to hilt space to avoid replicating the whole mesh.
    p, _, faces = prop.geometry()
    delta = point - q["origin"]
    local = np.einsum("ni,nij->nj", delta, q["rotation"])
    a, b, c = p[faces].transpose(1, 0, 2)
    x = local[:, None, :] - a
    u, v = b - a, c - a
    n = np.cross(u, v)
    denom = (n * n).sum(-1)
    check(denom.min() > 1e-19, "Invalid sword triangle")
    du = (np.cross(x, v) * n).sum(-1) / denom
    dv = (np.cross(u, x) * n).sum(-1) / denom
    projected = np.where(
        (du >= 0) & (dv >= 0) & (du + dv <= 1),
        np.abs((x * n).sum(-1)) / np.sqrt(denom),
        np.inf,
    )
    distance = projected.min(1)
    for base, end in [(a, b), (b, c), (c, a)]:
        axis = end - base
        r = local[:, None, :] - base
        w = np.clip((r * axis).sum(-1) / (axis * axis).sum(-1), 0, 1)
        distance = np.minimum(
            distance, np.linalg.norm(r - axis * w[:, :, None], axis=-1).min(1)
        )
    return distance


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    core = json.loads((BASE / "motion429/rig.json").read_bytes())["core"]
    evidence = json.loads((BASE / "motion588/landmarks.json").read_bytes())
    feet = readback("feet.json")
    out = {}
    rest = {}
    events = {}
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
        displacement = np.zeros_like(q["hip"])
        if k == DASH:
            root = OUT / f"{k}_root.npz"
            paths.append(root)
            r = dict(np.load(root))
            displacement = r["displacement"]
            check(
                np.array_equal(q["time"], r["time"])
                and np.allclose(displacement[-1], [0, 0, 0.334])
                and np.all(np.diff(displacement[:, 2]) >= 0),
                "Travel",
            )
        for name, v in q.items():
            if name == "time":
                continue
            if name in ("origin", "hip"):
                v = v - displacement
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
        loc = prop.edge()
        points = q["origin"] + q["rotation"] @ loc
        tip = q["origin"] + q["rotation"] @ np.array(
            [0, prop.geometry()[0][:, 1].max(), 0]
        )
        check(tip[:, 1].min() > 0.15, "Blade floor")
        check(
            contract["frames"] == len(b["time"])
            and contract["loop"] == (k == IDLE)
            and contract["root_motion"] == (k == DASH),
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
        contact = None
        if k == DASH:
            j = 4 * contract["events"][0]["frame"]
            point = points[j]
            velocity = (points[j + 1] - points[j - 1]) * 60
            normal = q["rotation"][j, :, 2]
            edge_speed = float(normal @ velocity)
            check(
                j == 56
                and edge_speed > 5
                and velocity[1] < -5
                and abs(point[0]) < 0.12
                and 1.12 < point[1] < 1.59
                and point[2] > 1.13,
                "Impact",
            )
            distance = target_distance(q, point)
            check(
                distance[j] < 1e-7
                and distance[:j].min() > 0.02
                and distance[j + 1 :].min() > 0.02,
                "Blade timing",
            )
            contact = dict(
                test_sphere_radius_mm=20,
                distance_at_120Hz_mm=np.round(distance * 1000, 4).tolist(),
                frame_30=14,
                index_120=j,
                time_s=j / 120,
                point_m=point.tolist(),
                edge_local_m=loc.tolist(),
                target_forward=[0, 0, 1],
                edge_normal=normal.tolist(),
                edge_velocity_m_s=velocity.tolist(),
                closing_speed_m_s=edge_speed,
                review_only=True,
            )
        else:
            check(min(tip[:, 1]) > 1.9 and max(tip[:, 0]) < -0.12, "Ready direction")
        events[k] = dict(
            loop=k == IDLE,
            root_motion=k == DASH,
            events=contract["events"],
            travel_m=displacement[-1].tolist(),
            root_note="Already in hip and origin, extract once only.",
            prop="project greatsword tier 3",
            contact=contact,
            tip_m=tip[::4].round(6).tolist(),
            sources=[
                dict(
                    page=phase["page"],
                    url=phase["url"],
                    frame_indices=[row["frame"] for row in phase["observations"]],
                    limit=phase["limit"],
                )
                for phase in evidence["events"][k]
            ],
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
        check(report["peak_step_deg"] < 10 and kin["fk_error_mm"] < 0.001, "FK")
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
                ("support_drift_mm", 0.12),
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
