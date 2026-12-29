"""A geometry-only fit for the original Amemori glove. All coordinates in metres."""

from pathlib import Path
import json
import numpy as np
from scipy.spatial import cKDTree
from human_deformation import read, unit
from motion429_hands import SRC, BASE, check
from motion434_screen import fk

OUT = BASE / "motion517"
SOURCE = SRC.parent / "motion516/amemori_sumiha.glb"
HAMMER = "chr_atk_axe_hammer_2h_front"
FIST = "chr_atk_unarmed_fist_front"
SKIN = "Fitting surface"
PALM = "Fingerless glove"
PAD = "Knuckle"
GUSSET = "Thumb gusset"


def mesh(doc, arr, key):
    n = next(n for n in doc["nodes"] if n.get("name") == key)
    p = doc["meshes"][n["mesh"]]["primitives"][0]
    return tuple(
        arr(p["attributes"][k]) for k in ("POSITION", "NORMAL", "JOINTS_0", "WEIGHTS_0")
    ) + (arr(p["indices"]).reshape(-1, 3),)


def suffix(i):
    return f".{i:03d}" if i else ""


def parts(side):
    j = int(side == "Left")
    return (
        [PALM + suffix(j)]
        + [PAD + suffix(i) for i in range(j * 4, 4 + j * 4)]
        + [GUSSET + suffix(j)]
    )


def supports(doc, arr):
    tree = cKDTree(mesh(doc, arr, SKIN)[0])
    original = mesh(doc, arr, SKIN)
    table = {}
    for side in ("Left", "Right"):
        for key in parts(side):
            x, n, j, w, f = mesh(doc, arr, key)
            distance, i = tree.query(x)
            check(
                distance.max() < 0.0035
                and np.array_equal(j, original[2][i])
                and np.array_equal(w, original[3][i]),
                "Unexpected glove support " + key,
            )
            node = next(o for o in doc["nodes"] if o.get("name") == key)
            for mid in node["extras"]["wardrobeMeshes"]:
                p = doc["meshes"][mid]["primitives"][0]
                for name, v in [("POSITION", x), ("JOINTS_0", j), ("WEIGHTS_0", w)]:
                    check(
                        np.array_equal(v, arr(p["attributes"][name])),
                        "Glove style support changed",
                    )
            stamp = f"{len(x)}:{int(np.floor(float(x[0, 0]) * 1e6 + 0.5))}:{int(np.floor(float(x[0, 1]) * 1e6 + 0.5))}"
            check(stamp not in table, "Ambiguous geometry identity")
            table[stamp] = i.tolist()
    return table


JS = """// 517. Match each leather sample to the same smoothed influence row as its skin support.
const support517=__ROWS__;
function align517(view,surface){
 if(asset.model.userData.rainProfile!=='amemori_sumiha')return;
 const rows=surface.geometry.attributes;
 const cache=view.leather517??=new Map();
 for(const {mesh} of view.meshes){
  const g=mesh.geometry;
  if(!g || !g.attributes.position || !g.attributes.skinIndex || g.leatherSource517 || g.fittingSource)continue;
  const p=g.attributes.position;
  const ids=support517[p.count+':'+Math.round(p.getX(0)*1e6)+':'+Math.round(p.getY(0)*1e6)];
  if(!ids)continue;
  let draw=cache.get(g);
  if(!draw){
   draw=g.clone();
   const a=draw.attributes;
   for(let i=0;i<ids.length;i++){
    a.skinIndex.copyAt(i,rows.skinIndex,ids[i]);
    a.skinWeight.copyAt(i,rows.skinWeight,ids[i]);
   }
   draw.leatherSource517=g;
   cache.set(g,draw);
  }
  mesh.geometry=draw;
 }
}
function release517(view){
 if(!view.leather517)return;
 for(const {mesh} of view.meshes||[])if(mesh.geometry?.leatherSource517)mesh.geometry=mesh.geometry.leatherSource517;
 for(const draw of view.leather517.values())draw.dispose();
 view.leather517.clear();
}
"""


