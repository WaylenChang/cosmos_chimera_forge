"""Bounded 438 fixed-step Three.js hair readback in an isolated existing-CDP tab."""

import csv
from hashlib import sha256
import json
import os
import subprocess
import time

import motion431_contact as contact
import motion438_stage as stage
import numpy as np
from human_deformation import read

OUT = stage.OUT / "hair"
STAGE = stage.STAGE
NAME = "chr_gather_chop"

START = r"""
(()=>{
 cancelAnimationFrame(frame);
 const fixed=window.playback96;
 fixed.stop();window.freeze=false;
 const keys=new Map([...asset.actualClips].map(([key,c])=>[c.name,key]));
 const clip='chr_gather_chop';
 window.freeze=true;
 try{
   const s=$('clipSelect');s.value=keys.get(clip);
   if(!s.value)throw Error(clip);
   s.dispatchEvent(new Event('change',{bubbles:true}));
 }finally{window.freeze=false}
 const v=views[0],n=Math.round(v.clip.duration*30);
 if(v.clip.name!==clip||n!==32)throw Error('Unexpected clip '+v.clip.name);
 const byteText=values=>{
   const bytes=new Uint8Array(values.buffer,values.byteOffset,values.byteLength);
   let s='';
   for(let j=0;j<bytes.length;j+=16384)s+=String.fromCharCode(...bytes.subarray(j,j+16384));
   return btoa(s);
 };
 const label=m=>m.userData.name||m.name;
 const normalize=s=>s.replace(/[^A-Za-z0-9]/g,'').toLowerCase();
 const groups=GROUPS438,objects=[],point=new THREE.Vector3();
 let expected=0,topology=[],axepoints=null,axeindex=null;
 function sample(j){
   const now=1000+1000*j/30;
   fixed.pump(now);
   while(fixed.due())fixed.pump(now);
   fixed.render();
   const t=v.mixer.existingAction(v.clip).time;
   if(Math.abs(clock-j/30)>1e-6||Math.abs(t-clock)>1e-5||v!==views[0]||v.clip.name!==clip)
      throw Error('Timeline mismatch at '+j);
   const {axe}=v.chop431;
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
 window.inspectHair438=sample;
 return {clip,n};
})()
"""


def capture():
    raw, doc, _ = read(STAGE / stage.MODEL)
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
        sha256(raw).hexdigest() != meta[stage.MODEL]
        or sha256((STAGE / "verify.cjs").read_bytes()).hexdigest() != meta["verify.cjs"]
    ):
        raise ValueError("438 manifest drift")
    prefix = js[: js.index(" const result=await ev")]
    prefix = prefix.replace(
        'await send("Page.navigate"',
        '''await send("Page.enable");
 await send("Page.addScriptToEvaluateOnNewDocument",{source:"window.freeze=true"});
 await send("Page.navigate"''',
    )
    prefix = (
        prefix.replace("climb_move", "gather_chop")
        .replace("retry<900", "retry<240")
        .replace("retry===899", "retry===239")
    )
    prefix = prefix.replace("process.chdir(room);", "process.chdir(room);").replace(
        "if(!/^[A-Za-z0-9_-]+$/.test(process.env.OUT||''))throw Error('Set OUT to a new study name');",
        "if(!path.isAbsolute(process.env.OUT))throw Error('Expected absolute output path');",
    )
    probe = START.replace("GROUPS438", json.dumps(groups))
    code = (
        prefix
        + " const about=await ev("
        + json.dumps(probe)
        + ");"
        + r"""
 const records=[];
 for(let k=0;k<about.n;k++){
   const row=await ev("window.inspectHair438("+k+")");
   fs.writeFileSync(path.join(process.env.OUT,"pose_"+k+".bin"),Buffer.from(row.positions,'base64'));
   delete row.positions;
   records.push(row);
   if(k%8===0||k===31)console.log(about.clip,k,row.t,k===0?row.topology.length:"");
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
    control = stage.OUT.parent / "motion437/contact/contacts.csv"
    with control.open(encoding="utf-8-sig", newline="") as f:
        reference = {
            (float(r["key"]), r["group"], r["axe"]): float(r["min_mm"])
            for r in csv.DictReader(f)
        }
    if len(records) != 32 or len(expected) != 32:
        raise ValueError("Frame count")
    mount_error = max(
        abs(np.array(r["pose"]) - a["axe"]).max() for r, a in zip(records, expected)
    )
    if mount_error > 1e-5:
        raise ValueError(("438 registered axe drift", mount_error))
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
    if (
        len(vertices) != 504
        or len(triangles) != 168
        or triangles.max() >= len(vertices)
    ):
        raise ValueError("Axe topology")
    measure = contact.binary()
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
        for axis, tri in [("Handle", triangles[:120]), ("Head", triangles[120:])]:
            score = measure(p, faces, group, vertices[tri], 2)
            for k, (d, face, tool, hits) in enumerate(score):
                gap = float(np.sqrt(d) * 1000)
                old = reference[i, kinds[k], axis]
                rows.append(
                    dict(
                        key=i,
                        seconds=r["t"],
                        axe=axis,
                        region=kinds[k],
                        node=mesh[owners[int(face)]]["name"],
                        gap_mm=gap,
                        static_mm=old,
                        change_mm=gap - old,
                        intersected_faces=int(hits),
                    )
                )
    with (OUT / "distances.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    minima = [
        min(
            [r for r in rows if r["region"] == k and r["axe"] == a],
            key=lambda r: r["gap_mm"],
        )
        for k in kinds
        for a in ["Handle", "Head"]
    ]
    summary = dict(
        capture=folder.name,
        readback="438 fixed render 30 Hz CPU boneTransform in local axe frame",
        glb=pins[stage.MODEL],
        studio=pins["studio.js"],
        clip=NAME,
        frames=len(records),
        meshes=len(mesh),
        skinned=sum(1 for item in mesh if item["skin"]),
        vertices=offset,
        triangles=len(faces),
        axe_registration_error=float(mount_error),
        intersected_faces=sum(r["intersected_faces"] for r in rows),
        minima=minima,
        first_step=records[0]["ornaments"],
        last_step=records[-1]["ornaments"],
    )
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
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
