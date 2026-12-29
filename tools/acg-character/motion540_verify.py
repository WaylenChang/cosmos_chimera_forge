"""Check the paired clip seam, spin, source clock, palms and high-rate detach/attach windows."""

import json
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from motion540_body import OUT, SRC, THROW, CATCH, read, h, evidence, require, CENTER
from motion434_screen import fk
from motion430_fist import surface, deform, intersections, candidates
from motion430_axe import tool_hits
from motion540_prop import geometry
from motion445_skin import test


def topology():
    x, c, f = geometry()["boomerang"]
    t = x[f]
    groups = [t[:144], t[144:168], t[168:180], t[180:192]] + [
        t[i : i + 64] for i in range(192, len(t), 64)
    ]
    links = {
        i: [j for j, b in enumerate(groups) if i != j and test(a, b)]
        for i, a in enumerate(groups)
    }
    reached = {0}
    for _ in groups:
        reached.update(j for i in list(reached) for j in links[i])
    require(len(reached) == len(groups), "Detached decoration or blade")
    return links


def interp(seq, joints, start, end):
    a = np.arange(len(seq["time"])) * (4 if len(seq["time"]) < 30 else 1)
    grid = np.arange(start * 32, end * 32 + 1) / 8
    out = {k: Slerp(a, R.from_quat(seq[k]))(grid).as_quat() for k in joints}
    out["rotation"] = Slerp(a, R.from_matrix(seq["rotation"]))(grid).as_matrix()
    for k in ("hip", "origin"):
        out[k] = np.stack([np.interp(grid, a, c) for c in seq[k].T], 1)
    out["time"] = grid / 120
    return out


def examine(doc, arr, clip, q, side, own, tool):
    names, labels, g, points = surface(doc, arr, side)
    xf, _, tri = geometry()["boomerang"]
    _, d = fk(doc, arr, q)
    hits = {}
    for i, t in enumerate(q["time"]):
        V = deform(g, {k: d[k][i] for k in g}, len(points))
        fingers = intersections(V, names, labels, candidates(V, names)) if own else {}
        overlap = (
            tool_hits(
                (V - q["origin"][i] * 1000) @ q["rotation"][i], names, labels, xf, tri
            )
            if tool
            else {}
        )
        if fingers or overlap:
            hits[f"{t * 30:.5f}"] = dict(own=dict(fingers), tool=dict(overlap))
    print(clip, side, len(q["time"]), len(hits), list(hits.items())[:2], flush=True)
    return hits


def run():
    raw, doc, arr = read(SRC)
    require(sha256(raw).hexdigest() == h.MODEL, "428 baseline")
    report = dict(tool_connections=topology(), tests={})
    core = json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
    folders = OUT / "body"
    tracks = {}
    for clip, contract in evidence().items():
        n = contract["frames"]
        dense = 1 + 4 * (n - 1)
        lo, hi = [
            dict(np.load(folders / (clip + f"_{count}.npz"))) for count in (n, dense)
        ]
        tracks[clip] = hi
        require(
            all(
                np.array_equal(v, hi[k] if k == "mount" else hi[k][::4])
                for k, v in lo.items()
            ),
            "Subset",
        )
        require(
            hi["visible"].all() and hi["held"].sum() == (41 if clip == THROW else 45),
            "Ownership",
        )
        require((np.linalg.det(hi["rotation"]) > 0.999999).all(), "Handedness")
        require(
            len(core) == 53
            and max(abs(np.linalg.norm(hi[k], axis=1) - 1).max() for k in core) < 2e-6,
            "Rotations",
        )
        m, d = fk(doc, arr, hi)
        err = max(
            np.linalg.norm(m[s + f][:, :3, 3] - m[s + f][0, :3, 3], axis=1).max()
            for s in h.SIDES
            for f in ("Foot", "Toes")
        )
        peak = {
            k: float(
                np.rad2deg(
                    (R.from_quat(hi[k][1:]) * R.from_quat(hi[k][:-1]).inv()).magnitude()
                ).max()
            )
            for k in core
        }
        held = hi["held"]
        a = m["RightHand"] @ hi["mount"]
        mount = max(
            abs(a[held, :3, 3] - hi["origin"][held]).max(),
            abs(a[held, :3, :3] - hi["rotation"][held]).max(),
        )
        require(
            err < 1e-6 and mount < 1e-6 and max(peak.values()) < 9, "Support continuity"
        )
        result = dict(
            foot_drift_mm=err * 1000, mount_error=mount, peak_deg=peak, hashes={}
        )
        for count in (n, dense):
            path = folders / (clip + f"_{count}.npz")
            result["hashes"][path.name] = sha256(path.read_bytes()).hexdigest()
        first, last = (9, 12) if clip == THROW else (4, 7)
        for src, q in [("main_120", hi), ("comparison_30", lo)]:
            window = interp(q, core, first, last)
            result[src + "_at_960Hz"] = examine(
                doc, arr, clip, window, "Right", False, True
            )
        for side in h.SIDES:
            result[side + "_fingers"] = examine(doc, arr, clip, hi, side, True, False)
        report["tests"][clip] = result
    for k in [*core, "hip", "origin", "rotation", "held", "visible"]:
        for a, b in [(THROW, CATCH), (CATCH, THROW)]:
            x, y = tracks[a][k][-1], tracks[b][k][0]
            if k in core:
                require(abs(x @ y) > 0.999999, "Joint seam " + k)
            else:
                require(np.allclose(x, y, atol=1e-6), "Seam " + k)
    cast = tracks[THROW]
    catch = tracks[CATCH]
    M = np.concatenate([cast["rotation"][40:], catch["rotation"][1:25]])
    center = np.concatenate([cast["origin"][40:], catch["origin"][1:25]]) + M @ CENTER
    delta = R.from_matrix(M[:-1].transpose(0, 2, 1) @ M[1:]).as_rotvec()
    velocity = np.diff(center, axis=0) * 120
    report["flight"] = dict(
        peak_forward_m_s=float(velocity[:, 2].max()),
        max_range_m=float(center[:, 2].max()),
        min_y_m=float(center[:, 1].min()),
        center_at_return_m=center[-1].tolist(),
        peak_axial_step_deg=float(np.rad2deg(np.abs(delta[:, 0])).max()),
        signed_local_x_total_deg=float(np.rad2deg(delta[:, 0]).sum()),
    )
    require(
        velocity[0, 2] > 0
        and velocity[-1, 2] < 0
        and center[:, 2].max() > 2.30
        and report["flight"]["signed_local_x_total_deg"] > 990,
        "Flight",
    )
    (OUT / "verification.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    require(
        all(
            not any(
                r[k] for k in ("main_120_at_960Hz", "Left_fingers", "Right_fingers")
            )
            for r in report["tests"].values()
        ),
        "Crossing",
    )


if __name__ == "__main__":
    run()
