"""Maintain a rigid two-handed grasp across same-weapon, nonattack blends."""

from motion807_stage import once

GRIP = """
function joint814(v,side){
 const [a,b,c]=['UpperArm','LowerArm','Hand'].map(k=>v.bones.get(side+k));
 const pos=o=>o.getWorldPosition(new THREE.Vector3());
 const s=pos(a),e=pos(b),w=pos(c),target=w.clone();
 return {a,b,c,s,e,w,target,A:s.distanceTo(e),B:e.distanceTo(w),
  turn:c.getWorldQuaternion(new THREE.Quaternion())};
}
function aim814(bone,origin,child,target){
 const from=child.getWorldPosition(new THREE.Vector3()).sub(origin).normalize();
 const to=target.clone().sub(origin).normalize();
 const q=new THREE.Quaternion().setFromUnitVectors(from,to).multiply(bone.getWorldQuaternion(new THREE.Quaternion()));
 bone.quaternion.copy(bone.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(q));
 bone.updateWorldMatrix(false,false);
}
function grasp814(v,mix){
 if(!mix.socket814)return;
 const main=joint814(v,mix.hand.name==='LeftHand'?'Left':'Right');
 const other=joint814(v,main.c.name==='LeftHand'?'Right':'Left');
 const world=main.c.matrixWorld.clone().multiply(mix.socket814);
 world.decompose(other.target,other.turn,new THREE.Vector3());
 // Translate the whole frame only when the supporting hand would be out of reach.
 // Keep the bend plane from the blended action, including on lateral rolls.
 const arms=[other,main];
 for(let i=0;i<12;i++){
  let moved=false;
  for(const {s,A,B,target} of arms){
   const ray=target.clone().sub(s),len=ray.length();
   const correction=THREE.MathUtils.clamp(len,Math.abs(A-B)+1e-6,A+B-1e-6)-len;
   if(Math.abs(correction)<1e-8)continue;
   for(const arm of arms)arm.target.addScaledVector(ray,correction/Math.max(1e-9,len));
   moved=true;
  }
  if(!moved)break;
 }
 const stored=v.legs813??=[];
 for(const {a,b,c,s,e,w,A,B,target,turn} of arms){
  if(w.distanceToSquared(target)<1e-18&&c.getWorldQuaternion(new THREE.Quaternion()).angleTo(turn)<1e-7)continue;
  for(const bone of [a,b,c])stored.push([bone,bone.quaternion.clone()]);
  const dir=target.clone().sub(s),l=dir.length();
  dir.normalize();
  const along=(A*A-B*B+l*l)/(2*Math.max(l,1e-9));
  const pole=e.clone().sub(s).applyQuaternion(new THREE.Quaternion().setFromUnitVectors(w.clone().sub(s).normalize(),dir));
  pole.addScaledVector(dir,-pole.dot(dir)).normalize();
  const elbow=s.clone().addScaledVector(dir,along).addScaledVector(pole,Math.sqrt(Math.max(0,A*A-along*along)));
  aim814(a,s,b,elbow);
  aim814(b,elbow,c,target);
  c.quaternion.copy(b.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(turn));
  c.updateWorldMatrix(false,true);
 }
}
"""


def transition(js):
    assert js.count("_(idle|crouch)(?:_short)?$") == 2
    js = js.replace("_(idle|crouch)(?:_short)?$", "_(idle|watch|crouch)(?:_short)?$")
    js = once(
        js,
        "function sequenceSample804(v,t){",
        GRIP + "\nfunction sequenceSample804(v,t){",
    )
    js = once(
        js,
        "  mix.from812=old.time;",
        """  mix.from812=old.time;
  const before=window.armed803?.menu[prev.name],after=window.armed803?.menu[next.name];
  mix.ready814=before?.adventure&&before.mode==='idle';
  if(hand&&before?.stem&&before.stem===after?.stem&&
     (after.family==='heavy'||[446,609,619].includes(after.camera))&&
     !prev.name.startsWith('chr_atk_')&&!next.name.startsWith('chr_atk_')){
    mix.support814=v.bones.get(hand.name==='LeftHand'?'RightHand':'LeftHand');
  }""",
    )
    js = once(
        js,
        "   mix.authored.copy(mix.hand.matrixWorld).invert();",
        """   mix.authored.copy(mix.hand.matrixWorld).invert();
   if(mix.support814){
    mix.support814.updateWorldMatrix(true,false);
    mix.socket814=mix.authored.clone().multiply(mix.support814.matrixWorld);
   }""",
    )
    js = once(
        js,
        " if(mix.stride){\n  const step=",
        """ if(mix.ready814){
  // An idle keeps breathing during release. Let its velocity fade with its weight.
  mix.old.time=(mix.from812+local)%oldClip.duration;
 }
 if(mix.stride){
  const step=""",
    )
    js = once(js, " plant813(v,mix,u);", " plant813(v,mix,u);\n grasp814(v,mix);")
    return js
