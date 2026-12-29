"""Time, placement and contact references for 610 viewer and gameplay testing."""

import json
import numpy as np
from motion610_body import (
    OUT,
    CLIPS,
    KEY,
    EVENT,
    RUSH,
    GROUND,
    FRONT,
    BURST,
    prop,
    check,
)


def target_distance(k, q, point):
    # Nearest point on the skinned-in-world weapon triangle soup. Transform the
    # stationary review target to hilt space to avoid replicating the whole mesh.
    p, _, faces = prop.geometry(k)
    delta = point - q["origin"]
    local = np.einsum("ni,nij->nj", delta, q["rotation"])
    a, b, c = p[faces].transpose(1, 0, 2)
    x = local[:, None, :] - a
    u, v = b - a, c - a
    n = np.cross(u, v)
    denom = (n * n).sum(-1)
    check(denom.min() > 1e-19, "Invalid tool triangle")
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
        w = np.clip((r * axis).sum(-1) / np.maximum(1e-16, (axis * axis).sum(-1)), 0, 1)
        distance = np.minimum(
            distance, np.linalg.norm(r - axis * w[:, :, None], axis=-1).min(1)
        )
    return distance


def inspect(source=None):
    study = json.loads((source or OUT.parent / "landmarks.json").read_bytes())
    events = {}
    for k in CLIPS:
        q = dict(np.load(OUT / f"{k}_{4 * max(KEY[k]) + 1}.npz"))
        j = 4 * EVENT[k]
        M, o = q["rotation"], q["origin"]
        p = prop.geometry(k)[0]
        distance_above = (M[:, 1] @ p.T).min(1) + o[:, 1]
        check(distance_above.min() > 0.001, "Ground clearance")
        if k == GROUND:
            check(
                distance_above.argmin() == j and distance_above[j] < 0.004,
                "Ground plant",
            )
            loc = p[(M[j, 1] @ p.T).argmin()]
        else:
            loc = prop.mark(k)
        track = o + M @ loc
        velocity = 60 * (track[j + 1] - track[j - 1])
        forward = M[j, :, 2]
        point = track[j].copy()
        if k == GROUND:
            point[1] = 0
        distance = target_distance(k, q, point)
        check(distance[j] < 0.004 and distance[:j].min() > 0.012, "Review target")
        check(
            abs(point[0]) < 0.32 and point[2] > 0.99 and velocity @ forward > 1,
            "Strike direction",
        )
        check(
            velocity[1] < -1 if k in (FRONT, GROUND) else velocity[0] > 3,
            "Strike plane",
        )
        effect = None
        if k == BURST:
            (fx,) = [
                e["frame"]
                for e in study["catalog"][k]["game"]["events"]
                if e["name"] == "ev_spawn_fx"
            ]
            center = q["hip"][4 * fx].copy()
            center[1] = 0
            effect = dict(
                frame_30=fx,
                center_m=center.tolist(),
                suggested_radius_m=float(np.linalg.norm((point - center)[[0, 2]])),
                plane="XZ",
                note="Optional review circle only. No runtime hitbox or effect changes.",
            )
        report = dict(
            frame_30=EVENT[k],
            index_120=j,
            time_s=j / 120,
            point_m=point.tolist(),
            face_point_m=track[j].tolist(),
            local_m=loc.tolist(),
            face_normal=forward.tolist(),
            velocity_m_s=velocity.tolist(),
            closing_speed_m_s=float(velocity @ forward),
            min_tool_above_floor_m=float(distance_above.min()),
            distance_to_mesh_mm=(distance * 1000).round(4).tolist(),
            samples_inside_12mm_surface_band=np.where(distance < 0.012)[0].tolist(),
            gate="One event only, fixed review marker can also meet back face or return stroke.",
            review_only=True,
        )
        events[k] = dict(
            loop=False,
            scope="two_handed",
            root_motion=k in RUSH,
            travel_m=[0, 0, RUSH[k][0] if k in RUSH else 0],
            root_note="Already in hip and origin. Extract once only.",
            target_forward=[0, 0, 1],
            events=study["catalog"][k]["game"]["events"],
            contact=report,
            effect=effect,
            prop="axe" if k in (BURST, GROUND) else "hammer",
        )
        print(
            k,
            point.round(4),
            velocity.round(3),
            report["samples_inside_12mm_surface_band"],
        )
    (OUT / "events.json").write_text(json.dumps(events, indent=2), encoding="utf8")
    return events


if __name__ == "__main__":
    inspect()
