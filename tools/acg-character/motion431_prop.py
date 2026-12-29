"""Synchronous 431-only rigid mount. No old prop pads or arm corrections."""

import base64
import json
import subprocess
import numpy as np
import motion430_axe as axe
from human_deformation import read


def payload(contact):
    point = np.array(contact, dtype=float)
    if point.shape != (3,) or not np.isfinite(point).all() or point[1] <= 0:
        raise ValueError("Expected an above-ground model-space blade contact")
    _, doc, arr = read(axe.h.SRC / "amemori_sumiha.glb")
    grip = axe.solve(doc, arr)
    right = grip["Right"]
    wrist = np.eye(4)
    wrist[:3, :3] = right["rotation"]
    wrist[:3, 3] = right["wrist"]
    _, _, points, index = axe.geometry()
    _, mesh, access = read(axe.OUT / "axe.glb")
    attr = mesh["meshes"][0]["primitives"][0]["attributes"]
    if not np.array_equal(points, access(attr["POSITION"])):
        raise ValueError("WoodAxe geometry changed")

    def encode(array):
        return base64.b64encode(array.tobytes()).decode("ascii")

    return dict(
        contact=point.tolist(),
        edge=grip["edge"].tolist(),
        mount=np.linalg.inv(wrist).T.ravel().tolist(),
        position=encode(points.astype("<f4")),
        normal=encode(access(attr["NORMAL"])),
        color=encode(access(attr["COLOR_0"])[:, :3]),
        index=encode(index.astype("<u2")),
    )


HOOK = """
 const axeData431=__DATA__;
 function removeAxe431(v){
  const gear=v.chop431;
  if(!gear)return;
  for(const obj of [gear.axe,gear.target]){
   obj.parent?.remove(obj);
   obj.traverse(m=>{
    if(m.isMesh){m.geometry.dispose();m.material.dispose()}
   });
  }
  v.chop431=null;
  v.studioProp=null;
  v.studioPropId=undefined;
  v.gripClip=undefined;
  if(v===views[0])message.textContent='';
 }
 function mountAxe431(v){
  const enabled=['body','dressed'].includes(state.layer)&&prop.value!=='off';
  if(!enabled&&v.chop431)removeAxe431(v);
  // Invalidate any in-flight asset lookup for a previous clip before mounting.
  if(!v.chop431){
   clearGrip(v);
   v.studioProp?.parent?.remove(v.studioProp);
   v.studioProp=null;
   v.studioPropId=undefined;
   v.gripClip='chr_gather_chop';
   if(v===views[0])message.textContent='';
   if(!enabled)return;
   const hand=v.bones.get('RightHand');
   if(!hand)throw Error('Missing RightHand');
   const data=axeData431;
   function decode(s,Type){
    return new Type(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer);
   }
   const g=new THREE.BufferGeometry();
   for(const key of ['position','normal','color'])
    g.setAttribute(key,new THREE.BufferAttribute(decode(data[key],Float32Array),3));
   g.setIndex(new THREE.BufferAttribute(decode(data.index,Uint16Array),1));
   const axe=new THREE.Mesh(g,new THREE.MeshStandardMaterial({
    vertexColors:true,roughness:.62,metalness:.25,side:THREE.DoubleSide
   }));
   axe.name='WoodAxe';
   axe.userData.prop431=true;
   axe.userData.edge431=data.edge;
   axe.matrix.fromArray(data.mount);
   axe.matrix.decompose(axe.position,axe.quaternion,axe.scale);
   axe.matrixAutoUpdate=false;
   hand.add(axe);
   const target=new THREE.Group();
   target.name='StandingBlock431';
   const [x,y,z]=data.contact;
   const radius=.105, height=y+.235;
   target.position.set(x,0,z+radius);
   function wood(geometry,color,level){
    const mesh=new THREE.Mesh(geometry,new THREE.MeshStandardMaterial({
     color,roughness:.97,flatShading:true
    }));
    mesh.userData.prop431=true;
    mesh.position.y=level;
    target.add(mesh);
    return mesh;
   }
   // Radius is exact at the -Z vertex, so contact is on the front surface.
   wood(new THREE.CylinderGeometry(radius,radius,height,24),0x916242,height/2);
   wood(new THREE.CylinderGeometry(radius*.975,radius*.975,.004,24),0xd4a568,height+.002);
   for(const r of [.034,.067,.089]){
    const ring=wood(new THREE.RingGeometry(r-.001,r,24),0x95633e,height+.0042);
    ring.rotation.x=-Math.PI/2;
   }
   for(const y0 of [.042,.087]){
    wood(new THREE.CylinderGeometry(radius+.003,radius+.003,.018,24),0x4e4950,y0);
   }
   v.clone.add(target);
   v.chop431={axe,target};
   v.studioProp=axe;
   v.studioPropId='WoodAxe431';
  }
  if(v===views[0])message.textContent='伐木斧 · 立木';
  const {axe,target}=v.chop431;
  axe.visible=true;
  target.visible=true;
  axe.updateWorldMatrix(true,false);
  target.updateWorldMatrix(true,true);
 }
"""


