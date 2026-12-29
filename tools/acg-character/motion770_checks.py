"""Check naked hands, planted feet, plate coverage and neutral sightlines."""

import json
from tempfile import TemporaryDirectory
import numpy as np
from motion770_body import read, SRC, geometry, C, OUT, h
from motion530_stage import checked
from motion434_screen import fk
from motion517_fit import mesh
from motion430_fist import intersections, candidates, surface, deform
from motion430_axe import tool_hits
from scipy.spatial.transform import Rotation as R


def run():
    with TemporaryDirectory(dir=OUT) as tmp:
        checked(OUT / "body", tmp, C, 28)
    _, doc, arr = read(SRC)
    q = dict(np.load(OUT / "body" / f"{C}_109.npz"))
    ref = dict(np.load(OUT / "body" / f"{C}_support.npz"))
    assert np.array_equal(q["time"], ref["time"]) and np.allclose(
        q["hip"][0], q["hip"][-1]
    )
    assert np.max(abs(ref["hip_delta"] - (q["hip"] - q["hip"][0]))) < 1e-6
    keys = json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
    assert (
        len(keys) == 53
        and max(abs(np.linalg.norm(q[k], axis=-1) - 1).max() for k in keys) < 2e-6
    )
    m, d = fk(doc, arr, q)

    def extent(x):
        return [float(np.min(x)), float(np.max(x))]

    def angular(x):
        rot = R.from_quat(x)
        return float(np.rad2deg((rot[:-1].inv() * rot[1:]).magnitude()).max())

    info = {
        "peak_step_deg": {k: angular(q[k]) for k in keys},
        "hip_vertical_m": extent(q["hip"][:, 1]),
    }
    v, _, i = geometry()["shield"]
    a, b, c = (v @ q["left_rotation"].transpose(0, 2, 1) + q["left_origin"][:, None])[
        :, i[:-96]
    ].transpose(2, 0, 1, 3)

    def hits(x, direction=np.array([0, 0, 1])):
        vec = np.broadcast_to(direction, x.shape)[:, None, :]
        e, f = b - a, c - a
        h = np.cross(vec, f)

        def dot(a, b):
            return (a * b).sum(-1)

        det = dot(e, h)
        off = x[:, None] - a
        with np.errstate(divide="ignore", invalid="ignore"):
            u = dot(off, h) / det
            v = dot(vec, np.cross(off, e)) / det
            t = dot(f, np.cross(off, e)) / det
        return ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (abs(det) > 1e-10)).any(
            1
        )

    for k in ["Chest", "UpperChest", "line", "Pupil", "Pupil.001"]:
        x = (
            m[k][:, :3, 3]
            if k in m
            else np.tile([0, 0.97, 0], (109, 1))
            if k == "line"
            else d["Head"][:, :3, :3] @ mesh(doc, arr, k)[0].mean(0)
            + d["Head"][:, :3, 3]
        )
        info[k + "_covered"] = np.flatnonzero(hits(x)).tolist()
        if k.startswith("Pupil"):
            info[k + "_enemy_obstructed"] = np.flatnonzero(
                hits(x, np.array([0, 1.35, 3]) - x)
            ).tolist()
    info["shield_front_dot"] = extent(q["left_rotation"][:, 2, 2])
    info["head_forward_dot"] = extent(d["Head"][:, 2, 2])
    for s, key, p in [("Left", "shield", "left_"), ("Right", "sword", "")]:
        foot = m[s + "Foot"][:, :3, 3]
        assert ref[s + "_plant"].all() and np.max(abs(foot - ref[s + "_ankle"])) < 1e-6
        info[s + "_drift_mm"] = float(
            np.linalg.norm(foot - foot[0], axis=1).max() * 1000
        )
        e = m[s + "LowerLeg"][:, :3, 3] - foot
        u = np.einsum("nij,ni->nj", d[s + "Foot"][:, :3, :3], e)
        for z, name in [(2, "sagittal"), (0, "lateral")]:
            info[s + "_ankle_" + name] = extent(
                np.degrees(np.arctan2(u[:, z], u[:, 1]))
            )
        tri, names, groups, pts = surface(doc, arr, s)
        points, _, ix = geometry()[key]
        transform = m[s + "Hand"] @ q[p + "mount"]
        err = max(
            abs(transform[:, :3, 3] - q[p + "origin"]).max(),
            abs(transform[:, :3, :3] - q[p + "rotation"]).max(),
        )
        info[s + "_mount_residual"] = float(err)
        bad = {}
        for i in np.arange(109):
            v = deform(groups, {k: d[k][i] for k in groups}, len(pts))
            v = (v - transform[i, :3, 3] * 1000) @ transform[i, :3, :3]
            cross = tool_hits(v, tri, names, points, ix)
            own = intersections(v, tri, names, candidates(v, tri))
            if cross or own:
                bad[int(i)] = dict(skin=dict(own), tool=dict(cross))
        info[s + "_intersections"] = bad
    (OUT / "checks.json").write_text(json.dumps(info, indent=2))
    print(
        {
            k: (len(v) if k.endswith("_covered") else v)
            for k, v in info.items()
            if k != "peak_step_deg"
        }
    )
    print("Largest step", max(info["peak_step_deg"].items(), key=lambda v: v[1]))
    assert all(
        len(info[k + "_covered"]) == 109 for k in ["Chest", "UpperChest", "line"]
    )
    assert all(
        not v
        for k, v in info.items()
        if k.startswith("Pupil") or k.endswith("intersections")
    )


if __name__ == "__main__":
    run()
