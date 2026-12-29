"""Subsampled socket track from animated hands. No 240 Hz character resampling output."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from motion524_body import (
    CLIPS,
    DASH,
    OUT,
    SRC,
    read,
    check,
    unit,
    prop,
    tr,
    mv,
)
from motion434_screen import fk


def maxmm(d):
    return float(np.linalg.norm(d, axis=1).max() * 1000)


def process(doc, arr, k):
    q = dict(np.load(OUT / (k + ".npz")))
    t = q["time"]
    u = np.arange((len(t) - 1) * 8 + 1) / 240

    def interp(a):
        return np.stack([np.interp(u, t, x) for x in a.T], 1)

    dense = {
        key: Slerp(t, R.from_quat(x))(u).as_quat()
        for key, x in q.items()
        if x.shape == (len(t), 4)
    }
    dense.update(time=u, hip=interp(q["hip"]))
    m, _ = fk(doc, arr, dense)
    M = Slerp(t, R.from_matrix(q["rotation"]))(u).as_matrix()
    C = interp(q["origin"])
    pred = {}
    ref = {}
    simple = {}
    for s, y in [("Left", prop.LEFT), ("Right", prop.RIGHT)]:
        offset = np.array([0.0, y, 0.0])
        H = m[s + "Hand"][:, :3, :3]
        W = m[s + "Hand"][:, :3, 3]
        local = mv(tr(H[::8]), q["origin"] + q["rotation"] @ offset - W[::8])
        pred[s] = W + mv(H, interp(local))
        ref[s] = offset
        simple[s] = maxmm(pred[s] - C - M @ offset)
    # Two palm constraints fix the longitudinal axis, with roll inherited
    # from the original key track. Least-squares translation minimizes their
    # maximum error equally when the two palms move apart during blending.
    axis = unit(pred["Left"] - pred["Right"])
    initial = unit(M @ (ref["Left"] - ref["Right"]))
    cross = np.cross(initial, axis)
    mag = np.linalg.norm(cross, axis=1)
    angle = np.arctan2(mag, (initial * axis).sum(1))
    rv = cross * (angle / np.maximum(mag, 1e-12))[:, None]
    D = R.from_rotvec(rv).as_matrix() @ M
    origin = np.mean([pred[s] - D @ ref[s] for s in pred], axis=0)
    check(
        maxmm(origin[::8] - q["origin"]) < 0.01
        and abs(D[::8] - q["rotation"]).max() < 1e-4,
        "Key divergence",
    )
    D[::8] = q["rotation"]
    origin[::8] = q["origin"]
    interp_error = {s: maxmm(pred[s] - origin - D @ ref[s]) for s in pred}
    np.savez(OUT / (k + "_prop.npz"), time=u, origin=origin, rotation=D)
    j = 12 if k == DASH else 0
    y = float(prop.geometry()[0][:, 1].max())
    point = origin + D[:, :, 1] * y
    event = dict(
        frame=j,
        seconds=j / 30,
        mark="ev_hit" if k == DASH else None,
        blade_y_m=y,
        aim_target_m=(point[j * 8]).tolist(),
        actor_space_m=point[j * 8].tolist(),
        direction=D[j * 8, :, 1].tolist(),
        travel_at_event_m_s=((point[j * 8 + 1] - point[j * 8 - 1]) * 120).tolist(),
        minimum_vertex_height_m=float(
            np.min((D @ prop.geometry()[0].T)[:, 1] + origin[:, 1:2])
        ),
        simple_slerp_peak_mm=simple,
        corrected_peak_mm=interp_error,
        largest_angular_correction_deg=float(np.rad2deg(angle.max())),
    )
    if k != DASH:
        for key in ["aim_target_m", "travel_at_event_m_s", "frame", "seconds"]:
            event.pop(key)
    print(k, event)
    return event


if __name__ == "__main__":
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    out = {k: process(doc, arr, k) for k in CLIPS}
    (OUT.parent / "targets.json").write_text(json.dumps(out, indent=2), encoding="utf8")
