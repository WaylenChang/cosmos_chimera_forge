"""Game event anchors and inspection geometry for the 603 fantasy launcher."""

import json
import numpy as np
from motion603_body import (
    OUT,
    BASE,
    CLIPS,
    IDLE,
    CONE,
    LINE,
    ARC,
    KEY,
    check,
    prop,
    rot,
)


def inspect(k, q, game):
    M = q["rotation"]
    P = q["origin"] + M @ prop.MUZZLE
    F = M[:, :, 2]
    butt = q["origin"] + M @ prop.PAD
    entry = dict(
        loop=game["loop"],
        root_motion=False,
        events=game["events"],
        prop="HeavyCrossbow T3, shoulder variant",
        muzzle_local_m=prop.MUZZLE.tolist(),
        muzzle_local_direction=[0, 0, 1],
        muzzle_world_m_30=P[::4].round(7).tolist(),
        unit_forward_30=F[::4].round(7).tolist(),
        preview_only=True,
        attack=None,
    )
    if k == IDLE:
        check(not game["events"] and np.min(F[:, 2]) > 0.98, "Rest")
        return entry
    (ev,) = game["events"]
    i = 4 * ev["frame"]
    check(
        ev["name"] == "ev_spawn_fx" and np.isclose(q["time"][i], ev["frame"] / 30),
        "FX timing",
    )
    muzzle = P[i]
    forward = F[i]
    check(np.isclose(forward[0], 0, atol=1e-6) and forward[2] > 0.89, "Front lane")
    aim = entry["attack"] = dict(
        index_120=i,
        frame_30=ev["frame"],
        time_s=ev["frame"] / 30,
        muzzle_world_m=muzzle.tolist(),
        direction=forward.tolist(),
    )
    # The visualization uses arbitrary local review ranges and no physics or damage parameters.
    elev = np.rad2deg(np.arcsin(F[:, 1]))
    window = np.arange(i, min(i + 32, len(P)))
    j = window[elev[window].argmax()]
    travel = (butt[i] - butt[window]) @ forward
    kick = float(elev[j] - elev[i])
    check(kick > 5 and travel.max() > 0.012, "Recoil")
    aim.update(
        pitch_deg=float(elev[i]),
        lift_peak_deg=kick,
        lift_peak_index_120=int(j),
        shoulder_retreat_mm=float(travel.max() * 1000),
    )
    if k == LINE:
        marks = muzzle + np.array([3.2, 6.4])[:, None] * forward
        aim.update(points_m=marks.tolist(), target_m=marks[0].tolist(), kind="piercing")
        check(
            np.max(np.linalg.norm(np.cross(marks - muzzle, forward), axis=1)) < 1e-6,
            "Pierce",
        )
    if k == CONE:
        rays = rot("y", np.array([-12.0, -6.0, 0.0, 6.0, 12.0])) @ forward
        marks = muzzle + 3.0 * rays / rays[:, 2, None]
        aim.update(
            rays=rays.tolist(),
            points_m=marks.tolist(),
            target_m=marks[2].tolist(),
            kind="fan",
        )
        check(np.all(np.diff(marks[:, 0]) > 0) and np.allclose(rays[2], forward), "Fan")
    if k == ARC:
        # A quadratic visual guide starts tangent to the muzzle and ends on the ground.
        a = muzzle
        b = a + forward * (3.4 / forward[2])
        c = np.array([a[0], 0, a[2] + 6.8])
        t = np.linspace(0, 1, 29)[:, None]
        marks = (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
        aim.update(
            control_points_m=[a.tolist(), b.tolist(), c.tolist()],
            points_m=marks.tolist(),
            target_m=c.tolist(),
            kind="lob",
        )
        check(
            marks[:, 1].min() >= 0
            and marks[:, 1].max() > a[1] + 0.4
            and np.all(np.diff(marks[:, 2]) > 0),
            "Arc",
        )
    return entry


def run():
    evidence = json.loads((BASE / "motion603/landmarks.json").read_bytes())
    result = {}
    for k in CLIPS:
        game = evidence["catalog"][k]["game"]
        q = dict(np.load(OUT / (k + f"_{4 * max(KEY[k]) + 1}.npz")))
        item = result[k] = inspect(k, q, game)
        item["sources"] = [
            dict(page=p["page"], url=p["url"], frames=p["interval"], limit=p["limit"])
            for p in evidence["events"][k]
        ]
        print(
            k,
            item["attack"]
            and {
                key: value
                for key, value in item["attack"].items()
                if key not in ("rays", "points_m", "control_points_m")
            },
        )
    (OUT / "events.json").write_text(json.dumps(result, indent=2), encoding="utf8")


if __name__ == "__main__":
    run()
