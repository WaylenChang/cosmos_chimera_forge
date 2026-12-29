"""Exercise 517 against the real viewer smoothing implementation in JS and isolate the knuckles."""

import base64
import hashlib
import json
import subprocess
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
import numpy as np
import motion517_fit as fit
from motion517_fit import (
    roi,
    SOURCE,
    OUT,
    SKIN,
    HAMMER,
    FIST,
    check,
    mesh,
    parts,
    read,
    unit,
)


def serialize(data):
    x, n, j, w, f = data
    return [
        base64.b64encode(a.astype(t, copy=False).tobytes()).decode()
        for a, t in zip([x, j, w, f], ["<f4", "<u2", "<f4", "<u4"])
    ]


def playback(doc, arr):
    js = fit.patch(SOURCE.with_name("studio.js").read_text(encoding="utf8"), SOURCE)
    code = js[
        js.index("function softenWeights(geo){") : js.index("// Roll the gluteal fold")
    ]
    code += (
        "\n"
        + js[js.index("const support517=") : js.index(" const coverage=new WeakMap();")]
    )
    geos = [
        serialize(mesh(doc, arr, k)) for k in [SKIN] + parts("Left") + parts("Right")
    ]
    code += (
        "\nconst geos="
        + json.dumps(geos)
        + ";\n"
        + """
const asset={model:{userData:{rainProfile:'amemori_sumiha'}}};
const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
function attr(arr,size){
 return {array:arr,count:arr.length/size,getX(i){return arr[size*i]},getY(i){return arr[size*i+1]},clone(){return attr(arr.slice(),size)},copyAt(i,b,j){for(let k=0;k<size;k++)arr[size*i+k]=b.array[size*j+k]}}
}
function decode(s,T){
 const b=Buffer.from(s,'base64');
 return new T(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength));
}
function geom([x,j,w,f]){
 return {attributes:{position:attr(decode(x,Float32Array),3),skinIndex:attr(decode(j,Uint16Array),4),skinWeight:attr(decode(w,Float32Array),4)},index:{array:decode(f,Uint32Array)},setAttribute(k,a){this.attributes[k]=a},clone(){return geom([x,j,w,f])},dispose(){this.disposed=true}}
}
const [skin,...garment]=geos.map(geom),alt=garment.map(g=>g.clone());
const view={meshes:[]};
const surface={geometry:skin};
softenWeights(skin);
const rows=skin.attributes;
function mount(list,count){
 view.meshes=list.map(geometry=>({mesh:{geometry}}));
 align517(view,surface);align517(view,surface);
 if(view.leather517.size!==count)throw Error('cache size');
 view.meshes.forEach(({mesh},l)=>{
  const draw=mesh.geometry,p=draw.attributes.position;
  if(draw.leatherSource517!==list[l])throw Error('source mismatch');
  const ids=support517[p.count+':'+Math.round(p.getX(0)*1e6)+':'+Math.round(p.getY(0)*1e6)];
  for(let i=0;i<p.count;i++)for(let k=0;k<4;k++)for(const key of ['skinIndex','skinWeight'])
    if(draw.attributes[key].array[i*4+k]!==rows[key].array[ids[i]*4+k])throw Error('support mismatch');
 });
}
mount(garment,12);mount(alt,24);mount(garment,24);
const all=[...view.leather517.values()];
release517(view);
if(view.leather517.size||all.some(g=>!g.disposed)||view.meshes.some(({mesh},i)=>mesh.geometry!==garment[i]))throw Error('release mismatch');
process.stdout.write(JSON.stringify([rows.skinIndex,rows.skinWeight].map(a=>Buffer.from(a.array.buffer).toString('base64'))));
"""
    )
    result = subprocess.run(
        ["node", "-"], input=code.encode(), capture_output=True, timeout=40
    )
    if result.returncode:
        raise RuntimeError(result.stderr[-1200:].decode(errors="replace"))
    return tuple(
        np.frombuffer(base64.b64decode(b), dtype=t).reshape(-1, 4)
        for b, t in zip(json.loads(result.stdout), ["<u2", "<f4"])
    )


def test(doc, arr, side, cache, m, key, frame):
    index = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]].index(
        side + "Hand"
    )
    m = np.linalg.inv(m[index]) @ m
    sign = 1 if side == "Left" else -1
    center = np.array([0.582 * sign, 1.322, 0.0])
    view = unit(np.array([sign * 0.45, 1.0, 0.04]))
    across = unit(np.cross([-sign, 0.0, 0.0], view))
    axis = np.stack([across, np.cross(across, view), view], axis=1)
    report = {"side": side, "motion": key, "key_index": frame}
    pics = []
    for state, src in cache.items():
        skin = fit.hand_mesh(doc, src, side)
        v, _ = fit.posed(m, skin)
        n = fit.normals(v, skin[-1])
        tree = cKDTree(skin[0])
        layers = [(v, skin[-1], SKIN, skin[0])]
        roots = []
        covered = set()
        for part in parts(side):
            g = mesh(doc, src, part)
            x, _ = fit.posed(m, g)
            r, i = tree.query(g[0])
            covered.update(tuple(sorted(row)) for row in i[g[-1]].tolist())
            signed = np.einsum("ij,ij->i", x - v[i], n[i]) * 1000
            roots.extend(signed[roi(skin[0][i])])
            layers.append((x, g[-1], part, g[0]))
        if state == "viewer":
            pics.append(("Smoothed skin", fit.render(layers[:1], axis, center)[0]))
            pics.append(("Glove before", fit.render(layers[1:], axis, center)[0]))
        image, xy, face = fit.render(layers, axis, center)
        mask = roi(xy)
        count = sum(
            tuple(sorted(row)) in covered for row in skin[-1][face[mask]].tolist()
        )
        report[state] = {
            "visible_skin_px": int(mask.sum()),
            "px_with_matching_glove_face": count,
            "root_samples": len(roots),
            "signed_gap_mm_p0_10_50_100": np.percentile(roots, [0, 10, 50, 100])
            .round(4)
            .tolist(),
            "negative_root_samples": int((np.asarray(roots) < 0).sum()),
        }
        pics.append((state + " " + str(mask.sum()) + " px", image))
    return report, pics


