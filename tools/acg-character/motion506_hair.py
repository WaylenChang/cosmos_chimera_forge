"""Bounded 506 fixed-step Three.js hair readback in an isolated existing-CDP tab."""

import csv
from hashlib import sha256
import json
import os
import subprocess
import time

import motion499_stage as stage
import numpy as np
from human_deformation import read
from motion430_axe import tool_hits


def pair(p, faces, group, tool, n):
    rows = []
    low = tool.min((0, 1))
    high = tool.max((0, 1))
    for i in range(n):
        ix = np.flatnonzero(group == i)
        v = p[faces[ix]]
        lo = v.min(1)
        hi = v.max(1)
        d = np.linalg.norm(np.maximum(np.maximum(lo - high, low - hi), 0), axis=1)
        candidates = ix[d <= 0]
        if len(candidates):
            pairs = tool_hits(
                p * 1000,
                faces[candidates],
                candidates,
                tool.reshape(-1, 3),
                np.arange(tool.size // 3).reshape(-1, 3),
            )
            count = sum(pairs.values())
        else:
            count = 0
        rows.append(
            (d.min() ** 2, next(iter(pairs)) if count else ix[d.argmin()], 0, count)
        )
    return rows


OUT = stage.OUT.parent / "motion506"
STAGE = stage.STAGE
NAME = "chr_atk_axe_hammer_2h_front"

START = r"""
(()=>{
 cancelAnimationFrame(frame);
 const fixed=window.playback96;
 fixed.stop();window.freeze=false;
 const keys=new Map([...asset.actualClips].map(([key,c])=>[c.name,key]));
 const clip='chr_atk_axe_hammer_2h_front';
 window.freeze=true;
 try{
   const s=$('clipSelect');s.value=keys.get(clip);
   if(!s.value)throw Error(clip);
   s.dispatchEvent(new Event('change',{bubbles:true}));
 }finally{window.freeze=false}
 const v=views[0],n=Math.round(v.clip.duration*30);
 if(v.clip.name!==clip||n!==33)throw Error('Unexpected clip '+v.clip.name);
 const byteText=values=>{
   const bytes=new Uint8Array(values.buffer,values.byteOffset,values.byteLength);
   let s='';
   for(let j=0;j<bytes.length;j+=16384)s+=String.fromCharCode(...bytes.subarray(j,j+16384));
   return btoa(s);
 };
 const label=m=>m.userData.name||m.name;
 const normalize=s=>s.replace(/[^A-Za-z0-9]/g,'').toLowerCase();
 const groups=GROUPS506,objects=[],point=new THREE.Vector3();
 let expected=0,topology=[],axepoints=null,axeindex=null;
 function sample(j){
   const now=1000+1000*j/30;
   fixed.pump(now);
   while(fixed.due())fixed.pump(now);
   fixed.render();
   const t=v.mixer.existingAction(v.clip).time;
   if(Math.abs(clock-j/30)>1e-6||Math.abs(t-clock)>1e-5||v!==views[0]||v.clip.name!==clip)
      throw Error('Timeline mismatch at '+j);
   const axe=v.kit499?.hammer;
   if(!axe.visible || !axe.matrixWorld)throw Error('Missing mount');
   if(j===0){
      axepoints=byteText(Float32Array.from(axe.geometry.attributes.position.array));
      axeindex=byteText(Uint32Array.from(axe.geometry.index.array));
      v.clone.traverseVisible(m=>{
        if(!m.isMesh)return;
        const source=label(m),parent=label(m.parent)||'';
        const id=normalize(source),kind=groups[id]||groups[normalize(m.name)]||
             (parent.startsWith('02')?'Hair':parent.startsWith('03')?'Ornament':null);
        if(!kind)return;
        const p=m.geometry.attributes.position;
        const ix=m.geometry.index?.array || Array.from({length:p.count},(_,i)=>i);
        objects.push(m);
        topology.push({name:source,raw:m.name,parent,kind,count:p.count,skin:!!m.isSkinnedMesh,
               indices:byteText(Uint32Array.from(ix))});
        expected+=p.count;
      });
      if(!objects.length)throw Error('No visible head accessories');
   }
   const inverse=axe.matrixWorld.clone().invert(),array=new Float32Array(3*expected),undo=[];
   let at=0;
   try{
     for(const entry of v.meshes){
       const restore=prepareMorphDraw(entry);
       if(restore)undo.push(restore);
     }
     for(const [k,m] of objects.entries()){
       const attr=m.geometry.attributes.position,mat=inverse.clone().multiply(m.matrixWorld);
       if(!m.visible||attr.count!==topology[k].count)throw Error('Changed mesh '+label(m));
       for(let i=0;i<attr.count;i++){
         point.fromBufferAttribute(attr,i);
         if(m.isSkinnedMesh)m.boneTransform(i,point);
         point.applyMatrix4(mat).toArray(array,at);
         at+=3;
       }
     }
   }finally{for(const restore of undo)restore()}
   if(at!==3*expected)throw Error('Readback count');
   const pose=v.clone.matrixWorld.clone().invert().multiply(axe.matrixWorld).toArray();
   return {j,t,clock,pose,positions:byteText(array),
        ...(j===0?{topology,axepoints,axeindex}:{}),ornaments:window.ornament371?{...window.ornament371}:null};
 }
 window.inspectHair506=sample;
 return {clip,n};
})()
"""


def capture():
    raw, doc, _ = read(STAGE / "amemori_sumiha.glb")
    groups = {}
    nodes = doc["nodes"]
    for p in nodes:
        if p.get("name", "")[:2] in ("02", "03"):
            for i in p.get("children", []):
                if "mesh" in nodes[i]:
                    name = "".join(c for c in nodes[i]["name"].lower() if c.isalnum())
                    groups[name] = "Hair" if p["name"].startswith("02") else "Ornament"
    if len(groups) != 98:
        raise ValueError(("Unexpected head objects", len(groups)))
    js = (STAGE / "verify.cjs").read_text(encoding="utf8")
    meta = json.loads(stage.META.read_bytes())["inputs"]
    if (
        sha256(raw).hexdigest() != meta["amemori_sumiha.glb"]
        or sha256((STAGE / "verify.cjs").read_bytes()).hexdigest() != meta["verify.cjs"]
    ):
        raise ValueError("506 manifest drift")
    prefix = js[: js.index(" const result=await ev")]
    prefix = prefix.replace(
        'await send("Page.navigate"',
        '''await send("Page.enable");
 await send("Page.addScriptToEvaluateOnNewDocument",{source:"window.freeze=true"});
 await send("Page.navigate"''',
    )
    prefix = prefix.replace("retry<900", "retry<240").replace(
        "retry===899", "retry===239"
    )
    prefix = prefix.replace("process.chdir(room);", "process.chdir(room);").replace(
        "if(!/^[A-Za-z0-9_-]+$/.test(process.env.OUT||''))throw Error('Set OUT to a new study name');",
        "if(!path.isAbsolute(process.env.OUT))throw Error('Expected absolute output path');",
    )
    probe = START.replace("GROUPS506", json.dumps(groups))
    code = (
        prefix
        + " const about=await ev("
        + json.dumps(probe)
        + ");"
        + r"""
 const records=[];
 for(let k=0;k<about.n;k++){
   const row=await ev("window.inspectHair506("+k+")");
   fs.writeFileSync(path.join(process.env.OUT,"pose_"+k+".bin"),Buffer.from(row.positions,'base64'));
   delete row.positions;
   if(row.bodyPoints){
    fs.writeFileSync(path.join(process.env.OUT,"body_"+k+".bin"),Buffer.from(row.bodyPoints,'base64'));
    delete row.bodyPoints;
   }
   records.push(row);
   if(k%8===0||k===32)console.log(about.clip,k,row.t,k===0?row.topology.length:"");
 }
 fs.writeFileSync(path.join(process.env.OUT,"run.json"),JSON.stringify(records));
 }
 """
        + js[js.index("}finally{ws.close()") :]
    )
    folder = OUT / f"take{time.time_ns()}"
    subprocess.run(
        ["node", "-", "detail"],
        input=code.encode(),
        cwd=STAGE,
        env={
            **os.environ,
            "OUT": str(folder),
            "DENSE": "1",
            "ROOM_CDP_PORT": "19383",
            "BASE155": "0",
        },
        check=True,
    )
    return folder


def evaluate(folder):
    import base64

    def decode(raw, dtype):
        return np.frombuffer(base64.b64decode(raw, validate=True), dtype=dtype)

    pins = json.loads(stage.META.read_bytes())["inputs"]
    for k, v in json.loads((folder / "served.json").read_bytes()).items():
        if pins[k.replace("-astra_fit", "")] != v:
            raise ValueError("Player hash mismatch")
    records = json.loads((folder / "run.json").read_bytes())
    expected = json.loads((stage.OUT / "views" / (NAME + ".json")).read_bytes())[
        "frames"
    ]
    count = 35 if NAME.endswith("sweep") else 33
    if len(records) != count or len(expected) < count:
        raise ValueError(("frame count", len(records), len(expected)))
    mount_error = max(
        abs(np.array(r["pose"]) - a["objects"]["hammer"]).max()
        for r, a in zip(records, expected)
    )
    if mount_error > 1e-5:
        raise ValueError(("506 registered hammer drift", mount_error))
    mesh = records[0]["topology"]
    faces = []
    owners = []
    group = []
    offset = 0
    kinds = ["Hair", "Ornament"]
    for i, item in enumerate(mesh):
        ix = decode(item["indices"], "<u4").astype(np.int32).reshape(-1, 3)
        if ix.min() < 0 or ix.max() >= item["count"]:
            raise ValueError(item["name"])
        faces.append(ix + offset)
        owners.append(np.full(len(ix), i, dtype=np.int32))
        group.append(np.full(len(ix), kinds.index(item["kind"]), dtype=np.int32))
        offset += item["count"]
    faces = np.concatenate(faces)
    owners = np.concatenate(owners)
    group = np.concatenate(group)
    if len(mesh) != 98 or not np.array_equal(np.bincount(group), [78480, 109400]):
        raise ValueError(("Head topology changed", len(mesh), np.bincount(group)))
    vertices = decode(records[0]["axepoints"], "<f4").reshape(-1, 3).astype(float)
    triangles = decode(records[0]["axeindex"], "<u4").reshape(-1, 3)
    if triangles.max() >= len(vertices):
        raise ValueError("Hammer topology")
    import motion493_prop as hammer

    p0, _, ix0 = hammer.geometry()["hammer"]
    if not np.array_equal(ix0, triangles) or abs(vertices - p0).max() > 1e-6:
        raise ValueError("Hammer drift")
    measure = pair
    head = vertices[triangles, 1].max(1) > 0.96
    rows = []
    for i, r in enumerate(records):
        if i != r["j"] or abs(r["t"] - i / 30) > 1e-6:
            raise ValueError(i)
        p = (
            np.fromfile(folder / f"pose_{i}.bin", dtype="<f4")
            .reshape(-1, 3)
            .astype(float)
        )
        if len(p) != offset or not np.isfinite(p).all():
            raise ValueError("Invalid vertex stream")
        for axis, tri in [("Handle", triangles[~head]), ("Head", triangles[head])]:
            score = measure(p, faces, group, vertices[tri], 2)
            for k, (d, face, tool, hits) in enumerate(score):
                gap = float(np.sqrt(d) * 1000)

                rows.append(
                    dict(
                        key=i,
                        seconds=r["t"],
                        hammer=axis,
                        region=kinds[k],
                        crossed_node=mesh[owners[int(face)]]["name"] if hits else None,
                        bbox_lower_mm=gap,
                        crossing_pairs=int(hits),
                    )
                )
    with (OUT / "bounds.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    minima = [
        min(
            [r for r in rows if r["region"] == k and r["hammer"] == a],
            key=lambda r: r["bbox_lower_mm"],
        )
        for k in kinds
        for a in ["Handle", "Head"]
    ]
    summary = dict(
        capture=folder.name,
        readback="506 fixed render 30 Hz CPU boneTransform in local hammer frame",
        glb=pins["amemori_sumiha.glb"],
        studio=pins["studio.js"],
        clip=NAME,
        frames=len(records),
        meshes=len(mesh),
        skinned=sum(1 for item in mesh if item["skin"]),
        vertices=offset,
        triangles=len(faces),
        hammer_registration_error=float(mount_error),
        crossing_pairs=sum(r["crossing_pairs"] for r in rows),
        minima=minima,
        first_step=records[0]["ornaments"],
        last_step=records[-1]["ornaments"],
    )
    (OUT / "bounds.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reuse", type=int, help="Existing local capture ID after take"
    )
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    evaluate(OUT / f"take{args.reuse}" if args.reuse else capture())
