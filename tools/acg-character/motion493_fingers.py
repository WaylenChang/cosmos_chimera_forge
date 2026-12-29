"""Evaluate actual grip closure and skin against the hammer handle at 240 Hz."""

import json
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Slerp, Rotation as R
import numpy as np
from motion493_body import SRC, read, OUT, prop
from motion434_screen import fk
from motion430_fist import candidates, intersections, surface, deform
from motion430_axe import tool_hits
from motion429_hands import DIGITS


def sampled(q):
    result = {}
    times = np.arange(265) / 8
    for k, v in q.items():
        if k == "time":
            result[k] = times / 30
        elif k in ("origin", "hip"):
            result[k] = np.column_stack([np.interp(times, prop.F, u) for u in v.T])
        elif k == "rotation":
            result[k] = Slerp(prop.F, R.from_matrix(v))(times).as_matrix()
        else:
            result[k] = Slerp(prop.F, R.from_quat(v))(times).as_quat()
    return result


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    q = sampled(dict(np.load(OUT / (prop.CLIP + ".npz"))))
    m, d = fk(doc, arr, q)
    h = prop.hands(doc, arr)
    points, _, indices = prop.geometry()["hammer"]
    mesh = points[abs(points[:, 1] - 0.27) < 0.01]
    planes = ConvexHull(mesh[:, [0, 2]] * 1000).equations
    result = {}
    for mode in ["midpoint"]:
        rot = q["rotation"]
        origin = q["origin"]
        if mode != "independent":
            rot = d["RightHand"][:, :3, :3] @ h["Right"]["palm"].T
            if mode == "midpoint":
                rot = R.from_matrix(
                    (rot + d["LeftHand"][:, :3, :3] @ h["Left"]["palm"].T) * 0.5
                ).as_matrix()
            origins = [
                m[s + "Hand"][:, :3, 3] - rot @ h[s]["wrist"] for s in ("Right", "Left")
            ]
            origin = origins[0] if mode == "right" else np.mean(origins, axis=0)
        assert (
            np.max(abs(origin[::8] - q["origin"][::8])) < 1e-5
            and np.max(abs(rot[::8] - q["rotation"][::8])) < 1e-4
        )
        np.savez(OUT / "prop.npz", time=q["time"], origin=origin, rotation=rot)
        for s in ["Right", "Left"]:
            drift = (
                np.linalg.norm(
                    origin + rot @ h[s]["wrist"] - m[s + "Hand"][:, :3, 3], axis=1
                )
                * 1e3
            )
            report = dict(
                max_drift_mm=float(drift.max()),
                worst_key=float(drift.argmax() / 8),
                key_drift_mm=float(drift[::8].max()),
            )
            print(mode, s, report, flush=True)
            result[mode + s] = report

            faces, labels, groups, pts = surface(doc, arr, s)
            self_hits = {}
            crosses = {}
            gaps = {}
            tri = indices[
                (points[indices, 1].min(1) < 0.25) & (points[indices, 1].max(1) > 0.05)
            ]
            for i in range(len(q["time"])):
                p = deform(
                    groups, {k: v[i] for k, v in d.items() if k in groups}, len(pts)
                )
                v = (p - origin[i] * 1e3) @ rot[i]
                if i % 8 == 0:
                    count = intersections(v, faces, labels, candidates(v, faces))
                    if count:
                        self_hits[i // 8] = dict(count)
                count = tool_hits(v, faces, labels, points, tri)
                if count:
                    crosses[i / 8] = dict(count)
                if i == 128:
                    a = v[faces][:, :, [0, 2]]
                    samples = np.stack(
                        [
                            *a.transpose(1, 0, 2),
                            a.mean(1),
                            (a[:, 0] + a[:, 1]) / 2,
                            (a[:, 1] + a[:, 2]) / 2,
                            (a[:, 2] + a[:, 0]) / 2,
                        ]
                    )
                    bounds = (samples @ planes[:, :2].T + planes[:, 2]).max(-1).min(0)
                    gaps = {
                        k: round(float(bounds[np.array(labels) == k].min()), 4)
                        for k in ["Hand"] + [d + "Distal" for d in DIGITS]
                    }
            report.update(
                self_contact=self_hits, handle_crossing=crosses, plane_samples_mm=gaps
            )
            print(
                s,
                len(self_hits),
                len(crosses),
                list(crosses.items())[:2],
                gaps,
                flush=True,
            )
    r = q["rotation"][128]
    face = q["origin"][128] + r @ prop.face()
    center = face + 0.13 * r[:, 2]
    distances = np.array(
        [
            np.linalg.norm(p + points @ a.T - center, axis=1).min() - 0.13
            for p, a in zip(q["origin"], q["rotation"])
        ]
    )
    result["target"] = dict(
        face=face.tolist(),
        normal=r[:, 2].tolist(),
        sphere_center=center.tolist(),
        radius=0.13,
        vertex_separation_m=distances.tolist(),
    )
    (OUT / "fingers.json").write_text(json.dumps(result, indent=2), encoding="utf8")


if __name__ == "__main__":
    run()
