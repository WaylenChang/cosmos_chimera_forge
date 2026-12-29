"""Check all four draped silk parts through the three equipped spear takes."""

import json
import shutil
import base64
import numpy as np
import motion518_stage as combined
import motion516_stage as pole
from motion429_preview import capture
from motion429_rig import require
from motion430_axe import tool_hits

OUT = combined.OUT.with_name("motion521")
READ = """
 const silk={},space=kit.spear.matrixWorld.clone().invert(),point=new THREE.Vector3();
 function bytes521(a){
  let s='';const q=new Uint8Array(a.buffer);
  for(let start=0;start<q.length;start+=16384)s+=String.fromCharCode(...q.subarray(start,start+16384));
  return btoa(s)
 }
 v.clone.traverseVisible(m=>{
  if(!m.isMesh)return;
  const name=m.userData.name||m.name;
  if(!name.startsWith('Draped silk'))return;
  const pos=m.geometry.attributes.position,ix=m.geometry.index.array;
  if(pos.count!==4674||!ix)throw Error('silk topology');
  const mat=space.clone().multiply(m.matrixWorld);
  const skin=m.isSkinnedMesh&&m.material.skinning!==false;
  if(skin)m.skeleton.update();
  const xyz=new Float32Array(pos.count*3);
  for(let p=0;p<pos.count;p++){
    point.fromBufferAttribute(pos,p);
    if(skin)m.boneTransform(p,point);
    point.applyMatrix4(mat).toArray(xyz,p*3)
  }
  silk[name]=[bytes521(xyz),j?null:bytes521(Uint32Array.from(ix))];
 });
 frames.push({silk,objects,
"""


def view(js):
    return pole.camera(js).replace("frames.push({objects,", READ)


def decode(s, t):
    return np.frombuffer(base64.b64decode(s, validate=True), t).reshape(-1, 3)


def main():
    OUT.mkdir(exist_ok=True)
    shutil.copyfile(pole.OUT / "trial.json", OUT / "trial.json")
    points, _, idx = pole.spear.geometry()
    low, high = points.min(0), points.max(0)
    summary = {}
    for k in pole.LABELS:
        f = OUT / "views" / (k + ".json")
        if not f.exists():
            capture(
                k,
                root=OUT,
                stage=combined.STAGE,
                manifest=combined.META,
                transform=view,
            )
        ref = json.loads((pole.OUT / "views" / f.name).read_bytes())["frames"]
        frames = json.loads(f.read_bytes())["frames"]
        topology = {n: decode(data[1], "<u4") for n, data in frames[0]["silk"].items()}
        require(len(topology) == 4, "pieces")
        result = {n: {} for n in topology}
        for i, (a, b) in enumerate(zip(frames, ref, strict=True)):
            require(
                a["silk"].keys() == topology.keys()
                and np.allclose(
                    a["objects"]["spear"], b["objects"]["spear"], atol=1e-6
                ),
                "mount",
            )
            for n, data in a["silk"].items():
                p = decode(data[0], "<f4").astype(float)
                faces = topology[n]
                tri = p[faces]
                keep = ((tri.min(1) <= high) & (tri.max(1) >= low)).all(1)
                if not keep.any():
                    continue
                count = tool_hits(
                    p * 1000, faces[keep], np.flatnonzero(keep), points, idx
                )
                if count:
                    y = tri[list(count), :, 1]
                    result[n][i] = dict(
                        pairs=sum(count.values()), lo=float(y.min()), hi=float(y.max())
                    )
        summary[k] = dict(frames=len(frames), silk=result)
        print(k, {n: len(x) for n, x in result.items()}, flush=True)
        (OUT / "summary.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
