"""620 target event positions and chain checks on the 120 Hz viewer grid."""

import json
import numpy as np
from motion620_body import OUT, CLIPS, KEY, EVENT, REAP, prop, check
from motion620_verify import surface_distance


def inspect():
    study = json.loads((OUT.parent / "landmarks.json").read_bytes())
    events = {}
    for k in CLIPS:
        q = dict(np.load(OUT / f"{k}_{4 * max(KEY[k]) + 1}.npz"))
        j = 4 * EVENT[k]
        M, o = q["rotation"], q["origin"]
        p, _, tri = prop.geometry(k)
        floor = (M[:, 1] @ p.T).min(1) + o[:, 1]
        check(floor.min() > 0.1, "Ground clearance")
        motion = {}
        if k == REAP:
            local = np.array([0, 1.08 - 0.111 - 0.022, 0.35])
            track = o + M @ local
            target = track[j]
            distance = surface_distance(
                np.einsum("ni,nij->nj", target - o, M), p[tri], 1.5
            )
            check(
                distance[j] < 1e-5 and distance[:j].min() > 0.005, "Blade review target"
            )
            check(
                0.5 < target[1] < 0.83
                and track[j - 15, 0] < -0.60
                and track[j + 18, 0] > 0.8
                and track[j + 24, 2] < target[2] - 0.5,
                "Low sweep and pull",
            )
            motion = dict(
                trace="inner edge",
                local_m=local.tolist(),
                direction="Load on actor right, pass left across +Z, then retract toward -Z.",
                edge_direction=M[j, :, 2].tolist(),
                distance_to_surface_mm=(distance * 1000).round(4).tolist(),
            )
        else:
            cord = dict(np.load(OUT / f"{k}_chain.npz"))
            check(np.array_equal(cord["time"], q["time"]), "Time grid")
            curve = cord["nodes"]
            check(
                curve.shape == (len(o), 25, 3)
                and np.allclose(curve[0], curve[-1], atol=1e-6),
                "Cord endpoints",
            )
            check(
                np.allclose(
                    curve[:, 0], cord["origin"] + prop.EYE * cord["rotation"][:, :, 1]
                ),
                "Left spool outlet",
            )
            track = curve[:, -1]
            length = np.linalg.norm(np.diff(curve, axis=1), axis=2).sum(1)
            check(
                track[:, 2].argmax() == j
                and track[j - 10, 2] < 1.3
                and track[j + 20, 2] < 1.28
                and length[j] > 0.90,
                "Throw and recovery",
            )
            check(curve[:, :, 1].min() > 0.25, "Cord floor")
            target = track[j] + [0, 0, prop.BALL]
            motion = dict(
                trace="weight center",
                direction="Left-hand orbit, advance +Z, retract -Z to left hand. Right hand holds sickle throughout.",
                peak_index=int(track[:, 2].argmax()),
                center_m=track[j].tolist(),
                radius_m=prop.BALL,
                chain_vertices=25,
                variable_deployed_length_m=[float(length.min()), float(length.max())],
                nodes="world meters",
                launch_interval_30=[12, 16],
                recovery_interval_30=[16, 31],
            )
        velocity = 60 * (track[j + 1] - track[j - 1])
        check(abs(target[0]) < 0.13 and target[2] > 1.17, "Target")
        report = dict(
            frame_30=EVENT[k],
            index_120=j,
            time_s=j / 120,
            point_m=target.tolist(),
            velocity_m_s=velocity.tolist(),
            min_main_prop_above_floor_m=float(floor.min()),
            target_forward=[0, 0, 1],
            review_only=True,
            **motion,
        )
        contract = study["catalog"][k]
        check(
            all(v == contract["game"]["events"] for v in contract["modes"].values()),
            "Variant timing",
        )
        events[k] = dict(
            loop=False,
            root_motion=False,
            events=contract["game"]["events"],
            contact=report,
        )
        print(k, target.round(4), velocity.round(3))
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")


if __name__ == "__main__":
    inspect()
