// Two material spans drive each narrow hanging assembly. Attached hard trim
// uses the material frame without an independent gravity or spring pass.
function hanging228(group){
 const V=THREE.Vector3,Q=THREE.Quaternion;
 const {origin,tail,length,rate,limit}=group;
 if(!(tail.joint>0&&length>tail.joint&&rate>0&&limit>0))throw Error('Invalid free fabric span');
 function node(pin){return {pin,x:new V(),last:new V(),v:new V(),start:new V(),end:new V()}}
 const root=node(true),joint=node(false),end=node(false);
 const fixed=[root],free=[joint,end];
 const links=[{a:root,b:joint,len:tail.joint,gain:1},{a:joint,b:end,len:length-tail.joint,gain:.5}];
 const first=new V(),second=new V(),axis=new V(),previous=new V(),spin=new Q(),part=new Q();
 const maxTurn=Math.atan2(limit,length);
 const maxFold=Math.atan2(limit*.36,length-tail.joint);
 const wind=new V(),before=new V(),cross=new V();
 let ready=false;
 function constrainDirection(out,v,neutral,turn,compliance){
  out.copy(v);
  if(out.lengthSq()<1e-16)out.copy(neutral);
  out.normalize();
  const cos=Math.max(-1,Math.min(1,out.dot(neutral)));
  const angle=Math.acos(cos);
  if(angle<1e-10)return;
  cross.crossVectors(neutral,out);
  if(cross.lengthSq()<1e-18){out.copy(neutral);return}
  out.copy(neutral).applyAxisAngle(cross.normalize(),Math.min(turn,angle*compliance));
 }
 function advance(direction,dt){
  root.start.copy(root.end);
  root.end.copy(origin);
  const reset=!ready||dt<0||dt>.16||root.start.distanceTo(root.end)>(dt===0?1e-6:.35)
    ||(dt===0&&previous.distanceToSquared(direction)>1e-12);
  if(reset){
   root.x.copy(origin);root.start.copy(origin);previous.copy(direction);
   joint.x.copy(origin).addScaledVector(direction,tail.joint);
   end.x.copy(origin).addScaledVector(direction,length);
   joint.v.setScalar(0);end.v.setScalar(0);
  }
  const {steps,h}=clothStep174(dt,reset?84:0);
  spin.setFromUnitVectors(previous,direction);
  const compliance=1/(1+rate*rate*h*h);
  const fold=1/(1+rate*rate*1.35*1.35*h*h);
  solveFabric({fixed,free,links,steps,h,reset,drag:4,viscous:rate*.8,
   air:(q,out)=>out.setScalar(0),
   support:t=>{axis.copy(previous).applyQuaternion(part.identity().slerp(spin,t)).normalize()},
   constrain(pass){
    if(pass!==5)return;
    before.subVectors(joint.x,root.x);
    wind.subVectors(end.x,joint.x);
    constrainDirection(first,before,axis,maxTurn,compliance);
    constrainDirection(second,wind,first,maxFold,fold);
    joint.x.copy(root.x).addScaledVector(first,tail.joint);
    end.x.copy(joint.x).addScaledVector(second,length-tail.joint);
   }
  });
  if(steps){
   group.q.setFromUnitVectors(direction,first);
   tail.q.setFromUnitVectors(first,second);
   tail.pivot.copy(origin).addScaledVector(direction,tail.joint);
   previous.copy(direction);
  }
  ready=true;
 }
 return {advance,root,joint,end};
}
