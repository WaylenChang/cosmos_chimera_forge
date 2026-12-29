"""Verify fresh mounted motion across the wrap and the drawn inset boundaries."""

import base64
import json
import sys

import stage419 as stage
from measure328 import run, read

PLAN = [["getup", 33], ["atk_axe_1h_dash", 30]]
BRIDGES = """
   const support=[];
   const pieces=[];
   v.clone.traverseVisible(m=>{
    if(m.name.startsWith('Pleat_inset419_'))support.push(m);
    if(m.isMesh&&m.name.startsWith('Knife_pleat')&&m.geometry.attributes.position.count===570)pieces.push(m);
   });
   if(pieces.length!==42)throw Error('Missing material');
   const vec=new THREE.Vector3();
   const point=(m,i)=>m.boneTransform(i,vec.fromBufferAttribute(m.geometry.attributes.position,i)).applyMatrix4(m.matrixWorld).clone();
   const hips=v.bones.get('Hips').matrixWorld.clone().invert();
   const samples=pieces.map(m=>[m.name,point(m,7).applyMatrix4(hips).toArray(),point(m,277).applyMatrix4(hips).toArray()]);
   const seams=[];
   for(const m of support){
    const part=m.userData.studyPart,ring=pieces.filter(p=>p.userData.studyPart===part);
    const theta=p=>{
     const cut=p.geometry.userData.cut156;
     return Math.atan2(cut.getX(7),cut.getZ(7));
    };
    ring.sort((a,b)=>theta(a)-theta(b));
    const count=ring.length;
    const att=m.geometry.attributes;
    if(att.position.count!==38*count||m.geometry.index.count!==count*108||
       m.material.side!==THREE.DoubleSide||!m.visible||!att.normal.array.every(Number.isFinite))throw Error('Invalid bridge '+part);
    let err=0,width=0;
    for(let i=0;i<count;i++)for(let r=0;r<19;r++){
     const k=i*38+2*r;
     const a=point(m,k),b=point(m,k+1);
     err=Math.max(err,a.distanceTo(point(ring[i],285+15*r+14)),b.distanceTo(point(ring[(i+1)%count],285+15*r)));
     width=Math.max(width,a.distanceTo(b));
    }
    if(!(err<.000001))throw Error('Seam separation '+err);
    seams.push({part,count,err,width});
   }
   if(seams.length!==EXPECTED)throw Error('Bridge count '+seams.length);
   snapshots.at(-1).insets=seams;
   snapshots.at(-1).hem=samples;
   snapshots.at(-1).calls=renderer.info.render.calls;
"""


def capture(room):
    def edit(code, probe, out):
        src = (
            probe[: probe.index(" const plan=")]
            + " const plan="
            + json.dumps(PLAN)
            + ";\n"
            + probe[probe.index(" const snapshots=") :]
        )
        src = src.replace(
            "if([0,3,n,30,33,60,63].includes(j)){",
            "if([0,5,6,8,12,15,16,21,22,26,n].includes(j)){",
        )
        a = src.index("     const canvas=")
        b = src.index("     images.push", a)
        src = src[:a] + "     const canvas=renderer.domElement;\n" + src[b:]
        src = src.replace(
            " }\n for(const [name,n] of plan)",
            BRIDGES.replace("EXPECTED", str(2 if room == stage.ROOM else 0))
            + "\n }\n for(const [name,n] of plan)",
        )
        assert "Seam separation" in src
        return code.replace(json.dumps(probe), json.dumps(src))

    folder = run(True, True, room, False, edit)
    r = read(folder, "result")
    shots = [
        s
        for s in r["snapshots"]
        if s["j"] in [0, 5, 6, 8, 12, 15, 16, 21, 22, 26, dict(PLAN)[s["clip"][4:]]]
    ]
    for row, img in zip(shots, r["images"], strict=True):
        (folder / (row["clip"] + "-" + str(row["j"]) + ".png")).write_bytes(
            base64.b64decode(img.split(",")[1])
        )
    print(folder.name, flush=True)
    return folder


def compare(ref, folder):
    a, b = [read(p, "result")["snapshots"] for p in [ref, folder]]
    assert read(ref, "served")["studio.js"] == stage.PIN
    assert read(folder, "served")["studio.js"] == stage.release.digest(
        stage.ROOM / "studio.js"
    )
    assert read(ref, "mount") == read(folder, "mount") and len(b) == 65
    for x, y in zip(a, b, strict=True):
        for key in ("clip", "j", "clock", "bones", "phase"):
            assert x[key] == y[key], (x["clip"], x["j"], key)
        assert [v[0] for v in x["geometry"]] == [
            v[0] for v in y["geometry"] if not v[0].startswith("Pleat_inset419_")
        ]
        assert y["calls"] == x["calls"] + 2
    report = dict(
        control=ref.name,
        trial=folder.name,
        frames=len(b),
        calls=b[0]["calls"],
        gap=max(m["err"] for s in b for m in s["insets"]),
        span=max(m["width"] for s in b for m in s["insets"]),
    )
    (folder / "pair419.json").write_text(json.dumps(report, indent=2))
    print(report)


if __name__ == "__main__":
    ref = stage.base.ROOM / sys.argv[1] if sys.argv[1:] else capture(stage.base.ROOM)
    dst = stage.ROOM / sys.argv[2] if sys.argv[2:] else capture(stage.ROOM)
    compare(ref, dst)


def remount():
    def edit(code, probe, out):
        src = (
            probe[: probe.index(" const plan=")]
            + """
 const results=[];
 let now=1000;
 for(const [key,value] of [['pack','original'],['pack','off'],['pack','original'],
  ['bottoms','off'],['bottoms','original'],['middle','off'],['middle','original']]){
  asset.outfit.set(key,value);applyVisibility();
  for(let frame=0;frame<2;frame++){
   fixed.pump(now);
   while(fixed.due())fixed.pump(now);
   fixed.render();
   const v=views[0];
   const panels=[];
   v.clone.traverseVisible(m=>{
    if(!m.isMesh)return;
    const a=m.geometry.attributes;
    if(!a.position.array.every(Number.isFinite))throw Error('Nonfinite '+m.name);
    if(m.name.startsWith('Pleat_inset419_'))panels.push([m.name,a.position.count]);
   });
   if(panels.length!==(asset.outfit.get('bottoms')==='off'?0:2))throw Error('Stale pleat inset');
   results.push({key,value,panels,calls:renderer.info.render.calls});
   now+=1000/30;
  }
 }
 return {summary:results.map(x=>x.calls),results};
})()"""
        )
        return code.replace(json.dumps(probe), json.dumps(src))

    folder = run(True, True, stage.ROOM, False, edit)
    draws = read(folder, "result")["summary"]
    assert len(draws) == 14 and draws[0] == draws[4] == draws[8] == draws[-1] == 432
    assert max(draws[2], draws[6], draws[10]) < 432
    return folder