def patch(s: bytes, contact: list[float]) -> bytes:
    def replace(old, new):
        nonlocal s
        if s.count(old.encode()) != 1:
            raise ValueError("430 player drift at " + old[:60])
        s = s.replace(old.encode(), new.encode())

    marker = " function clearGrip(view){"
    replace(
        marker,
        HOOK.replace("__DATA__", json.dumps(payload(contact), separators=(",", ":")))
        + marker
        + "\n  removeAxe431(view);",
    )
    old = """   if(meta?.rigRevision==='40b')apply40b(view,time,meta.rainProfile);
   if(meta?.rainProfile){mountProp(view);poseProp(view,time);contactDigits(view,time)}"""
    replace(
        old,
        """   if(meta?.rainProfile==='amemori_sumiha'&&view.clip?.name==='chr_gather_chop'){
    mountAxe431(view);
   }else{
    if(view.chop431)removeAxe431(view);
"""
        + old
        + "\n   }",
    )
    replace(
        "function style416(m){",
        "function style416(m){\n if(m.userData?.prop431)return;",
    )
    replace(
        "          if (view.studioProp) {",
        "          if (m.userData?.prop431) return;\n          if (view.studioProp) {",
    )
    return s


if __name__ == "__main__":
    source = (axe.h.SRC.parent / "motion430/studio.js").read_bytes()
    trial = patch(source, [0.05, 1.1, 0.7])
    subprocess.run(["node", "--check", "-"], input=trial, check=True)
    hook = trial.split(b" const axeData431=", 1)[1].split(
        b" function clearGrip(view){", 1
    )[0]
    js = (
        """
 const THREE=require('./vendor/three.min.js');
 const root=new THREE.Group(),hand=new THREE.Bone();
 root.add(hand);
 const v={bones:new Map([['RightHand',hand]]),clone:root},views=[v];
 const prop={value:'auto'},message={},state={layer:'dressed'};
 function clearGrip(v){removeAxe431(v)}
 const axeData431="""
        + hook.decode()
        + """
 root.position.set(1,2,3);
 root.rotation.y=.61;
 const grip=new THREE.Matrix4().fromArray(axeData431.mount).invert();
 hand.matrixAutoUpdate=false;
 for(let i=0;i<33;i++){
  const sample=new THREE.Matrix4().makeRotationX(i*.08).setPosition(.1,i*.03,.2);
  hand.matrix.multiplyMatrices(sample,grip);
  hand.matrixWorldNeedsUpdate=true;
  mountAxe431(v);
  const expected=root.matrixWorld.clone().multiply(sample);
  if(v.studioProp.matrixWorld.elements.some((t,k)=>Math.abs(t-expected.elements[k])>1e-10))throw Error('Drift');
  if(root.children.length!==2||hand.children.length!==1)throw Error('Duplicate');
 }
 prop.value='off';mountAxe431(v);
 if(root.children.length!==1||hand.children.length)throw Error('Leaked prop');
 prop.value='auto';mountAxe431(v);
 removeAxe431(v);
 if(root.children.length!==1||hand.children.length)throw Error('Leaked remount');
 console.log('Rigid mount passed 33 frames, prop off and remount');
"""
    )
    subprocess.run(["node", "-"], input=js.encode(), check=True)