def patch(js: str, source: Path) -> str:
    """Return patched studio text. Never write the input JS, GLB or support mesh."""
    _, doc, arr = read(Path(source))
    table = supports(doc, arr)
    check(
        "function align517(" not in js and "softenWeights(geo)" in js,
        "Expected unpatched smoothing player",
    )
    for anchor, text in [
        (
            " const coverage=new WeakMap();",
            JS.replace("__ROWS__", json.dumps(table, separators=(",", ":")))
            + " const coverage=new WeakMap();",
        ),
        (
            "   initKnees(view,surface);",
            "   initKnees(view,surface);\n   align517(view,surface);",
        ),
        (
            "release26(v);clearGrip(v)};disposeViews()",
            "release26(v);clearGrip(v);release517(v)};disposeViews()",
        ),
    ]:
        check(js.count(anchor) == 1, "517 player lifecycle changed at " + anchor)
        js = js.replace(anchor, text)
    return js


def matrices(doc, arr, key):
    if key == "bind":
        return np.tile(np.eye(4), (1, len(doc["skins"][0]["joints"]), 1, 1))
    (a,) = [a for a in doc["animations"] if a["name"] == key]
    q = {}
    for ch in a["channels"]:
        path = ch["target"]["path"]
        sampler = a["samplers"][ch["sampler"]]
        name = doc["nodes"][ch["target"]["node"]]["name"]
        if path == "translation" and name == "Hips":
            q["hip"] = arr(sampler["output"])
        if path == "rotation":
            q[name] = arr(sampler["output"])
    q["time"] = np.arange(len(q["hip"]))
    _, delta = fk(doc, arr, q)
    return np.stack(
        [delta[doc["nodes"][i]["name"]] for i in doc["skins"][0]["joints"]], axis=1
    )


def hand_mesh(doc, arr, side):
    x, N, j, w, f = mesh(doc, arr, SKIN)
    sel = x[:, 0] * (1 if side == "Left" else -1) > 0.493
    faces = f[sel[f].all(1)]
    ids, t = np.unique(faces, return_inverse=True)
    return (x[ids], N[ids], j[ids], w[ids], t.reshape(-1, 3))


def posed(m, geo):
    x, N, j, w, f = geo
    B = np.einsum("nj,njkl->nkl", w, m[j])
    v = np.einsum("nij,nj->ni", B[:, :3, :3], x) + B[:, :3, 3]
    return v, B[:, :3, :3]


def normals(x, f):
    faces = x[f]
    n = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    out = np.zeros_like(x)
    for index in f.T:
        np.add.at(out, index, n)
    return unit(out)


