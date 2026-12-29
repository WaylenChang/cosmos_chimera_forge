"""510 dressed 30 Hz hand, head and hidden full-body surface readback."""

import argparse
import json
import numpy as np
import motion506_hair as probe
import motion510_stage as stage
from human_deformation import read
from motion493_prop import geometry
from motion445_skin import test, classify
from motion431_legs import profile

ROOT = probe.OUT / "room510"
TEMPLATE = probe.START


def configure(mode):
    name = "chr_atk_axe_hammer_2h_" + mode
    frames = 33 if mode == "front" else 35
    probe.stage = stage
    probe.STAGE = stage.STAGE
    probe.OUT = ROOT / mode
    probe.OUT.mkdir(parents=True, exist_ok=True)
    probe.NAME = name
    probe.START = (
        TEMPLATE.replace("kit499", "kit510")
        .replace("chr_atk_axe_hammer_2h_front", name)
        .replace("n!==33", "n!==" + str(frames))
        .replace("let expected=0", "let body=null;let expected=0")
        .replace(
            "if(!objects.length)",
            """v.clone.traverse(m=>{
  if(m.isSkinnedMesh&&[label(m),m.name].some(s=>normalize(s)==='fittingsurface'))body=m;
 });
 if(!body)throw Error('Missing hidden Fitting surface');
 if(!objects.length)""",
        )
        .replace(
            "let at=0;",
            "let at=0;const bodyPoints=new Float32Array(3*body.geometry.attributes.position.count);",
        )
        .replace(
            "}finally{for(const restore",
            """const pBody=body.geometry.attributes.position;
 const toTool=inverse.clone().multiply(body.matrixWorld);
 for(let i=0;i<pBody.count;i++){
   point.fromBufferAttribute(pBody,i);
   body.boneTransform(i,point);
   point.applyMatrix4(toTool).toArray(bodyPoints,3*i);
 }
 }finally{for(const restore""",
        )
        .replace(
            "positions:byteText(array)",
            "positions:byteText(array),bodyPoints:byteText(bodyPoints)",
        )
    )
    return probe.OUT


def check_skin(folder):
    records = json.loads((folder / "run.json").read_bytes())
    _, doc, arr = read(stage.STAGE / "amemori_sumiha.glb")
    bind = profile(doc, arr)
    mesh = next(n for n in doc["nodes"] if n.get("name") == "Fitting surface")
    prim = doc["meshes"][mesh["mesh"]]["primitives"][0]
    faces = arr(prim["indices"]).astype(int).reshape(-1, 3)
    attr = prim["attributes"]
    x, j, w = [arr(attr[k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")]
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)].astype(int)]
    classes = np.array([classify(k) for k in labels])
    groups = {
        k: faces[(classes[faces] == k).any(1)]
        for k in ("Left", "Right", "Trunk", "Head", "LeftLeg", "RightLeg")
    }
    for s, sign in zip(("Left", "Right"), (1, -1)):
        key = s + "UpperArm"
        zone = (sign * (x[:, 0] - bind[key][0, 3]) > 0.063) & (labels == key)
        groups[key] = faces[zone[faces].all(1)]
    p, _, ix = geometry()["hammer"]
    hits = {}
    for i, row in enumerate(records):
        v = (
            np.fromfile(folder / f"body_{i}.bin", dtype="<f4")
            .reshape(-1, 3)
            .astype(float)
        )
        if v.shape != x.shape or not np.isfinite(v).all():
            raise ValueError("Body readback")

        def check(k, a, b):
            n = test(a, b)
            if n:
                hits.setdefault(k, {})[i] = n

        check("body-hammer", v[faces], p[ix])
        for s, t in (("Left", "Right"), ("Right", "Left")):
            for bone in (s, s + "UpperArm"):
                for target in ("Trunk", "Head", "LeftLeg", "RightLeg", t):
                    if bone == "Right" and target == "Left":
                        continue
                    check(bone + "-" + target, v[groups[bone]], v[groups[target]])
    report = dict(
        clip=probe.NAME,
        frames=len(records),
        vertices=len(x),
        triangles=len(faces),
        hits=hits,
    )
    (probe.OUT / "skin.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(report, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--mode", choices=["front", "sweep", "both"], default="both")
    args = parser.parse_args()
    for mode in ["front", "sweep"] if args.mode == "both" else [args.mode]:
        out = configure(mode)
        if args.capture:
            new = probe.capture()
            (out / "latest.txt").write_text(new.name, encoding="utf8")
            print("Closed 510 probe tab", mode, flush=True)
        else:
            folder = out / (out / "latest.txt").read_text(encoding="utf8")
            probe.evaluate(folder)
            check_skin(folder)
