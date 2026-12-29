"""Event-space review for the revised motions. Metres, +X actor left, +Y vertical, +Z forward."""

import json
import numpy as np
from motion430_stage import require
from motion626_parts import matrix
from motion429_hands import BASE


def read(folder):
    return json.loads((BASE / folder).read_bytes())


def proof(tag, row, frames, props):
    k = row["clip"]
    n = row["design"]
    if n in (746, 757):
        from motion757_prop import geometry, mark

        report = read(
            "motion746/advance/skin.json" if n == 746 else "motion757/skin.json"
        )[k]
        require(
            report["sha256"] == row["source"]
            and not report["limb_crossings"]
            and not report["tool_crossings"],
            k + " verified skin",
        )
        props["grip_span_mm"] = 490
        props["motion_space"] = (
            "Hips carries travel. Do not add independent root movement."
        )
        if n == 746:
            cue = read("motion746/advance/event.json")[k]
            if "target" not in cue:
                return
            i = 16 if k.endswith("front") else 18
            previous = cue["target"]
        else:
            event = read("motion742/body/events.json")[k]["contact"]
            i = event["frame_30"]
            previous = event["face_point_m"]
            motion = read("motion757/transfer.json")[k]
            props.update(travel_m=motion["end_m"], prior_travel_m=motion["root_old"][2])
        m = matrix(frames, row["held"])[i]
        pts = geometry(k)[0] @ m[:3, :3].T + m[:3, 3]
        contact = m[:3, :3] @ mark(k) + m[:3, 3]
        if k == "chr_atk_axe_hammer_2h_dash":
            contact = pts[pts[:, 1].argmin()]
            require(
                -0.0001 <= contact[1] < 0.008
                and contact[2] > 1
                and abs(contact[0]) < 0.16,
                k + " ground",
            )
        if n == 757:
            mark_info = read("motion757/markers.json")[k]
            require(
                np.linalg.norm(contact - mark_info["actual"]) < 1.0e-5,
                k + " face mismatch",
            )
            props.update(
                game_marker_m=mark_info["marker"],
                prior_surface_distance_mm=mark_info["distance_to_old_mm"],
            )
        else:
            props["game_marker_m"] = contact.tolist()
        delta = float(np.linalg.norm(contact - previous) * 1000)
        props.update(
            event_frame_30=i,
            contact_m=contact.tolist(),
            legacy_contact_m=previous,
            marker_delta_mm=delta,
        )
        if k != "chr_atk_axe_hammer_2h_dash":
            require(delta < 12, k + " offset " + str(delta))
        return
    if n == 740:
        metrics = read("motion740/E/metrics.json")[k]["Right"]
        props["rear_elbow_min_drop_mm"] = metrics["min_drop_mm"]
        require(metrics["min_drop_mm"] > 40, k)
        return
    if n == 741:
        props.update(grip_span_mm=420, event_frame_30=17, front_to_balance_mm=116.7)
        return
    if n in (747, 748, 752, 763):
        i = row["event"]
        if not i:
            return
        if n == 747:
            from motion747_prop import MUZZLE as tip
        elif n == 748:
            from motion748_props import weapon

            tip = weapon(k).MUZZLE
        else:
            from motion752_prop import make

            tip = make(row["held"])[1]
            if n == 763:
                tip = np.array(row["muzzle"])
        T = matrix(frames, row["held"])[i]
        p = T[:3, 3] + T[:3, :3] @ tip
        a = T[:3, 2]
        require(a[2] > 0.84, k + " direction")
        props.update(
            event_frame_30=i, muzzle_at_event=p.tolist(), aim_at_event=a.tolist()
        )
        # Keep designer markers distinct from game contract data.
        generic = read("motion614/body/events.json")
        heavy = read("motion603/body/events.json")
        target = None
        if k in generic:
            target = generic[k]["target"]
        if k in heavy:
            target = heavy[k]["attack"]["target_m"]
        if target is None:
            return
        dst = np.array(target)
        ray = p + a * (dst[2] - p[2]) / a[2]
        if k.endswith("arc"):
            require(a[1] > 0.25, k + " rising arc")
            ray[1] = dst[1]
            props["trajectory"] = "arc"
        else:
            props["trajectory"] = "cone" if k.endswith("cone") else "line"
        error = float(np.linalg.norm(ray - dst) * 1000)
        require(error < (0.6 if k in generic else 40), k + " target marker")
        props.update(
            target_m=ray.tolist(), prior_marker_m=target, marker_delta_mm=error
        )
