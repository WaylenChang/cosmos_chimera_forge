"""Retain measured head-space strands to screen a new shaft before re-mounting."""

import json
import base64
import numpy as np
from human_deformation import read
from motion429_hands import SRC, BASE
from motion434_screen import fk
from motion430_axe import tool_hits
import motion493_prop as prop

OUT = BASE / "motion506"
folder = OUT / "take1798270066690523000"
records = json.loads((folder / "run.json").read_bytes())


topology = records[0]["topology"]
n = 0
faces = []
names = []
kind = []
for obj in topology:
    ix = (
        np.frombuffer(base64.b64decode(obj["indices"]), dtype="<u4")
        .astype(int)
        .reshape(-1, 3)
    )
    faces.append(ix + n)
    names.extend([obj["name"]] * len(ix))
    kind.extend([obj["kind"]] * obj["count"])
    n += obj["count"]
faces = np.vstack(faces)
points, _, indices = prop.geometry()["hammer"]
raw, doc, arr = read(SRC / "amemori_sumiha.glb")


def transforms(f):
    q = dict(np.load(BASE / f / "body" / (prop.CLIP + ".npz")))
    m, d = fk(doc, arr, q)
    a = np.tile(np.eye(4), (34, 1, 1))
    a[:, :3, :3] = q["rotation"]
    a[:, :3, 3] = q["origin"]
    return np.linalg.inv(m["Head"]) @ a, q


a, old = transforms("motion493")
b, new = transforms("motion506")
assert np.array_equal(old["hip"], new["hip"])
for side in ("Right", "Left"):
    for k in ("UpperLeg", "LowerLeg", "Foot", "Toes"):
        assert np.array_equal(old[side + k], new[side + k])
rows = []
for i in range(33):
    p = np.fromfile(folder / f"pose_{i}.bin", dtype="<f4").astype(float).reshape(-1, 3)
    mat = np.linalg.inv(b[i]) @ a[i]
    v = p @ mat[:3, :3].T + mat[:3, 3]
    valid = (v[:, 1] >= -0.016) & (v[:, 1] <= 0.91)
    radial = np.linalg.norm(v[valid][:, [0, 2]], axis=1).min(initial=2)
    mask = (
        (np.abs(v[:, 0]) <= 0.04)
        & (np.abs(v[:, 2]) <= 0.04)
        & (v[:, 1] >= -0.03)
        & (v[:, 1] <= 1)
    )
    ii = np.where(mask[faces].any(1))[0]
    hit = (
        tool_hits(v * 1000, faces[ii], np.array(names)[ii], points, indices)
        if len(ii)
        else {}
    )
    rows.append(dict(i=i, radial_mm=float(1000 * radial), hits=dict(hit)))
    if i in range(5, 12) or len(hit):
        print(i, radial * 1000, hit)
print(
    "old vs new hit center",
    *[q["origin"][16] + q["rotation"][16] @ prop.face() for q in [old, new]],
)
(OUT / "projected.json").write_text(json.dumps(rows, indent=2), encoding="utf8")
