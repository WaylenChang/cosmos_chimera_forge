"""Synchronize two independently rigged actors around a single shared cup."""

import sys
import json
import numpy as np
from scipy.spatial.transform import Rotation
import motion469_stage as prev
import motion466_stage as rig
import motion462_prop as prop
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion470")
OUT = prev.OUT.with_name("motion470")
META = STAGE / "470.json"
PORT = 19282
URL = f"http://127.0.0.1:{PORT}"
LABELS = {"chr_coop_pass_drink_a": "遞飲料", "chr_coop_pass_drink_b": "接飲料"}
SOURCE = OUT.parent / "motion467/body"
PAIR = """ function clearPartner470(v){
   const p=v.partner470;if(!p)return;
   p.clone.parent?.remove(p.clone);
   p.mixer.uncacheRoot(p.clone);
   p.skeletons.forEach(s=>s.dispose());
   v.partner470=null;
 }
 function pair470(v,key,t){
   const mate=key.slice(0,-1)+(key.endsWith('_a')?'b':'a');
   if(!v.partner470){
     const clip=Array.from(asset.actualClips.values()).find(x=>x.name===mate);
     if(!clip)throw Error('Missing paired role');
     const peer=createView('partner470',clip);
     v.partner470=peer;
     peer.clone.matrixAutoUpdate=false;
     v.clone.parent.add(peer.clone);
   }
   const p=v.partner470;
   v.clone.updateMatrix();
   p.clone.matrix.copy(v.clone.matrix).multiply(new THREE.Matrix4().makeRotationY(Math.PI).setPosition(0,0,.790));
   p.mixer.setTime(t);
   for(let i=0;i<p.meshes.length;i++){
     const m=p.meshes[i].mesh,src=v.meshes[i].mesh;
     m.visible=src.visible;
     m.material=src.material;
   }
   p.clone.updateMatrixWorld(true);
   p.clone.traverseVisible(style416);
 }
"""


def pair(inject):
    return PAIR + inject.replace(
        "if(!v.kit470)return;", "clearPartner470(v);if(!v.kit470)return;"
    ).replace(
        "m.updateWorldMatrix(true,false);",
        "m.updateWorldMatrix(true,false);pair470(v,key,x/30);",
    )


def config(key, x):
    return "cup", {}


def camera(js):
    return (
        rig.detail(js, "470", "0,72,100,110,111,118,123,124,150,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-2.3,.3,1.7],[3,.21,0],[2,1.35,.1],[-2,1.35,.1]",
        )
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?v.kit470.cup.getWorldPosition(new THREE.Vector3()):focus.clone();if(side)center.y+=.068;else center.z+=.395;",
        )
        .replace("side?.175:1.31", "side?.236:1.34")
        .replace(
            "frames.push({objects,",
            """const peer=v.partner470,other={};
    for(const bone of Object.keys(joints)){
      const b=peer.bones.get(bone);other[bone]=b.quaternion.toArray()
    }
    frames.push({other,peerTime:peer.mixer.existingAction(peer.clip).time,objects,""",
        )
    )


def create(study):
    a, b = (np.load(SOURCE / (name + ".npz")) for name in LABELS)
    flip = np.diag([-1.0, 1.0, -1.0])
    require(
        np.max(abs(a["origin"] - (b["origin"] @ flip + [0, 0, 0.790]))) < 1e-6,
        "shared centre",
    )
    require(np.max(abs(a["rotation"] - flip @ b["rotation"])) < 1e-6, "shared axes")
    rig.build(
        study,
        prev,
        "470",
        "469 · 地面拾取",
        "470 · 雙人交杯",
        {"cup": prop.geometry()["cup"]},
        config,
        SOURCE,
        LABELS,
        207,
        customize=pair,
    )


def verify():
    for clip, mate in zip(LABELS, reversed(LABELS)):
        frames = json.loads((OUT / "views" / (clip + ".json")).read_bytes())["frames"]
        require(
            max(abs(f["peerTime"] - f["time"]) for f in frames) < 1.0e-6, "paired clock"
        )
        with np.load(OUT / (mate + ".npz")) as ref:
            peak = max(
                (
                    Rotation.from_quat([f["other"][b] for f in frames]).inv()
                    * Rotation.from_quat(ref[b][:-1])
                )
                .magnitude()
                .max()
                for b in rig.NAMES
            )
            print(mate, "peer error", np.degrees(peak))
            require(np.degrees(peak) < 0.001, "peer mismatch")


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        verify()