def sweep(doc, cache, key, side, matrices):
    data = {"clip": key, "side": side, "keys": len(matrices)}
    for mode, src in cache.items():
        skin = fit.hand_mesh(doc, src, side)
        index = cKDTree(skin[0])
        samples = []
        for part in parts(side):
            g = mesh(doc, src, part)
            ids = index.query(g[0])[1]
            sel = roi(skin[0][ids])
            samples.append((ids[sel], tuple(t[sel] for t in g[:4])))
        ids = np.concatenate([x[0] for x in samples])
        cloth = tuple(np.concatenate(x) for x in zip(*[q for _, q in samples])) + (
            None,
        )
        gap = []
        for m in matrices:
            v, _ = fit.posed(m, skin)
            n = fit.normals(v, skin[-1])
            x, _ = fit.posed(m, cloth)
            gap.append(np.einsum("ij,ij->i", x - v[ids], n[ids]) * 1000)
        d = np.array(gap)
        data[mode] = {
            "min_mm": round(float(d.min()), 5),
            "min_key": int(np.argmin(d.min(1))),
            "negative_keys": int((d.min(1) < 0).sum()),
            "negative_samples": int((d < 0).sum()),
            "total_samples": d.size,
        }
    return data


def main():
    OUT.mkdir(exist_ok=True)
    _, doc, arr = read(SOURCE)
    j, w = playback(doc, arr)
    tree = cKDTree(mesh(doc, arr, SKIN)[0])

    def attrs(key):
        n = next(n for n in doc["nodes"] if n.get("name") == key)
        return doc["meshes"][n["mesh"]]["primitives"][0]["attributes"]

    a = attrs(SKIN)
    smooth = {a["JOINTS_0"]: j, a["WEIGHTS_0"]: w}
    aligned = smooth.copy()
    for k in parts("Left") + parts("Right"):
        a = attrs(k)
        ids = tree.query(mesh(doc, arr, k)[0])[1]
        aligned[a["JOINTS_0"]] = j[ids]
        aligned[a["WEIGHTS_0"]] = w[ids]
    cache = {
        "raw GLB": arr,
        "viewer": lambda i: smooth[i] if i in smooth else arr(i),
        "517": lambda i: aligned[i] if i in aligned else arr(i),
    }
    sheet = Image.new("RGB", (5 * 350, 6 * 290), "white")
    draw = ImageDraw.Draw(sheet)
    rows = []
    sweeps = []
    for key, frame in [("bind", 0), (HAMMER, 8), (FIST, 9)]:
        mats = fit.matrices(doc, arr, key)
        m = mats[frame]
        for side in ["Left", "Right"]:
            result, images = test(doc, arr, side, cache, m, key, frame)
            sweeps.append(sweep(doc, cache, key, side, mats))
            row = len(rows)
            draw.text(
                (8, 290 * row + 2), f"{side}    {key}    key {frame}", fill="#17233c"
            )
            for c, (caption, image) in enumerate(images):
                sheet.paste(
                    image.resize((348, 250), Image.Resampling.LANCZOS),
                    (c * 350, row * 290 + 37),
                )
                draw.text((c * 350 + 8, row * 290 + 19), caption, fill="#21496e")
            rows.append(result)
            print(side, key, [result[k]["visible_skin_px"] for k in cache], flush=True)
    sheet.save(OUT / "comparison.png")
    data = {
        "sweep": sweeps,
        "source": str(SOURCE),
        "sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "method": "Node executes original softenWeights and patch with typed attribute fixtures. Original and alternate geometry support verified. Cache 12/24/24, release 0. Dorsal 640x460 ortho at 134 mm width. Full skin retained in all images. No prop occlusion, textures, physics or browser rendering. ROI measured on rest skin per visible pixel, mm, 574 < abs(x) < 593, abs(z) < 37, y > 1316. Signed separation along deformed area normals is a vertex proxy.",
        "rows": rows,
    }
    (OUT / "study.json").write_text(json.dumps(data, indent=2), encoding="utf8")
    check(
        all(
            r["517"]["visible_skin_px"] == r["raw GLB"]["visible_skin_px"] == 0
            and r["viewer"]["visible_skin_px"]
            == r["viewer"]["px_with_matching_glove_face"]
            for r in rows
        ),
        "unexpected skin coverage",
    )
    check(
        all(r["517"]["negative_keys"] == 0 for r in sweeps),
        "negative knuckle separation",
    )
    for r in sweeps:
        print(
            r["clip"],
            r["side"],
            r["keys"],
            r["viewer"]["negative_keys"],
            r["517"]["min_mm"],
        )


if __name__ == "__main__":
    main()
