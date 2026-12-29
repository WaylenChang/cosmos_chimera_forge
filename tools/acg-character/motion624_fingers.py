"""Verify the 624 mechanical solve, both grips, rotation and speed on the saved samples."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion624_body import evidence, require, OUT, SRC, h, read, CLIP, support
from motion434_screen import fk
from motion430_fist import surface, deform, candidates, intersections


def run():
    _, doc, arr = read(SRC)
    keys = json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
    hands = {s: surface(doc, arr, s) for s in h.SIDES}
    q = dict(np.load(OUT / "body" / (CLIP + "_117.npz")))
    low = dict(np.load(OUT / "body" / (CLIP + "_30.npz")))
    require(
        all(
            np.array_equal(v, q[k][::4] if len(q[k]) == 117 else q[k])
            for k, v in low.items()
        ),
        "30 Hz",
    )
    m, d = fk(doc, arr, q)
    data = dict(
        events=evidence()[CLIP]["events"],
        launch=q["impact"].tolist(),
        velocity=q["velocity"].tolist(),
        target=q["target"].tolist(),
    )
    jumps = {}
    for step in [1, 4]:
        out = {}
        for k in keys:
            r = R.from_quat(q[k])
            require(np.max(abs(np.linalg.norm(q[k], axis=1) - 1)) < 2e-6, "Quat")
            out[k] = float(np.rad2deg((r[:-step].inv() * r[step:]).magnitude()).max())
        jumps[120 // step] = dict(bone=max(out, key=out.get), degrees=max(out.values()))
    data["peak_local_step"] = jumps
    data["foot_error_mm"] = max(
        float(
            np.linalg.norm(
                m[s + "Foot"][:, :3, 3] - support(CLIP, 0, 1 if s == "Left" else -1)[0],
                axis=1,
            ).max()
            * 1000
        )
        for s in h.SIDES
    )
    require(data["foot_error_mm"] < 0.001, "Plant")
    mat = m["RightHand"] @ q["mount"]
    data["grip_error_mm"] = float(
        np.max(np.linalg.norm(mat[:, :3, 3] - q["origin"], axis=1)) * 1000
    )
    require(data["grip_error_mm"] < 0.001, "Grip")
    anchor = q["origin"] + 0.088 * q["rotation"][:, :, 1]
    a, b = q["cord_a"], q["cord_b"]
    require(
        np.max(abs(a[:, 0] - anchor)) < 1e-6
        and np.max(abs(b[:89, 0] - anchor[:89])) < 1e-6
        and np.linalg.norm(b[89, 0] - anchor[89]) > 0.01,
        "Cord release",
    )
    lengths = np.linalg.norm(np.diff(np.stack([a, b]), axis=2), axis=3).sum(2)
    data["cord_length_m"] = float(lengths.mean())
    data["cord_length_range_mm"] = float(np.ptp(lengths) * 1000)
    require(data["cord_length_range_mm"] < 0.001, "Cord length drift")
    require(
        np.max(abs(0.5 * (a[:, -1] + b[:, -1]) - q["pouch_origin"])) < 1e-6,
        "Pouch ends",
    )
    radial = q["pouch_origin"][:89] - anchor[:89]
    ang = np.unwrap(np.arctan2(radial[:, 2], -radial[:, 0]))
    data["turns"] = float((ang[-1] - ang[0]) / (2 * np.pi))
    require(np.all(np.diff(ang) > 0) and abs(data["turns"] - 2) < 1e-6, "Two turns")
    require(
        np.max(abs(q["left_origin"][:89] - q["pouch_origin"][:89])) < 1e-7,
        "Stone loaded",
    )
    dt = np.arange(29)[:, None] / 120
    required = q["impact"] + q["velocity"] * dt + np.array([0, -4.905, 0]) * dt**2
    require(np.max(abs(q["left_origin"][88:] - required)) < 1e-6, "Ballistic release")
    print(data, flush=True)
    for side, (tri, labels, groups, pts) in hands.items():
        hits = {}
        for i in range(117):
            v = deform(groups, {k: d[k][i] for k in groups}, len(pts))
            cross = intersections(v, tri, labels, candidates(v, tri))
            if cross:
                hits[str(i / 4)] = {str(k): int(v) for k, v in cross.items()}
        data[side] = hits
        print(side, hits, flush=True)
    (OUT / "kinematics.json").write_text(json.dumps(data, indent=1), encoding="utf8")
    require(not any(data[s] for s in h.SIDES), "Finger intersections")


if __name__ == "__main__":
    run()
