const V=THREE.Vector3,Q=THREE.Quaternion,rad=Math.PI/180;
const ease=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};
const bell=(x,m,r)=>ease(1-Math.abs(x-m)/r);
const wp=b=>new V().setFromMatrixPosition(b.matrixWorld);
const wq=b=>new Q().setFromRotationMatrix(new THREE.Matrix4().extractRotation(b.matrixWorld)).normalize();
const angles=(x,y,z)=>new Q().setFromEuler(new THREE.Euler(x*rad,y*rad,z*rad,'YXZ'));
const vec=(x,y,z)=>new V(x,y,z);
const stance={
 idle_neutral:[],tired_daze:['relaxed','relaxed'],victory_jump:['raise','raise'],
 defeat_facepalm:['facepalm'],confident_peace:['peace','akimbo'],smug_scorn:['akimbo','akimbo'],
 disapprove_cross_arms:['cross_arm','cross_arm'],angry_akimbo:['akimbo','akimbo'],
 shocked_recoil:['startle','startle'],thinking_chin:['chin_think','cradle'],
 cheer_pump:['fist_cheer','fist_cheer'],quiet_sob:['clutch','clutch'],bawling_wipe:['wipe','clutch'],
 stifled_giggle:['cover','akimbo'],belly_laugh:['belly','belly'],greedy_hungry:['offer','offer'],
 shy_blush:['poke','poke'],alert_ready:['guard','guard'],relieved_sigh:['relaxed','relaxed'],
 awestruck_sparkle:['heart_half','heart_half'],none:[]
};

// Distances in metres from the upper chest, in the actor's local frame.
// Direction along the fingers and palm normal are separate controls.
function target(id,s,t,a){
 const wave=Math.sin(6*t),sway=Math.sin(2.4*t),beat=Math.sin(6.4*t);
 const hand=(x,y,z,dx,dy,dz,gesture,px=0,py=0,pz=1,pole=1)=>
  ({pos:vec(s*x,y,z),axis:vec(s*dx,dy,dz),palm:vec(s*px,py,pz),gesture,pole});
 switch(id){
  case 'relaxed':return hand(.232,-.249,.04,.2,-1,.13,'relaxed',-1,0,.12);
  case 'wave':case 'greet_wave':{
   const w=id==='wave'?wave:Math.sin(6.8*Math.PI*(a.u-.18));
   return hand(.255+.046*w,.134,.165,.47*w,1,.1,'wave');
  }
  case 'goodbye_wave':{
   const w=Math.sin((a.u-.2)*Math.PI*3.2);
   return hand(.278+.102*w,.363-.046*w,.102,.28+.72*w,1,.06,'wave');
  }
  case 'akimbo':return hand(.142,-.182,.048,-.6,-.81,.12,'akimbo_wrap',-1,.62,-.18,2.3);
  case 'peace':return hand(.154+.009*sway,.177,.186,.16+.12*sway,1,0,'peace');
  case 'fist_cheer':return hand(.17,.15+.055*beat*s,.19,.05,1,0,'back_fist',-.4,0,-1);
  case 'raise':return hand(.294,.35+.04*wave,.084,.4,1,.2,'back_fist',0,0,-1);
  case 'chin_think':return hand(.024,.129,.146,-.31,.92,-.16,'chin_think',-.2,-.1,-1);
  case 'cradle':return hand(.035,-.033,.207,-1,.1,-.2,'elbow_cradle',.16,1,-.2);
  case 'facepalm':return hand(.047,.208,.193,-.28,.96,-.21,'back_open',0,-.2,-1);
  case 'cross_arm':return hand(.004,s<0?-.04:.021,s<0?.18:.148,-1,.24,-.24,'cross_grip',-.3,-.4,-1);
  case 'heart_half':return hand(.101,.011+.006*Math.sin(t*5),.201,-.64,1,0,'heart');
  case 'startle':return hand(.198,.083,.206,.32,1,0,'wave');
  case 'clutch':return hand(.069,.029+.006*wave,.163,-.54,1,.05,'back_fist',-.25,0,-1);
  case 'wipe':return hand(.081+.019*Math.sin(t*7.2),.208,.194,-.62,1,-.1,'back_fist',-.5,0,-1);
  case 'cover':return hand(.042,.133+.006*Math.sin(13.5*t),.184,-.45,1,-.08,'back_open',0,0,-1);
  case 'belly':return hand(.108,-.113+.006*wave,.175,-1,-.23,0,'cup',-.3,.24,-1);
  case 'offer':return hand(.085,.013+.012*wave,.211,-.18,.57,.96,'greedy_palm',-.22,1,-.3);
  case 'poke':return hand(.146+.004*sway,-.047,.154,-1,0,.025,'shy_poke',0,0,-1);
  case 'guard':return hand(.117,s<0?.129:.087,s<0?.206:.266,-.24,1,.08,'fist',-.5,0,-1);
  case 'bow_thanks':return hand(.071,s<0 ? .157:.139,s<0 ? .252:.196,-.85,-.52,.06,'back_open',0,0,-1);
  case 'thumbs_up':return hand(.18,.053,.31,.08,.12,1,'thumbs_up_fwd',-1,0,.05);
  case 'thumbs_down':return hand(.22,.029,.24,-.23,-.15,.92,'thumbs_down',1,0,.24,1.45);
  case 'finger_gun':return hand(.152,.075+.008*beat,.328,0,.12,1,'finger_gun',-1,0,.1);
  case 'point_up':return hand(.259,.24,.175,.09,1,0,'point');
  case 'point_down':return hand(.22,-.164,.222,.07,-1,.12,'point_down_back',0,0,-1);
  case 'point_front':case 'point_forward':return hand(.136,.088,.365,0,0,1,'point_front',-.82,-.3,0);
  case 'point_left':case 'point_right':case 'point_side':return hand(.496,.089,.059,1,.01,.08,'point_side',0,0,1);
  case 'point_back':return hand(.272,.177,.085,-.32,.59,.83,'thumb_back',-1,0,.1);
  case 'rps_rock':case 'rps_scissors':case 'rps_paper':{
   const u=a.id===id?a.u:.65,reach=ease((u-.44)/.1),pump=Math.sin((u-.14)*Math.PI*4/.3);
   return hand(.195,-.013+.057*pump*(1-reach)-.037*reach,.16+.161*reach,
    .14,1-reach*1.82,.64+reach*.29,reach>.55?id:'fist',-.16,-1,-.3);
  }
  default:throw Error('Unknown hand layer '+id);
 }
}