def render(parts, axis, center, scale=0.134):
    # Perspective-free wrist-local diagnostic. Preserve continuous skin.
    from PIL import Image

    X = []
    F = []
    roles = []
    colors = []
    U = []
    N = []
    for i, (v, f, name, orig) in enumerate(parts):
        F.append(f + sum(len(x) for x in X))
        X.append(v)
        U.append(orig)
        N.append(normals(v, f))
        roles.extend([i] * len(f))
        color = (
            [253, 201, 175]
            if name == SKIN
            else ([76, 54, 79] if name.startswith(PALM) else [59, 44, 71])
        )
        colors.extend([color] * len(v))
    faces = np.concatenate(F)
    p = (np.concatenate(X) - center) @ axis
    n = np.concatenate(N) @ axis
    c = np.array(colors) * (0.65 + 0.35 * (n @ [0.23, -0.56, 0.80]).clip(0, 1))[:, None]
    p[:, :2] = p[:, :2] * 640 / scale + [320, 230]
    t = p[faces]
    lo = np.maximum(np.floor(t[:, :, :2].min(1)).astype(int), 0)
    hi = np.minimum(np.floor(t[:, :, :2].max(1)).astype(int), [639, 459])
    ids = np.where((hi >= lo).all(1))[0]
    length = hi[ids] - lo[ids] + 1
    size = length.prod(axis=1)
    tri_index = np.repeat(ids, size)
    k = np.arange(len(tri_index)) - np.repeat(np.cumsum(size) - size, size)
    px = lo[tri_index, 0] + k % (hi[tri_index, 0] - lo[tri_index, 0] + 1)
    py = lo[tri_index, 1] + k // (hi[tri_index, 0] - lo[tri_index, 0] + 1)
    a, b, c0 = t[tri_index].transpose(1, 0, 2)

    def edge(a, b, x, y):
        return (b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])

    area = edge(a, b, c0[:, 0], c0[:, 1])
    area[abs(area) < 1e-10] = np.nan
    u = edge(b, c0, px + 0.5, py + 0.5) / area
    v = edge(c0, a, px + 0.5, py + 0.5) / area
    w = 1 - u - v
    keep = np.where((u >= 0) & (v >= 0) & (w >= 0))[0]
    z = u * a[:, 2] + v * b[:, 2] + w * c0[:, 2]
    idx = keep[np.argsort(z[keep])]
    top = np.full((460, 640), -1, dtype=int)
    top[py[idx], px[idx]] = idx
    mask = top >= 0
    i = top[mask]
    face_ids = faces[tri_index[i]]
    bary = np.stack([u[i], v[i], w[i]], 1)
    image = np.full((460, 640, 3), [226, 235, 238], np.uint8)
    image[mask] = np.einsum("ij,ijk->ik", bary, c[face_ids])
    skin = np.asarray(roles)[tri_index[i]] == 0
    rest = np.einsum("ij,ijk->ik", bary, np.concatenate(U)[face_ids])
    return Image.fromarray(image), rest[skin], tri_index[i][skin]


def roi(x):
    """Back-of-hand skin under knuckle pads, excluding the cut finger openings."""
    return (
        (abs(x[:, 0]) > 0.574)
        & (abs(x[:, 0]) < 0.593)
        & (abs(x[:, 2]) < 0.037)
        & (x[:, 1] > 1.316)
    )


def capture(doc, arr, key, side, frame, folder):
    matrix = matrices(doc, arr, key)[frame]
    index = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]].index(
        side + "Hand"
    )
    m = np.linalg.inv(matrix[index]) @ matrix
    skin = hand_mesh(doc, arr, side)
    v, _ = posed(m, skin)
    n = normals(v, skin[-1])
    tree = cKDTree(skin[0])
    layers = [(v, skin[-1], SKIN, skin[0])]
    all_faces = set()
    for part in parts(side):
        g = mesh(doc, arr, part)
        x, B = posed(m, g)
        r, i = tree.query(g[0])
        all_faces.update(tuple(sorted(row)) for row in i[g[-1]].tolist())
        signed = np.einsum("ij,ij->i", x - v[i], n[i]) * 1000
        layers.append((x, g[-1], part, g[0]))
        print(
            part,
            np.round(np.percentile(signed, [0, 10, 50]), 2),
            np.sum(signed < 0),
            end=" ",
        )
    sign = 1 if side == "Left" else -1
    center = np.array([0.582 * sign, 1.322, 0.0])
    view = unit(np.array([sign * 0.45, 1.0, 0.04]))
    across = unit(np.cross([-sign, 0.0, 0.0], view))
    axis = np.stack([across, np.cross(across, view), view], axis=1)
    for name, subset in [
        ("skin", layers[:1]),
        ("textile", layers[1:]),
        ("all", layers),
    ]:
        image, xy, face = render(subset, axis, center)
        image.save(folder / (side + key + name + ".png"))
        if name == "all":
            m = roi(xy)
            covered = sum(
                tuple(sorted(t)) in all_faces for t in skin[-1][face[m]].tolist()
            )
            print(
                "leak",
                int(m.sum()),
                covered,
                np.round(np.percentile(xy[m] * 1000, [0, 50, 100], axis=0), 1)
                if m.any()
                else None,
            )


if __name__ == "__main__":
    _, doc, arr = read(SOURCE)
    OUT.mkdir(exist_ok=True)
    for side in ["Right", "Left"]:
        for key, frame in [("bind", 0), (HAMMER, 8), (FIST, 9)]:
            capture(doc, arr, key, side, frame, OUT)
