"""Phase-dependent braking for equipped travel into a matching idle or crouch."""
from motion807_stage import once

SCRIPT = r"""
function leg813(v,side){
 const hip=v.bones.get("Hips"), upper=v.bones.get(side+"UpperLeg");
 const lower=v.bones.get(side+"LowerLeg"), foot=v.bones.get(side+"Foot");
 if(upper.parent!==hip||lower.parent!==upper||foot.parent!==lower)throw Error("Unexpected braking rig");
 // All coordinates live in the hip parent's space, independent of the camera and actor transform.
 const thigh=hip.quaternion.clone().multiply(upper.quaternion);
 const shin=thigh.clone().multiply(lower.quaternion);
 const socket=upper.position.clone().applyQuaternion(hip.quaternion).add(hip.position);
 const knee=lower.position.clone().applyQuaternion(thigh).add(socket);
 const point=foot.position.clone().applyQuaternion(shin).add(knee);
 const facing=shin.clone().multiply(foot.quaternion);
 return {hip,upper,lower,foot,thigh,shin,socket,knee,point,facing};
}
function brake813(v,mix,prev,next){
 const menu=window.armed803?.menu,from=menu?.[prev.name],to=menu?.[next.name];
 if(!from?.adventure||from.stem!==to?.stem||!to.adventure||from.family==='unarmed'||
    !['walk','run'].includes(from.mode)||!['idle','crouch'].includes(to.mode))return;
 mix.stop813={};
}
function target813(v,mix){
 const stop=mix.stop813;
 stop.legs=['Left','Right'].map(side=>{
  const {point:target,facing}=leg813(v,side);
  return {side,target,facing};
 });
}
function restore813(v){
 if(!v.legs813)return;
 for(const [bone,rotation] of v.legs813)bone.quaternion.copy(rotation);
 delete v.legs813;
}
function plant813(v,mix,u){
 const stop=mix.stop813;
 if(!stop)return;
 const legs=stop.legs;
 if(!stop.ready){
  for(const leg of legs){
   const first=leg813(v,leg.side);
   leg.start=first.point;leg.initial=first.facing;
   leg.distance=Math.hypot(leg.start.x-leg.target.x,leg.start.z-leg.target.z);
   // A foot in swing lands first. At double support keep the foot nearer
   // to its final contact and release the other one from the belt.
   leg.load=leg.start.y-leg.target.y+.088*leg.distance+.2*Math.max(0,-leg.start.z-.22)*THREE.MathUtils.clamp((first.socket.y-.80)/.02,0,1);
   leg.bend=first.knee.clone().sub(first.socket).angleTo(first.point.clone().sub(first.knee));
  }
  if(legs[0].load<legs[1].load)legs.reverse();
  const length=Math.max(legs[0].distance,legs[1].distance);
  mix.span+=Math.round(7*blend812(THREE.MathUtils.clamp((length-.10)/.34,0,1)))/30;
  stop.ready=true;
 }
 if(u<=1e-8)return;
 const ease=(a,b)=>blend812(THREE.MathUtils.clamp((u-a)/(b-a),0,1));
 const stored=v.legs813=[];
 for(let i=0;i<2;i++){
  const {side,start,initial,target,facing,distance,bend}=legs[i];
  const {hip,upper,lower,foot,thigh,shin,socket,knee,point}=leg813(v,side);
  for(const node of [upper,lower,foot])stored.push([node,node.quaternion.clone()]);
  const a=i===0?0:.5,b=i===0?.5:1;
  const progress=THREE.MathUtils.clamp((u-a)/(b-a),0,1);
  const slide=progress*progress*(3-2*progress);
  const transfer=.32*blend812(progress)+.68*slide;
  const goal=start.clone().lerp(target,transfer);
  const air=Math.max(0,start.y-target.y);
  const clear=THREE.MathUtils.clamp((distance-.035)*.22,0,.050);
  const phase=transfer;
  goal.y=start.y+(target.y-start.y)*(i===0?ease(0,.50):ease(0,.34));
  goal.y+=Math.max(0,clear-air)*4*phase*(1-phase);
  const level=initial.clone().slerp(facing,i===0?ease(0,.52):ease(0,.42));
  // Limit reach on the horizontal plane so the sole stays above the ground.
  const ray=goal.sub(socket);
  const A=lower.position.length(),B=foot.position.length();
  const frames=u*mix.span*30;
  const radius=Math.max(A+B-.004,point.distanceTo(socket));
  const min=Math.sqrt(A*A+B*B+2*A*B*Math.cos(Math.min(Math.PI,bend+frames*.39)));
  const planar=Math.hypot(ray.x,ray.z);
  const limit=Math.sqrt(Math.max(0,radius*radius-ray.y*ray.y));
  if(planar>limit){ray.x*=limit/planar;ray.z*=limit/planar}
  if(!i&&ray.length()<min){
   const height=Math.sqrt(Math.max(0,min*min-planar*planar));
   ray.y=Math.max(-height,target.y-socket.y,ray.y-.011);
  }
  const d=ray.length(),axis=ray.clone().normalize(),old=point.clone().sub(socket);
  const turn=new THREE.Quaternion().setFromUnitVectors(old.clone().normalize(),axis);
  const arm=knee.sub(socket),pole=arm.clone().applyQuaternion(turn);
  pole.addScaledVector(axis,-pole.dot(axis)).normalize();
  const along=(A*A-B*B+d*d)/(2*d);
  const bent=pole.multiplyScalar(Math.sqrt(Math.max(0,A*A-along*along))).addScaledVector(axis,along);
  const align=(prev,next)=>new THREE.Quaternion().setFromUnitVectors(prev.clone().normalize(),next.clone().normalize());
  const up=align(arm,bent).multiply(thigh);
  const down=align(old.sub(arm),ray.sub(bent)).multiply(shin);
  upper.quaternion.copy(hip.quaternion).invert().multiply(up);
  lower.quaternion.copy(up).invert().multiply(down);
  foot.quaternion.copy(down).invert().multiply(level);
 }
}
"""

def stop(js):
    js=once(js,"function sequenceSample804(v,t){",SCRIPT+"\nfunction sequenceSample804(v,t){\n restore813(v);")
    js=once(js,"  origin808(v,prev,next,mix);","  origin808(v,prev,next,mix);\n  brake813(v,mix,prev,next);")
    js=once(js," if(mix.hand){\n  mix.old.setEffectiveWeight(0);"," if(mix.hand||(mix.stop813&&!mix.stop813.legs)){\n  mix.old.setEffectiveWeight(0);")
    js=once(js,"  mix.hand.updateWorldMatrix(true,false);\n  mix.authored.copy(mix.hand.matrixWorld).invert();","""  if(mix.stop813&&!mix.stop813.legs)target813(v,mix);
  if(mix.hand){
   mix.hand.updateWorldMatrix(true,false);
   mix.authored.copy(mix.hand.matrixWorld).invert();
  }""")
    return once(js," v.mixer.update(0);\n}\n\nfunction sequenceProp804(v){"," v.mixer.update(0);\n plant813(v,mix,u);\n}\n\nfunction sequenceProp804(v){")
