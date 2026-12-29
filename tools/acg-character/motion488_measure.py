"""Check apparent cuff-to-ground conflicts in the mounted planting and pickup takes."""

import json
from PIL import Image
import numpy as np
import motion484_stage as parent
import motion488_stage as trial
import time
import sys
from motion429_rig import require
from motion429_preview import capture

NAMES = [
    "chr_pickup_kneeling",
    "chr_interact_pickup",
    "chr_farm_plant",
    "chr_pickup_table",
]
TEST = """
   const silk={},floor480={},inv480=v.clone.matrixWorld.clone().invert();
   const pt480=new THREE.Vector3();
function check488(m,pos,skinned,mat){
   const n=2337,idx=m.geometry.index.array;
   if(pos.count!==2*n||!idx)throw Error('wrong topology');
   const xyz=new Float64Array(pos.count*3),p=new THREE.Vector3(),q=new THREE.Vector3(),r=new THREE.Vector3();
   for(let i=0;i<pos.count;i++){
     p.fromBufferAttribute(pos,i);
     if(skinned)m.boneTransform(i,p);
     p.applyMatrix4(mat).toArray(xyz,3*i);
   }
   const dist=(a,b)=>p.fromArray(xyz,3*a).distanceTo(q.fromArray(xyz,3*b)),stats=[];
   for(const off of [0,n]){
     const warp=[],weft=[],low=[],hit=[];
     let area=0,small=0;
     for(let i=off;i<off+n;i++){
       if(xyz[3*i+1]<0)low.push(i-off);
       if((i-off)%57===0){
         let sum=0;
         for(let j=i;j<i+56;j++)sum+=dist(j,j+1);
         weft.push(sum);
       }
       if(i<off+57){
         let sum=0;
         for(let j=i;j<off+n-57;j+=57)sum+=dist(j,j+57);
         warp.push(sum);
       }
     }
     for(let t=0;t<idx.length;t+=3){
       const a=idx[t],b=idx[t+1],c=idx[t+2];
       if(Math.min(a,b,c)<off||Math.max(a,b,c)>=off+n)continue;
       if(Math.min(xyz[a*3+1],xyz[b*3+1],xyz[c*3+1])<0)hit.push(t/3);
       p.fromArray(xyz,a*3);q.fromArray(xyz,b*3);r.fromArray(xyz,c*3);
       const val=.5*q.sub(p).cross(r.sub(p)).length();
       if(val<1e-10)small++;area+=val;
     }
     stats.push({area,small,warp,weft,hit,low:low.length});
   }
   return stats
}

   v.clone.traverseVisible(m=>{
     if(!m.isMesh)return;
     const name=m.userData.name||m.name;
     if(!/draped silk|boot|shoe|sandal|tabi|sock|sole|footwear/i.test(name))return;
     const pos=m.geometry.attributes.position;
     const mat=inv480.clone().multiply(m.matrixWorld);
     let low=Infinity,xyz=[];
     const skinned=m.isSkinnedMesh&&m.material.skinning!==false;
     if(skinned)m.skeleton.update();
     for(let p=0;p<pos.count;p++){
       pt480.fromBufferAttribute(pos,p);
       if(skinned)m.boneTransform(p,pt480);
       pt480.applyMatrix4(mat);
       if(pt480.y<low){low=pt480.y;xyz=pt480.toArray()}
     }
     if(name.startsWith('Draped silk'))silk[name]=check488(m,pos,skinned,mat);
     if(!floor480[name]||low<floor480[name][1])floor480[name]=xyz;
   });
   frames.push({floor480,silk,clock,
"""


def detail(js):
    return (
        js.replace(
            "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
            "...(clip.endsWith('plant')?[25,32,37,39,41,47,50,53,56]:n>30?[10,20,25,28,29,31,35,40,45]:[0,5,7,9,10,11,12,14,16])",
        )
        .replace("frames.push({clock,", TEST)
        .replace(
            "[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]",
            "[2,.32,2],[-3,.01,0],[-.55,.03,2],[-2,.18,.64]",
        )
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at('RightMiddleProximal'):focus.clone();if(!side)center.z+=.2;",
        )
        .replace("side?.156:1.22", "side?.146:1.02")
    )


def main(stage):
    OUT = trial.OUT / stage.OUT.name
    start = time.monotonic()
    OUT.mkdir(exist_ok=True)
    (OUT / "trial.json").write_text(
        json.dumps([dict(clip=k, trial=True) for k in NAMES])
    )
    summary = {}
    for k in NAMES:
        p = OUT / "views" / (k + ".json")
        if not p.exists():
            capture(
                k, root=OUT, stage=stage.STAGE, manifest=stage.META, transform=detail
            )
        doc = json.loads(p.read_bytes())
        frames = doc["frames"]
        other = trial.OUT.parent / (
            "motion476"
            if k == NAMES[2]
            else "motion466"
            if k == NAMES[3]
            else "motion469"
        )
        ref = json.loads((other / "views" / p.name).read_bytes())["frames"]
        for a, b in zip(frames, ref, strict=True):
            require(
                all(
                    np.allclose(a["joints"][key], v, atol=1.0e-6)
                    for key, v in b["joints"].items()
                ),
                "pose",
            )
        worst = {}
        for i, f in enumerate(frames):
            for name, xyz in f["floor480"].items():
                if not xyz:
                    raise ValueError(name)
                v = round(xyz[1] * 1000, 2)
                if name not in worst or v < worst[name][0]:
                    worst[name] = [v, i, xyz]
        print(
            k,
            [
                (key, x[:2])
                for key, x in sorted(worst.items(), key=lambda t: t[1][0])[:8]
            ],
        )
        require(any("Draped silk" in s for s in worst), "silk")
        summary[k] = worst
        with Image.open(p.with_suffix(".jpg")) as im:
            im.thumbnail((1404, 790))
            im.save(OUT / (k + ".jpg"), quality=93)
    (OUT / "floor.json").write_text(json.dumps(summary, indent=2))
    print("elapsed", time.monotonic() - start)


if __name__ == "__main__":
    for stage in [trial, parent]:
        if not sys.argv[1:] or stage.OUT.name in sys.argv[1:]:
            main(stage)
