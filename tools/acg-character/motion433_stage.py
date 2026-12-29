"""One-hand sword + shield branch for the perfect block. Other modes remain open."""

import json
import shutil
import subprocess
import sys
import numpy as np
import motion432_stage as prior
import motion433_guard as guard
from motion429_rig import require
from human_deformation import read

STAGE = prior.STAGE.with_name("motion433")
OUT = prior.OUT.with_name("motion433")
MODEL = prior.MODEL
ENTRY = prior.ENTRY
PORT = 19245
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "433.json"
NAME = guard.NAME
room = prior.room

HOOK = """
 const kit433=DATA433;
 function detach433(v){
  if(!v.gear433)return;
  for(const m of Object.values(v.gear433)){
    m.parent?.remove(m);m.geometry.dispose();m.material.dispose();
  }
  v.gear433=null;v.studioProp=null;
  v.studioPropId=undefined;v.gripClip=undefined;
  if(v===views[0])message.textContent='';
 }
 function shield433(v){
   if(!['body','dressed'].includes(state.layer)||prop.value==='off'){
     detach433(v);return;
   }
   if(!v.gear433){
     clearGrip(v);
     v.studioProp?.parent?.remove(v.studioProp);
     v.studioProp=null;v.studioPropId=undefined;
     v.gripClip='chr_perfect_block';
     const gear={};
     const decode=(b,T)=>new T(Uint8Array.from(atob(b),ch=>ch.charCodeAt(0)).buffer);
     for(const [side,data] of Object.entries(kit433)){
       const node=v.bones.get(side+'Hand'),g=new THREE.BufferGeometry();
       for(const k of ['position','normal','color'])
          g.setAttribute(k,new THREE.BufferAttribute(decode(data[k],Float32Array),3));
       g.setIndex(new THREE.BufferAttribute(decode(data.index,Uint16Array),1));
       const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,metalness:.3,roughness:.58}));
       m.userData.prop431=true;m.name=data.name;
       m.matrix.fromArray(data.mount);m.matrix.decompose(m.position,m.quaternion,m.scale);
       m.matrixAutoUpdate=false;node.add(m);gear[side]=m;
     }
     v.gear433=gear;v.studioProp=gear.Right;v.studioPropId='SwordShield433';
   }
   if(v===views[0])message.textContent='單手劍與盾 · 完美格擋';
   for(const m of Object.values(v.gear433))m.updateWorldMatrix(true,false);
 }
"""


def patch(s, kit):
    def change(old, new):
        nonlocal s
        require(s.count(old.encode()) == 1, old)
        s = s.replace(old.encode(), new.encode())

    k = " function clearGrip(view){"
    change(
        k,
        HOOK.replace("DATA433", json.dumps(kit, separators=(",", ":")))
        + k
        + "\n  detach433(view);",
    )
    k = "   if(meta?.rainProfile==='amemori_sumiha'&&view.clip?.name==='chr_gather_chop'){"
    change(
        k,
        """   if(view.gear433 && view.clip?.name!=='chr_perfect_block')detach433(view);
   if(meta?.rainProfile==='amemori_sumiha'&&view.clip?.name==='chr_perfect_block'){
    shield433(view);
   }else """
        + k,
    )
    change("const climbStart=", "const climbStart=startup==='perfect_block'||")
    return s.replace("432 · 手臂與握持".encode(), "433 · 劍盾格擋".encode())


def build():
    m = json.loads(prior.META.read_bytes())
    room.verify(prior.STAGE, False, m, prior.URL, ENTRY)
    raw, d, a = read(prior.STAGE / MODEL)
    clips = guard.solve(d, a)
    kit = guard.payload(d, a)
    ids = [c["name"] for c in d["animations"]]
    require(ids.count(NAME) == 1 and set(clips) == {NAME}, "guard route")
    index = ids.index(NAME)
    old = d["animations"].pop(index)
    glb = prior.base.prev.append_glb(
        d, raw, clips, expected_count=195, study="433 one hand shield"
    )
    # Restore the catalog order for player and controller lookup.
    import struct

    n = struct.unpack_from("<I", glb, 12)[0]
    d["animations"].insert(index, d["animations"].pop())
    glb = prior.base.encode(d, glb[28 + n :])

    def populate(folder):
        for k in m["inputs"]:
            dst = folder / k
            if k == MODEL:
                dst.write_bytes(glb)
            elif k == "studio.js":
                dst.write_bytes(patch((prior.STAGE / k).read_bytes(), kit))
                subprocess.run(["node", "--check", str(dst)], check=True)
            elif k == "verify.cjs":
                dst.write_bytes(
                    (prior.STAGE / k).read_bytes().replace(b":19244/", b":19245/")
                )
            else:
                shutil.copyfile(prior.STAGE / k, dst)
        (folder / "stage.json").write_text(json.dumps(dict(port=PORT)))
        info = dict(
            inputs={k: prior.base.release.digest(folder / k) for k in m["inputs"]},
            generated={},
        )
        (folder / META.name).write_text(json.dumps(info, indent=2))

    def confirm(folder):
        require((folder / MODEL).read_bytes() == glb, "existing 433 differs")
        _, doc, arr = read(folder / MODEL)
        require(
            [c["name"] for c in doc["animations"]] == ids
            and doc["animations"][index] != old,
            "catalog",
        )
        t, hips, q = clips[NAME]
        c = doc["animations"][index]
        require(len(c["channels"]) == 54 and len(t) == 22, "contract")
        for ch in c["channels"]:
            sampler = c["samplers"][ch["sampler"]]
            key = doc["nodes"][ch["target"]["node"]]["name"]
            expected = q[key] if ch["target"]["path"] == "rotation" else hips
            require(
                np.array_equal(arr(sampler["input"]).ravel(), t)
                and np.array_equal(arr(sampler["output"]), expected),
                key,
            )
        room.verify(
            folder, False, json.loads((folder / META.name).read_bytes()), URL, ENTRY
        )

    room.stage(STAGE, populate, confirm)
    (OUT / "trial.json").write_text(
        json.dumps([dict(clip=NAME, trial=True, mode="one_hand_shield", impact=6)])
    )
    print(URL + ENTRY, prior.base.release.digest(STAGE / MODEL))


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY)
    else:
        build()
