"""Independent checks for both hammer trials. Keep the shoulder crease local."""

import json
import numpy as np
from motion500_body import BASE, CLIP, OUT, prop, SRC, read, unit
from motion434_screen import fk, skin_mesh
from motion462_verify import pose
from motion445_skin import test, classify
from motion431_legs import profile


def verify(folder, clip, prop_name, hit):
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    q = dict(np.load(folder / (clip + ".npz")))
    a = dict(np.load(folder / (prop_name + ".npz")))
    times = next(
        arr(c["samplers"][0]["input"]).ravel()
        for c in doc["animations"]
        if c["name"] == clip
    )
    assert np.array_equal(times, q["time"])
    m, d = fk(doc, arr, q)
    bind = profile(doc, arr)
    data = skin_mesh(doc, arr)
    names, x, _, _, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    classes = np.array([classify(k) for k in labels])
    regions = {
        k: faces[(classes[faces] == k).any(1)]
        for k in ("Trunk", "Head", "LeftLeg", "RightLeg", "Left", "Right")
    }
    results = {}
    sides = ["Left", "Right"]
    for s in sides:
        upper = s + "UpperArm"
        # Keep only distal arm triangles beyond 63 mm from the shoulder.
        zone = ((x[:, 0] - bind[upper][0, 3]) * (1 if s == "Left" else -1) > 0.063) & (
            labels == upper
        )
        regions[upper] = faces[zone[faces].all(1)]
        points = [
            m[s + k][:, :3, 3]
            for k in ("UpperLeg", "LowerLeg", "Foot", "UpperArm", "LowerArm", "Hand")
        ]

        def angle(a, b, c):
            return np.degrees(
                np.arccos(np.sum(unit(a - b) * unit(c - b), 1).clip(-1, 1))
            )

        def bounds(v):
            return [float(v.min()), float(v.max())]

        results[s] = dict(
            arm_triangles=len(regions[upper]),
            knee=bounds(angle(*points[:3])),
            elbow=bounds(angle(*points[3:])),
        )
    hits = {}
    for i in range(len(times)):
        body = pose(q, d, data, i)[0]
        for s, t in [("Left", "Right"), ("Right", "Left")]:
            for k in ("Trunk", "Head", "LeftLeg", "RightLeg", t):
                n = test(body[regions[s + "UpperArm"]], body[regions[k]])
                if n:
                    hits.setdefault(s + " upper vs " + k, {})[i] = n
    results["distal_upper_crossings"] = hits
    results["prop_error"] = {k: float(np.max(np.abs(a[k][::8] - q[k]))) for k in a}
    face = a["origin"] + a["rotation"] @ prop.face()
    index = hit * 8
    velocity = (face[index] - face[index - 1]) * 240
    results["strike"] = dict(
        time=hit / 30,
        center=face[index].tolist(),
        normal=a["rotation"][index, :, 2].tolist(),
        velocity=velocity.tolist(),
        normal_speed=float(velocity @ a["rotation"][index, :, 2]),
    )
    print(clip, results, flush=True)
    return results


if __name__ == "__main__":
    result = {
        CLIP: verify(OUT, CLIP, CLIP + "_prop", 18),
        prop.CLIP: verify(BASE / "motion493/body", prop.CLIP, "prop", 16),
    }
    (OUT / "upper.json").write_text(json.dumps(result, indent=2), encoding="utf8")
