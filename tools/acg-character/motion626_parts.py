"""Synchronized secondary props. Allocate only the parts of the selected action."""

import numpy as np
from scipy.spatial.transform import Rotation as R
from motion623_stage import extra, require


def rigid(position, rotation=None, visible=None):
    n = len(position)
    if rotation is None:
        rotation = np.tile(np.eye(3), (n, 1, 1))
    require(
        position.shape == (n, 3)
        and rotation.shape == (n, 3, 3)
        and np.allclose(np.linalg.det(rotation), 1, atol=1e-5),
        "secondary prop",
    )
    result = dict(pose=np.c_[position, R.from_matrix(rotation).as_quat()].tolist())
    if visible is not None:
        result["show"] = visible.astype(bool).tolist()
    return result


def links(count, color):
    faces = []
    for segment in range(count):
        for side in range(8):
            a = segment * 16 + side
            b = segment * 16 + (side + 1) % 8
            faces.extend(((a, b, a + 8), (a + 8, b, b + 8)))
    return np.zeros((count * 16, 3)), np.tile(color, (count * 16, 1)), np.array(faces)


def cord(points, radius):
    require(points.ndim == 3 and points.shape[-1] == 3 and radius > 0, "cord shape")
    return dict(nodes=points.tolist(), radius=radius)


UPDATE = """
    for(const [name,part] of Object.entries(data.parts)){
      const obj=v.kit_ID_[name];
      obj.visible=!part.show||part.show[Math.floor(x+.00001)];
      if(part.pose){
        const p=part.pose[i],q=part.pose[j];
        obj.position.fromArray(p).lerp(new THREE.Vector3().fromArray(q),u);
        obj.quaternion.fromArray(p,3).slerp(new THREE.Quaternion().fromArray(q,3),u);
      }else{
        const attr=obj.geometry.attributes.position;
        const nodes=part.nodes[i].map((p,k)=>new THREE.Vector3().fromArray(p).lerp(new THREE.Vector3().fromArray(part.nodes[j][k]),u));
        if(attr.count!==16*(nodes.length-1))throw Error('link count');
        obj.frustumCulled=false;
        const d=new THREE.Vector3(),e=new THREE.Vector3(),f=new THREE.Vector3(),r=new THREE.Vector3();
        for(let k=0;k<nodes.length-1;k++){
          d.subVectors(nodes[k+1],nodes[k]).normalize();
          e.set(0,1,0);if(Math.abs(d.y)>.95)e.set(1,0,0);
          e.cross(d).normalize();f.crossVectors(d,e);
          for(let z=0;z<8;z++){
            const t=z*Math.PI/4;
            r.copy(e).multiplyScalar(part.radius*Math.cos(t)).addScaledVector(f,part.radius*Math.sin(t));
            for(let b=0;b<2;b++){
              const p=nodes[k+b];
              attr.setXYZ(16*k+8*b+z,p.x+r.x,p.y+r.y,p.z+r.z);
            }
          }
        }
        attr.needsUpdate=true;obj.geometry.computeVertexNormals();
      }
      obj.updateWorldMatrix(true,false);
    }
"""


def attach(inject, tag, extras):
    def add(k, t):
        parts = extras(k)
        require(t["held"] not in parts and not t["set"], "one owner")
        for p in parts.values():
            require(len(p.get("pose", p.get("nodes"))) == len(t["pose"]), "clock")
            require("show" not in p or len(p["show"]) == len(t["pose"]), "visibility")
        t["parts"] = parts

    inject = extra(inject, tag, add)
    anchor = "m.updateWorldMatrix(true,false);"
    require(
        inject.count(anchor) == 1
        and inject.count("[data.held,...Object.keys(data.set)]") == 1,
        "hook",
    )
    return inject.replace(
        "[data.held,...Object.keys(data.set)]", "[data.held,...Object.keys(data.parts)]"
    ).replace(anchor, anchor + UPDATE.replace("_ID_", tag))


def matrix(frames, key):
    return (
        np.array([f["objects"][key] for f in frames])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
