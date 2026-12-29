"""477. Interpolate local rotations and object transforms at 120 Hz."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.interpolate import interp1d
from motion477_body import SRC, read, OUT, prop, check, unit
from motion477_verify import objects
from motion445_skin import test
from motion434_screen import fk
from motion430_free import axis_rotation


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    q = dict(np.load(OUT / (prop.CLIP + ".npz")))
    t = q["time"]
    u = np.linspace(0, t[-1], (len(t) - 1) * 4 + 1, dtype=float)
    interp = {}
    for k, v in q.items():
        if k == "time":
            interp[k] = u
        elif v.ndim == 3:
            interp[k] = Slerp(t, R.from_matrix(v))(u).as_matrix()
        elif v.shape[1] == 4:
            interp[k] = Slerp(t, R.from_quat(v))(u).as_quat()
        else:
            interp[k] = interp1d(t, v, axis=0)(u)
    M, D = fk(doc, arr, interp)

    def P(key):
        return M[key][:, :3, 3]

    h = prop.hands(doc, arr)
    metrics = {}
    for s in ("Right", "Left"):
        A, B, H = [s + k for k in ["UpperArm", "LowerArm", "Hand"]]
        axis = unit(np.einsum("nji,nj->ni", D[B][:, :3, :3], P(H) - P(B)))
        _, roll = axis_rotation(
            R.from_matrix(D[A][:, :3, :3]).inv() * R.from_matrix(D[B][:, :3, :3]), axis
        )
        wrist = R.from_matrix(D[B][:, :3, :3]).inv() * R.from_matrix(D[H][:, :3, :3])
        swing, twist = axis_rotation(wrist, axis)
        target = (
            interp["origin"] + interp["rotation"] @ h[s]["wrist"]
            if s == "Right"
            else h[s]["wrist"]
        )
        rot = interp["rotation"] @ h[s]["palm"] if s == "Right" else h[s]["palm"]
        offset = np.linalg.norm(P(H) - target, axis=1)
        diff = (R.from_matrix(rot).inv() * R.from_matrix(D[H][:, :3, :3])).magnitude()
        bend = np.rad2deg(
            np.arccos(np.sum(unit(P(B) - P(A)) * unit(P(H) - P(B)), 1).clip(-1, 1))
        )
        metrics[s] = dict(
            shaft_roll_deg=np.rad2deg([roll.min(), roll.max()]).tolist(),
            wrist_swing_deg=float(np.max(np.rad2deg(swing.magnitude()))),
            wrist_axial_deg=float(np.max(np.rad2deg(abs(twist)))),
            elbow_bend_deg=[float(bend.min()), float(bend.max())],
            anchor_error_mm=float(offset[::4].max() * 1000),
            slerp_error_mm=float(offset.max() * 1000),
            slerp_hand_error_deg=float(np.max(np.rad2deg(diff))),
        )
    worst = 10.0
    events = []
    pairs = {}
    slice_gap = 10.0
    for i in range(len(u)):
        pieces = objects(interp, i)
        p, col, idx = pieces["knife"]
        y = float(p[:, 1].min() - prop.BOARD)
        worst = min(worst, y)
        if y < 1e-6:
            events.append(i / 4)
        prior = -1.0
        for k in [*prop.NAMES, "food"]:
            v, c, t0 = pieces[k]
            slice_gap = min(slice_gap, float(v[:, 0].min() - prior))
            prior = v[:, 0].max()
            if (
                y < prop.RADIUS + 0.001
                and float(v[:, 0].min()) < p[:, 0].max()
                and float(v[:, 0].max()) > p[:, 0].min()
            ):
                hit = test(p[idx], v[t0])
                if hit:
                    pairs.setdefault(k, []).append(i / 4)
    result = dict(
        frames_120hz=len(u),
        arm_metrics=metrics,
        blade_plane_min_m=worst,
        slice_separation_min_m=slice_gap,
        board_contact_times_in_keys=events,
        blade_food_crossings=pairs,
    )
    print(result, flush=True)
    (OUT / "playback.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    check(worst > -0.00002 and slice_gap > 0 and not pairs, "Inter-key collision")
    check(
        max(max(np.abs(row["shaft_roll_deg"])) for row in metrics.values()) < 90,
        "Arm roll",
    )


if __name__ == "__main__":
    run()
