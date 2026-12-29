"""Fit the mounted Amemori fingers to circular handle sections in hand space."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.optimize import least_squares
from scipy.sparse import csr_matrix
import stage417

ROOT = stage417.base.ROOM.with_name("motion418")
b = (ROOT / "amemori_sumiha.glb").read_bytes()
offset = int.from_bytes(b[12:16], "little")
g = json.loads(b[20 : 20 + offset])
skin = g["skins"][0]


def read(i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    n = dict(VEC3=3, VEC4=4, SCALAR=1, MAT4=16)[a["type"]]
    dtype = {5126: "<f", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
    return np.frombuffer(
        b,
        offset=28 + offset + v.get("byteOffset", 0) + a.get("byteOffset", 0),
        count=a["count"] * n,
        dtype=dtype,
    ).reshape(-1, n)


joints = [g["nodes"][j] for j in skin["joints"]]
names = [j["name"] for j in joints]
bind = (
    read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
)
prof = json.loads((stage417.ROUTES / "handles/amemori_sumiha.json").read_bytes())
body = next(
    n["mesh"]
    for n in g["nodes"]
    if n.get("extras", {}).get("fittingOnlyLayer") == "body"
)
a = g["meshes"][body]["primitives"][0]["attributes"]
idx, w, x = [read(a[k]) for k in ("JOINTS_0", "WEIGHTS_0", "POSITION")]


def fit(side, mm):
    j = names.index(side + "Hand")
    assert names[j + 15] == side + "ThumbDistal"
    sel = np.isin(idx[:, 0], np.arange(j, j + 16))
    pts = np.c_[x[sel], np.ones(sel.sum())]
    ids = idx[sel].astype(int) - j
    ids[w[sel] == 0] = 0
    ids[ids == -1] = 0
    assert ids.min() == 0 and ids.max() == 15
    local = np.einsum("nkij,nj,nk->nki", bind[j + ids], pts, w[sel])
    mat = csr_matrix(
        (
            local.ravel(),
            (
                np.repeat(np.arange(len(ids)), 16),
                (ids[:, :, None] * 4 + np.arange(4)).ravel(),
            ),
        ),
        shape=(len(pts), 64),
    )
    owner = ids[:, 0]
    masks = [owner == 0] + [(owner >= i) & (owner < i + 3) for i in range(1, 16, 3)]
    pads = [(owner >= i + 1) & (owner <= i + 2) for i in range(1, 16, 3)]
    table = prof[side][str(min([24, 30, 35, 40], key=lambda v: abs(v - mm)))]
    q = R.from_quat(table["quaternion"])
    axis = q.apply([0, 1, 0])
    sign = 1 if side == "Right" else -1
    base = R.from_quat([table["bones"][k] for k in names[j + 1 : j + 16]])
    neutral = np.r_[64, -17 - mm * 0.5, np.zeros(12), 0.15, 0.32, 0.1, 0.45, 0.35]
    sigma = np.r_[6, 4, np.tile([0.22, 0.24, 0.24], 4), 0.36, 0.36, 0.5, 0.42, 0.42]
    bone = np.tile(np.eye(4), (16, 1, 1))
    pos = np.array([v["translation"] for v in joints[j + 1 : j + 16]])

    def pose(u):
        rot = np.zeros((15, 3))
        rot[:12, 0] = u[2:14]
        rot[12, :] = [-u[15], -sign * u[14], sign * u[16]]
        rot[13:, 2] = -sign * u[17:19]
        qr = R.from_rotvec(rot) * base
        bone[1:, :3, :3] = qr.as_matrix()
        bone[1:, :3, 3] = pos
        for i in [2, 3]:
            bone[i::3] = bone[i - 1 :: 3] @ bone[i::3]
        v = (mat @ bone[:, :3, :].transpose(0, 2, 1).reshape(-1, 3)) * 1000
        center = np.r_[0.0, u[:2]]
        d = v - center
        radius = np.linalg.norm(d - (d @ axis)[:, None] * axis, axis=1) - mm * 0.5
        return v, radius, center, qr

    def fun(u, show=False):
        v, d, center, qr = pose(u)
        gaps = np.array([d[m].min() for m in masks])
        contacts = np.array([d[m].min() for m in pads])
        tips = np.array([v[owner == k].mean(0) for k in range(3, 16, 3)])
        if show:
            print(
                side,
                mm,
                "gap",
                np.round(gaps, 2),
                "pads",
                np.round(contacts, 2),
                "center",
                center.round(1),
                "tips",
                tips[-1].round(1),
                flush=True,
            )
        return np.r_[
            (u - neutral) / sigma,
            np.minimum(0, gaps - 0.45) * 18,
            (contacts - 0.5) * 4,
            (gaps[0] - 0.8),
            (tips[-1] - np.r_[-14 * sign, 37, -38 - mm * 0.5]) / 3,
            np.maximum(tips[:4, 1] - center[1] - 4, 0) / 4,
        ]

    seeds = [neutral.copy() for _ in range(3)]
    seeds[1][-5:] = [0.18, 0.35, 0.02, 0.56, 0.4]
    seeds[2][-5:] = [0.35, 0.3, -0.1, 0.6, 0.6]
    result = min(
        (least_squares(fun, seed, max_nfev=45, ftol=1e-5) for seed in seeds),
        key=lambda r: r.cost,
    )
    fun(result.x, True)
    v, d, center, qr = pose(result.x)
    return dict(
        position=list(center * 0.001),
        quaternion=table["quaternion"],
        bones=dict(zip(names[j + 1 : j + 16], qr.as_quat().tolist())),
    )


if __name__ == "__main__":
    data = {
        side: {mm: fit(side, mm) for mm in (24, 30, 34, 36, 38, 40, 42, 44)}
        for side in ("Right", "Left")
    }
    (ROOT / "hands418.json").write_text(json.dumps(data))
