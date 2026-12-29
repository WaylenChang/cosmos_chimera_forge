"""Cross-check the isolated delivery against the field-of-view, common sockets and evidence."""

import csv
import json
from hashlib import sha256
from scipy.spatial.transform import Rotation as R
import numpy as np
from human_deformation import read
from motion692_stance import OUT, mount
from motion692_body import CLIP, BASE, ROOT, check, SRC
from motion603_check import slip
from motion603_prop import geometry
from motion434_screen import fk
from motion653_inspect import smooth, blocked
from motion517_fit import mesh, posed, hand_mesh
from motion431_contact import binary


def main():
    p = OUT / f"{CLIP}_141.npz"
    q = dict(np.load(p))
    low = dict(np.load(OUT / f"{CLIP}_36.npz"))
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    bones = json.loads((BASE / "motion429/rig.json").read_bytes())["core"]
    check(all(np.array_equal(v, q[k][::4]) for k, v in low.items()), "Exact decimation")
    check(
        all(np.allclose(v[0], v[-1], atol=1e-6) for k, v in q.items() if k != "time"),
        "Seam",
    )
    check(np.allclose(np.linalg.det(q["rotation"]), 1, atol=1e-7), "Proper frame")
    m, d = fk(doc, arr, q)
    compare = []
    for r in csv.DictReader((ROOT / "observations.csv").open()):
        if r["design_key"] == "":
            continue
        i = 4 * int(r["design_key"])
        for side in ("Left", "Right"):
            a, b, c = [m[side + k][i, :3, 3] for k in ("UpperArm", "LowerArm", "Hand")]
            for name, v in [("upper", b - a), ("reach", c - a), ("forearm", c - b)]:
                r[side + "_" + name + "_mm"] = "/".join(map(str, (1000 * v).round(2)))
        r["elevation_deg"] = round(np.rad2deg(np.arcsin(q["rotation"][i, 1, 2])), 3)
        compare.append(r)
    with (OUT.parent / "comparison.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(compare[0]))
        writer.writeheader()
        writer.writerows(compare)
    idle = dict(np.load(BASE / "motion603/body/chr_wpn_cannon_2h_idle_237.npz"))
    seam = max(
        np.degrees((R.from_quat(q[k][0]).inv() * R.from_quat(idle[k][0])).magnitude())
        for k in bones
    )
    check(seam < 0.1, "Neutral seam")
    stage = BASE / "astraArt18/fitting/motion667"
    js = (stage / "studio.js").read_text(encoding="utf8")
    patched = mount(js)

    def parse(js):
        return json.loads(js.split("const props609=")[1].split(";", 1)[0])

    x, y = parse(js), parse(patched)
    track = y["tracks"][CLIP]["pose"]
    x["tracks"][CLIP]["pose"] = track
    check(x == y and patched == mount(patched), "Scope")
    check(
        np.allclose(np.asarray(track)[:, :3], q["origin"])
        and np.allclose(
            R.from_quat(np.asarray(track)[:, 3:]).as_matrix(), q["rotation"]
        ),
        "Provider",
    )
    report = dict(
        hash=sha256(p.read_bytes()).hexdigest(),
        knots=len(track),
        neutral_delta_deg=seam,
        neutral_delta_mm=float(
            1000 * np.linalg.norm(q["origin"][0] - idle["origin"][0])
        ),
        slip120=slip(doc, arr, q, bones),
        slip30=slip(doc, arr, low, bones),
    )
    _, doc, arr = read(stage / "amemori_sumiha.glb")
    src = smooth(doc, arr, js)
    m, d = fk(doc, arr, q)
    names = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    A = np.stack([d[k] for k in names], 1)
    iris = [mesh(doc, src, k) for k in ("Iris", "Iris.001")]
    target = json.loads((OUT / "events.json").read_bytes())[CLIP]["attack"]["target_m"]
    target = np.asarray(target)
    g, _, f = geometry()
    report["blocked_ground_rays"] = [[], []]
    report["blocked_trajectory_rays"] = [[], []]
    for i, M in enumerate(A):
        tool = g @ q["rotation"][i].T + q["origin"][i]
        for eye_ix, eye in enumerate(iris):
            origin = posed(M, eye)[0].mean(0)
            if blocked(origin, target, tool[f]):
                report["blocked_ground_rays"][eye_ix].append(i / 4)
            if blocked(origin, origin + 7 * q["rotation"][i, :, 2], tool[f]):
                report["blocked_trajectory_rays"][eye_ix].append(i / 4)
    measure = binary()
    for side, s in [("Left", 1), ("Right", -1)]:
        h = hand_mesh(doc, src, side)
        vals = []
        for i, M in enumerate(A):
            pts = (posed(M, h)[0] - q["origin"][i]) @ q["rotation"][i]
            # Real 12-sided handle plus end rings.
            offset = 876 + (0 if s == 1 else 3 * 144)
            tri = g[offset : offset + 3 * 144].reshape(-1, 3, 3)
            gap = measure(
                np.ascontiguousarray(pts, float),
                np.ascontiguousarray(h[-1], np.int32),
                np.zeros(len(h[-1]), np.int32),
                tri,
                1,
            )
            vals.append(float(np.sqrt(gap[0, 0]) * 1000))
        report[side + "_smoothed_grip_mm"] = [min(vals), max(vals)]
    print(
        [
            sorted(set(v[0]).intersection(v[1]))
            for n, v in report.items()
            if "blocked" in n
        ],
        flush=True,
    )
    (OUT.parent / "audit.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
