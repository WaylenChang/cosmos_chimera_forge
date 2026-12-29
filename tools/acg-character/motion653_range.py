"""Continuous sample checks of the 653 grip under the 641 viewer's weight processing."""

import json
import numpy as np
from motion653_inspect import CONTROL, smooth
from motion517_fit import hand_mesh, posed, mesh, parts
from motion653_body import h, read, geometry, OUT, DENSE, CLIP, TARGET, require, HIT
from motion434_screen import fk
from motion445_skin import test
from scipy.spatial.transform import Rotation as R


def verify():
    _, doc, arr = read(CONTROL / "amemori_sumiha.glb")
    src = smooth(doc, arr, (CONTROL / "studio.js").read_text(encoding="utf-8"))
    with np.load(DENSE) as f:
        q = dict(f)
    require(np.allclose(q["time"], np.arange(85) / 120), "Time")
    require(np.allclose(q["hip"][0], q["hip"][-1]), "Return")
    bones = [k for k, v in q.items() if v.shape == (85, 4)]
    require(len(bones) == 53, "Rig")
    for k in bones:
        require(
            abs(np.dot(q[k][0], q[k][-1])) > 1 - 1e-6
            and np.min(np.sum(q[k][1:] * q[k][:-1], axis=1)) > 0,
            "Loop or flip " + k,
        )
    m, d = fk(doc, arr, q)
    joints = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    transforms = np.stack([d[k] for k in joints], axis=1)
    stats = {}
    for side, pre in zip(h.SIDES, ["left_", ""]):
        x, _, _, f, _ = geometry(side)
        kit = m[side + "Hand"] @ q[pre + "mount"]
        errors = np.max(abs(kit[:, :3, 3] - q[pre + "origin"]))
        foot = m[side + "Foot"][:, :3, 3]
        ankle = np.linalg.norm(foot - foot[0], axis=1)
        record = dict(
            mount_err_mm=float(1000 * errors), ankle_drift_mm=float(1000 * ankle.max())
        )
        layers = {"hand": hand_mesh(doc, src, side)}
        layers.update({k: mesh(doc, src, k) for k in parts(side)})
        hits = {}
        for i, tr in enumerate(transforms):
            for key, geo in layers.items():
                v = (posed(tr, geo)[0] - kit[i, :3, 3]) @ kit[i, :3, :3]
                n = test(v[geo[-1]], x[f])
                if n:
                    hits.setdefault(key, {})[i] = n
        record["smoothed_tool_crossings"] = hits
        palm = side + "Hand"
        # Isolate wrist motion around the rest forearm axis and express remaining wrist swing.
        rel = R.from_matrix(
            d[side + "LowerArm"][:, :3, :3].transpose(0, 2, 1) @ d[palm][:, :3, :3]
        )
        sign = 1 if side == "Left" else -1
        axis = np.array([sign * 0.188, -0.006, 0])
        axis /= np.linalg.norm(axis)
        r = rel.as_quat(canonical=True)
        twist = np.rad2deg(2 * np.arctan2(r[:, :3] @ axis, r[:, 3]))
        record["axial_wrist_residual_deg"] = float(np.max(abs(twist)))
        stats[side] = record
    i = HIT * 4
    point = (
        q["left_origin"] + q["left_rotation"][:, :, 2] * geometry("Left")[0][:, 2].max()
    )
    require(np.linalg.norm(point[i] - q["impact"]) < 1e-6, "Impact")
    stats["event"] = dict(
        t=float(q["time"][i]),
        contact=point[i].tolist(),
        velocity=np.gradient(point, 1 / 120, axis=0)[i].tolist(),
        target=TARGET.tolist(),
        tip_floor_min_m=float(
            np.min(
                q["origin"][:, 1]
                + q["rotation"][:, 1, 1] * geometry("Right")[0][:, 1].max()
            )
        ),
    )
    stats["pose_audit"] = json.loads((OUT / "audit.json").read_bytes())[CLIP]["hits"]
    (OUT / "range.json").write_text(json.dumps(stats, indent=2))
    print(stats)
    for s in h.SIDES:
        require(
            stats[s]["ankle_drift_mm"] < 0.001 and stats[s]["mount_err_mm"] < 0.001,
            "Mount or support",
        )
        require(not stats[s]["smoothed_tool_crossings"], "Viewer hand or glove")
    require(not stats["pose_audit"], "Skin collisions")


if __name__ == "__main__":
    verify()
