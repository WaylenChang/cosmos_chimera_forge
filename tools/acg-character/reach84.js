// Correct the reach in model space. Keep the elbow angle and wrist orientation.
function separateReach(v,save){
 const V=THREE.Vector3,Q=THREE.Quaternion,skin=v.knees.mesh.skeleton;
 const pos=b=>new V().setFromMatrixPosition(b.matrixWorld);
 const rotation=b=>b.getWorldQuaternion(new Q());
 const mapped=(name,x,y,z)=>{
  const b=v.bones.get(name);
  return new V(x,y,z).applyMatrix4(skin.boneInverses[skin.bones.indexOf(b)]).applyMatrix4(b.matrixWorld);
 };
 const balls=[],arms=[];
 function bead(name,x,y,z,r,type){
  balls.push({p:mapped(name,x,y,z),r,type});
 }
 for(const [name,y,z,r] of [['Head',1.55,0,.118],['Head',1.47,.015,.091],['Neck',1.39,0,.061],
  ['UpperChest',1.31,0,.086],['Chest',1.21,.008,.095],['Spine',1.1,0,.082],
  ['Hips',.991,0,.082],['Hips',.89,-.01,.091],['Hips',.824,-.01,.081]]){
  for(const x of (y>1.35?[0]:[-.042,0,.042]))bead(name,x,y,z,r,'core');
 }
 const front=mapped('UpperChest',0,1.31,.1).sub(mapped('UpperChest',0,1.31,0)).normalize();
 for(const x of [-.064,0,.064])bead('UpperChest',x,1.322,.017,.076,'collar');
 for(const x of [-.078,.078])bead('Chest',x,1.221,.049,.062,'chest');
 for(const [side,sign] of [['Left',1],['Right',-1]]){
  const bone=n=>v.bones.get(side+n);
  for(let i=0;i<=6;i++)bead(side+'UpperLeg',sign*.079,.821-i*.053,0,.084-i*.0055,'leg');
  for(let i=0;i<=6;i++)bead(side+'LowerLeg',sign*.088,.49-i*.055,-.012,.057-i*.002,'leg');
  const a=bone('UpperArm'),b=bone('LowerArm'),c=bone('Hand'),origin=pos(a),elbow=pos(b),wrist=pos(c),palm=mapped(side+'Hand',sign*.548,1.32,.004);
  const probes=[];
  for(let j=1;j<=5;j++){
   probes.push({p:origin.clone().lerp(elbow,j/5),r:.042-.002*j,type:'upper'});
   probes.push({p:elbow.clone().lerp(wrist,j/5),r:.033-.002*j,type:'lower'});
  }
  probes.push({p:palm,r:.038,type:'hand'});
  for(const digit of ['Thumb','Index','Middle','Ring','Little']){
   const mid=pos(bone(digit+'Intermediate')),tip=pos(bone(digit+'Distal'));
   probes.push({p:pos(bone(digit+'Proximal')),r:.015,type:'hand'},
    {p:mid,r:.012,type:'hand'},{p:tip,r:.011,type:'hand'},
    {p:tip.clone().lerp(mid,-1.08),r:.010,type:'hand'});
  }
  arms.push({a,b,c,origin,wrist,palm,probes,turn:new Q(),hand:rotation(c)});
 }
 const diff=new V(),axis=new V(),bias=new V(),q=new Q();
 for(let pass=0;pass<16;pass++){
  let changed=false;
  for(const arm of arms){
   const other=arms[0]===arm?arms[1]:arms[0];
   const {origin,wrist,probes}=arm;
   const correction=new V();let weight=0;
   for(const {p,r,type} of probes){
    const hand=type==='hand';
    const lever=(hand?wrist:p).clone().sub(origin);
    function push(o,paired){
     const dist2=p.distanceToSquared(o.p),limit=r+o.r+(paired?.009:.004);
     if(dist2>=limit*limit)return;
     const dist=Math.sqrt(dist2);
     diff.subVectors(p,o.p);
     if(o.type==='collar'||o.type==='core'||o.type==='chest'){
      const z=diff.dot(front);
      if(z>-.025)diff.addScaledVector(front,.065*THREE.MathUtils.smoothstep(z,-.025,.01));
     }
     if(paired){
      bias.subVectors(arm.palm,other.palm).normalize();
      diff.addScaledVector(bias,.028);
     }
     diff.normalize();
     axis.crossVectors(lever,diff);
     const amount=limit-dist;
     correction.addScaledVector(axis,amount*amount*(paired?.64:1)/Math.max(.016,lever.lengthSq()));
     weight+=amount;
    }
    for(const o of balls)if(type!=='upper'||o.type==='leg'||(o.type==='chest'&&lever.lengthSq()>.011))push(o,false);
    if(hand)for(const o of other.probes)push(o,true);
   }
   if(!weight)continue;
   correction.multiplyScalar(.88/weight);
   const angle=Math.min(.09,correction.length());
   if(angle<.0001)continue;
   q.setFromAxisAngle(correction.normalize(),angle);
   if(q.clone().multiply(arm.turn).angleTo(new Q())>.46)continue;
   arm.turn.premultiply(q);changed=true;
   for(const probe of probes){
    if(probe.type==='hand')continue;
    probe.p.sub(origin).applyQuaternion(q).add(origin);
   }
   bias.copy(wrist).sub(origin).applyQuaternion(q).add(origin).sub(wrist);
   wrist.add(bias);
   for(const probe of probes)if(probe.type==='hand')probe.p.add(bias);
  }
  if(!changed)break;
 }
 for(const {a,c,hand,turn} of arms){
  if(turn.w===1)continue;
  save(a);save(c);
  a.quaternion.copy(rotation(a.parent).invert().multiply(turn).multiply(rotation(a))).normalize();
  a.updateMatrixWorld(true);
  c.quaternion.copy(rotation(c.parent).invert().multiply(hand)).normalize();
  c.updateMatrixWorld(true);
 }
}
