"""Determine focus events, prove decimation parity, and measure interpolated hand slip."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from motion562_body import OUT, BASE, SRC, CLIPS, ARC, IDLE, CONE, prop, check, read
from motion434_screen import fk


def traces(seq, bones):
    # Test midpoint interpolation in addition to the original sample times.
    n = len(seq["time"])
    grid = np.arange(n)
    t = np.arange(2 * n - 1) * 0.5

    def coords(v):
        return np.stack([np.interp(t, grid, j) for j in v.T], axis=1)

    q = {k: Slerp(grid, R.from_quat(seq[k]))(t).as_quat() for k in bones}
    q["hip"] = coords(seq["hip"])
    q["time"] = t * (seq["time"][-1] / (n - 1))
    q["origin"] = coords(seq["origin"])
    q["rotation"] = Slerp(grid, R.from_matrix(seq["rotation"]))(t).as_matrix()
    return q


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
        axis = palm[:, :, 2] * s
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


def marker(clip, q, game):
    n = game["frames"]
    result = {
        "game_frames": n,
        "root_motion": False,
        "loop": clip == IDLE,
        "event": None,
        "focus_local_m": prop.FOCUS.tolist(),
    }
    if clip == IDLE:
        result.update(target=None, look_direction=[0, 0, 1])
        return result
    (event,) = game["events"]
    frame = event["frame"]
    idx = 4 * frame
    check(
        frame == (18 if clip == ARC else 14) and event["name"] == "ev_spawn_fx",
        "Emission contract",
    )
    r = q["rotation"][idx]
    start = q["origin"][idx] + r @ prop.FOCUS
    aim = r[:, 2]
    # Short preview targets only. This has no gameplay range or damage authority.
    distance = {ARC: 3.30, CONE: 4.10}.get(clip, 4.55)
    center = start + aim * distance
    annotation = {}
    if clip == ARC:
        # A quadratic preview guide whose first tangent is the actual ring normal.
        center[1] = 1.18
        guide = start + aim * (distance / 2)
        annotation = {
            "arc_bezier_control_m": guide.tolist(),
            "arc_endpoint_m": center.tolist(),
            "elevation_deg": float(np.degrees(np.arcsin(aim[1]))),
        }
    if clip == CONE:
        annotation = {
            "group_preview_m": [
                (
                    start + R.from_euler("y", deg, degrees=True).apply(aim) * distance
                ).tolist()
                for deg in [-17, 0, 17]
            ],
            "sweep_yaw_deg": [
                float(np.degrees(np.arctan2(mat[0, 2], mat[2, 2])))
                for mat in q["rotation"][::4][10:20]
            ],
        }
    result.update(
        event=event,
        high_key=idx,
        sample_time_s=frame / 30,
        actor_space_m=start.tolist(),
        direction=aim.tolist(),
        target=center.tolist(),
        **annotation,
    )
    check(aim[2] > 0.8 and abs(center[0]) < 0.20 and center[2] > 3, "Target")
    return result


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    data = json.loads((BASE / "motion550/landmarks.json").read_bytes())
    core = json.loads((BASE / "motion429/rig.json").read_bytes())["core"]
    entries = {}
    rest = None
    for clip in CLIPS:
        game = data["catalog"][clip]["game"]
        n = game["frames"]
        a, b = [dict(np.load(OUT / f"{clip}_{t}.npz")) for t in (4 * (n - 1) + 1, n)]
        check(
            set(a)
            == set(b)
            == set(core) | {"rotation", "origin", "time", "hip", "visible", "held"},
            "Channels",
        )
        for k in a:
            check(
                np.array_equal(a[k][::4], b[k]) and np.isfinite(a[k]).all(),
                "Decimation",
            )
        check(
            a["visible"].all()
            and a["held"].all()
            and np.max(np.abs(np.linalg.det(a["rotation"]) - 1)) < 1e-6,
            "Rigid",
        )
        if rest is None:
            rest = a
        for k in set(core) | {"hip", "origin", "rotation"}:
            check(np.allclose(rest[k][0], a[k][[0, -1]], atol=1e-6), "Seam " + k)
        entry = marker(clip, a, game)
        entry["study_branches"] = [p["phase"] for p in data["events"][clip]]
        entry["interpolation"] = {
            hz: slip(doc, arr, q, core) for hz, q in [("120Hz", a), ("30Hz", b)]
        }
        print(
            clip,
            entry["target"],
            [
                (hz, max(v["midpoint_error_mm"] for v in e.values()))
                for hz, e in entry["interpolation"].items()
            ],
        )
        entries[clip] = entry
    (OUT / "events.json").write_text(json.dumps(entries, indent=2), encoding="utf8")


if __name__ == "__main__":
    run()