function fingers(gesture){
 switch(gesture){
  case 'relaxed':return [.32,.2,.26,.32,.41];
  case 'wave':return [.02,0,0,0,0];
  case 'peace':case 'rps_scissors':return [.83,0,0,1,1];
  case 'point':case 'point_down_back':case 'point_side':case 'point_front':case 'shy_poke':return [.72,0,.96,1,1];
  case 'finger_gun':return [0,0,.93,.97,1];
  case 'thumbs_up_fwd':case 'thumbs_down':case 'thumb_back':return [0,1,1,1,1];
  case 'heart':return [.11,.46,.55,.62,.72];
  case 'chin_think':return [.12,.29,.82,.95,1];
  case 'greedy_palm':return [.22,.42,.44,.53,.64];
  case 'cross_grip':case 'hip_grip':case 'cup':case 'elbow_cradle':return [.3,.25,.35,.43,.46];
  case 'akimbo':case 'akimbo_wrap':case 'back_open':case 'rps_paper':return [.16,.06,.08,.1,.16];
  case 'fist':case 'back_fist':case 'fist_eye':case 'rps_rock':return [.83,.97,1,1,1];
  default:throw Error('Unknown gesture '+gesture);
 }
}

// Interpolate rotations on the sphere. Straight interpolation between an
// upward and a downward pointing finger can collapse the wrist frame.
function orientation(move){
 const y=move.axis.normalize(),z=move.palm.negate().normalize(),x=y.clone().cross(z).normalize();
 z.crossVectors(x,y).normalize();
 return new Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,y,z));
}
function pose(v,time,a,save){
 const b=n=>v.bones.get(n), t=Math.max(0,time-settings.since),p=settings.pose;
 const changed=new Set();
 const remember=bone=>{save(bone);changed.add(bone)};
 const world=(bone,q,weight=1)=>{
  remember(bone);bone.quaternion.slerp(wq(bone.parent).invert().multiply(q),weight).normalize();
  bone.updateMatrixWorld(true);
 };
 function point(bone,tip,goal){
  const pos=wp(bone);
  const offset=new Q().setFromUnitVectors(wp(tip).sub(pos).normalize(),goal.clone().sub(pos).normalize());
  world(bone,offset.multiply(wq(bone)));
 }
 function reach(upper,lower,end,dst,pole){
  const start=wp(upper),line=dst.clone().sub(start),len=line.length();
  const l1=start.distanceTo(wp(lower)),l2=wp(lower).distanceTo(wp(end));
  const d=Math.max(Math.abs(l1-l2)+.001,Math.min(l1+l2-.0006,len));
  line.normalize();
  const along=(d*d+l1*l1-l2*l2)/(2*d);
  pole.addScaledVector(line,-pole.dot(line)).normalize();
  const bend=start.clone().addScaledVector(line,along).addScaledVector(pole,Math.sqrt(Math.max(0,l1*l1-along*along)));
  point(upper,lower,bend);point(lower,end,start.addScaledVector(line,d));
 }
 const sgn=settings.dominant==='R'?1:-1;
 const sin=Math.sin, swing=sin(t*2.4),pump=sin(t*6.4), gig=sin(t*13.5);
 const [,period,amp]=library.breaths[settings.breath];
 const breath=p==='none'?0:sin(t*2*Math.PI/period)*amp;
 const follow=settings.gaze==='full';
 let lean=0,tilt=0,pitch=0,turn=0,roll=0,drop=0,jump=0,step=0;
 switch(p){
  case 'tired_daze':lean=12+2*sin(t*1.25);pitch=14;roll=9+4*sin(t*.8);drop=.025;break;
  case 'victory_jump':{
   const u=(t%1.65)/1.65,k=(u-.26)/.36;
   jump=.19*Math.max(0,4*k*(1-k));
   drop=.069*bell(u,.17,.09)+.043*bell(u,.704,.084);
   pitch=-10*jump/.19;lean=drop*135;break;
  }
  case 'defeat_facepalm':lean=9;pitch=7;roll=6+2*swing;break;
  case 'confident_peace':tilt=-5-swing;roll=-9-2*swing;turn=-8;pitch=-6;break;
  case 'smug_scorn':lean=-8;roll=5+2*swing;pitch=-4;break;
  case 'disapprove_cross_arms':tilt=3;roll=3+2.5*swing;break;
  case 'angry_akimbo':lean=9;pitch=6;roll=-3-2*pump;step=.135;drop=.025+.009*Math.abs(pump);break;
  case 'shocked_recoil':lean=-13;pitch=-7;step=-.17;roll=sin(42*t)*(t<1.3?1:.35);drop=.026;break;
  case 'thinking_chin':roll=-9-2*sin(1.4*t);turn=14;pitch=-9;break;
  case 'cheer_pump':tilt=-3*pump;pitch=-6;roll=-5*pump;drop=.027*(1-pump);break;
  case 'quiet_sob':lean=10;pitch=18+5*Math.max(0,sin(t*3))**6;roll=7;drop=.035;break;
  case 'bawling_wipe':lean=7+3*sin(t*7.2);pitch=7;roll=7+3*swing;break;
  case 'stifled_giggle':lean=4+gig*1.5;tilt=-3;turn=-8;pitch=4;roll=-9;break;
  case 'belly_laugh':lean=7+14*sin(4.9*t);pitch=-14+6*sin(9.8*t);roll=7*swing;drop=.022+.015* Math.abs(swing);break;
  case 'greedy_hungry':lean=11;roll=-4*sin(7*t);break;
  case 'shy_blush':turn=-18;pitch=14;roll=-11-2*swing;tilt=-3*swing;drop=.017;break;
  case 'alert_ready':lean=9;pitch=-3;turn=12;drop=.068+.007*swing;step=.18;break;
  case 'relieved_sigh':lean=4-4*sin(t*1.85);pitch=2-5*sin(t*1.85);roll=-4;break;
  case 'awestruck_sparkle':pitch=-6;roll=-6-3*sin(5*t);jump=.03*Math.max(0,sin(5*t))**2;break;
 }
 const {id,u,weight:w}=a;
 if(id==='nod_yes')pitch+=(13-18*Math.cos(4*Math.PI*u))*w;
 if(id==='shake_no'){turn+=36*w*sin(4*Math.PI*u);roll+=7*w*sin(4*Math.PI*u)}
 if(id==='look_around')turn+=49*w*sin(2*Math.PI*u);
 if(id==='bow_thanks'){lean+=(45-lean)*w;pitch+=13*w;drop+=.012*w}
 if(id==='point_left'||id==='point_right')turn+=(id==='point_left'?-23:23)*w*sgn;
 if(id==='point_down'||id==='point_up')pitch+=(id==='point_down'?16:-12)*w;
 if(id==='point_back')turn-=24*w;
 if(id==='greet_wave'||id==='goodbye_wave')roll+=(id==='greet_wave'?8:-10)*w;
 if(follow){turn+=tracking.x*18*sgn;pitch-=tracking.y*12}
 const hips=b('Hips'),chest=b('UpperChest');
 const sides=[['Right',-1],['Left',1]];
 const feet=sides.map(([side])=>[wp(b(side+'Foot')),wq(b(side+'Foot'))]);
 remember(hips);hips.position.y+=jump-drop;
 hips.position.z+=step*.32;
 hips.updateMatrixWorld(true);
 const rotate=(bone,x,y,z)=>{
  remember(bone);bone.quaternion.multiply(angles(x,y,z));bone.updateMatrixWorld(true);
 };
 for(const [i,[side,s]] of sides.entries()){
  const [foot,q]=feet[i];
  const lead=s*sgn===(step<0?1:-1);
  const lift=lead&&step ? .049*bell(t,.19,.19):0;
  foot.y+=jump*(1.13+.1*s)+lift;
  foot.z+=lead?step*ease(t/.38):0;
  foot.z-=jump*.43;
  reach(b(side+'UpperLeg'),b(side+'LowerLeg'),b(side+'Foot'),foot,vec(s*.17,0,1));
  world(b(side+'Foot'),angles(jump*86,p==='shy_blush'?-s*24:0,0).multiply(q));
 }
 for(const [name,factor] of [['Spine',.51],['Chest',.31],['UpperChest',.18]]){
  rotate(b(name),(lean+breath*.95)*factor,follow?tracking.x*6*factor:0,tilt*factor*sgn);
 }
 // Remove the donor idle's off-axis glance, preserving the chest frame.
 world(b('Head'),wq(chest).multiply(angles(pitch,turn*sgn,roll*sgn)));
 const basis=wq(chest),origin=wp(chest);
 for(const [i,[side,s]] of sides.entries()){
  const tag=side[0],hand=b(side+'Hand');
  const layer=settings['hand'+tag],override=settings['gesture'+tag];
  const auto=stance[p][sgn===1?i:1-i]||'relaxed';
  const active=id==='bow_thanks'||(id==='point_left'?s<0:id==='point_right'?s>0:
   s*sgn<0&&/^(greet_|goodbye_|point_|rps_)/.test(id));
  const move=target(layer==='auto'?auto:layer,s,t,a);
  const over=active&&layer==='auto'?target(id,s,t,a):null;
  const rotation=orientation(move);
  if(over){
   if(id==='bow_thanks'){
    // The obi stays on the pelvis as the upper chest pitches forward.
    // Keep both palms in front of the belt, staggered in depth.
    const relative=basis.clone().invert().multiply(wq(hips));
    over.pos.applyQuaternion(relative).add(wp(hips).sub(origin).applyQuaternion(basis.clone().invert()));
    over.axis.applyQuaternion(relative);over.palm.applyQuaternion(relative);
   }
   move.pos.lerp(over.pos,w);
   // Move past the torso on entry and release.
   move.pos.z+=.085*Math.sin(Math.PI*w);
   rotation.slerp(orientation(over),w);
  }
  const gesture=override==='auto'?(over&&w>.45?over.gesture:move.gesture):override;
  const goal=move.pos.applyQuaternion(basis).add(origin);
  const pole=vec(s*move.pole,-1.45,move.pole>2?-1.6:-.48).applyQuaternion(basis);
  reach(b(side+'UpperArm'),b(side+'LowerArm'),hand,goal,pole);
  world(hand,basis.clone().multiply(rotation));
  const curl=fingers(gesture);
  if(over&&override==='auto'){
   const from=fingers(move.gesture),to=fingers(over.gesture);
   for(let i=0;i<curl.length;i++)curl[i]=from[i]+(to[i]-from[i])*w;
  }
  const thumb=/^thumb/.test(gesture)||gesture==='finger_gun';
  const twist={akimbo:-24,hip_grip:18,cross_grip:-15,fist_eye:84,back_fist:162,back_open:162,
   elbow_cradle:22,point_down_back:145,point_side:35,point_front:75,thumbs_down:178};
  if(override!=='auto'&&twist[gesture])rotate(hand,0,s*twist[gesture],0);
  for(const [d,digit] of ['Thumb','Index','Middle','Ring','Little'].entries()){
   for(const [j,segment] of ['Proximal','Intermediate','Distal'].entries()){
    const bone=b(side+digit+segment);
    remember(bone);
    const spread=gesture==='peace'||gesture==='rps_scissors'?[0,16,-12,0,0][d]:
     ['wave','rps_paper'].includes(gesture)?(2.5-d)*8:(2.5-d)*3;
    if(!d)bone.quaternion.copy(angles(-[19,31,42][j]*curl[d],s*(j?0:36),-s*(j?4:thumb?66:33-57*curl[d])));
    else bone.quaternion.copy(angles(-curl[d]*[69,84,49][j],0,j?0:-s*spread));
   }
  }
 }
 // Re-interrupt from the last visible pose. Never integrate a previous offset.
 const prev=v.socialPose;
 if(!prev||prev.generation!==settings.generation){
  v.socialPose={generation:settings.generation,from:prev?.last||new Map(),start:time};
 }
 const frame=v.socialPose;
 const mix=time<frame.start?1:ease((time-frame.start)/.31);
 frame.last=new Map();
 for(const bone of changed){
  const src=frame.from.get(bone)||v.restore40b.get(bone);
  if(src&&mix<1){
   bone.quaternion.slerp(src[0],1-mix);bone.position.lerp(src[1],1-mix);
  }
  frame.last.set(bone,[bone.quaternion.clone(),bone.position.clone()]);
 }
 v.clone.updateMatrixWorld(true);
}
