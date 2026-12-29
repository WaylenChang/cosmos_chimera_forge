// A world-space, stitched two-face cloth. The motion clip supplies the
// supported edges only. Moving anchors transmit velocity and acceleration
// through constraints, so there is no second support force or baked swing.
function hanging132(silk,panels,view){
 const V=THREE.Vector3,W=57,N=41*W,C=14,R=10;
 const rest=silk.map(q=>Array.from({length:N},(_,i)=>new V().fromBufferAttribute(q.source.attributes.position,i)));
 const fixed=[],free=[],links=[];
 const index=(r,c)=>(10+3*r)*W+4*c;
 const sheets=[];
 for(let f=0;f<2;f++){
  const sheet=[];
  for(let r=0;r<=R;r++){
   const line=[];
   for(let c=0;c<=C;c++){
    if(f&&r===R){line.push(sheets[0][r][c]);continue}
    const pin=!r||!c;
    const q={f,r,c,i:index(r,c),pin,x:new V(),v:new V(),last:new V(),start:new V(),end:new V()};
    line.push(q);(pin?fixed:free).push(q);
   }
   sheet.push(line);
  }
  sheets.push(sheet);
  function link(r,c,j,k,amount){
   const a=sheet[r][c],b=sheet[j][k];
   if(a.pin&&b.pin||f&&r===R&&j===R)return;
   const len=rest[f][index(r,c)].distanceTo(rest[f][index(j,k)]);
   if(!(len>1e-6))throw Error('Invalid sleeve cut');
   links.push({a,b,len,gain:amount/(a.pin||b.pin?1:2)});
  }
  for(let r=0;r<=R;r++)for(let c=0;c<=C;c++){
   if(r)link(r-1,c,r,c,1);
   if(c)link(r,c-1,r,c,.88);
   if(r&&c){
    link(r-1,c-1,r,c,.19);link(r-1,c,r,c-1,.19);
   }
   // Weak long chords resist a sharp kink without fixing the local angle.
   if(r>1)link(r-2,c,r,c,.045);
   if(c>1)link(r,c-2,r,c,.035);
  }
 }
 const a=new V(),b=new V(),d=new V(),u=new V(),air=new V(),wind=new V();
 function sample(sheet,r,c,out){
  const j=Math.min(R-1,Math.floor(r)),k=Math.min(C-1,Math.floor(c));
  a.lerpVectors(sheet[j][k].x,sheet[j][k+1].x,c-k);
  b.lerpVectors(sheet[j+1][k].x,sheet[j+1][k+1].x,c-k);
  return out.lerpVectors(a,b,r-j);
 }
 // Retain sub-grid material detail without reintroducing the clip's lower panel.
 const detail=rest.map(face=>{
  const grid=Array.from({length:R+1},(_,r)=>Array.from({length:C+1},(_,c)=>({x:face[index(r,c)]})));
  return face.map((pt,i)=>i<11*W?null:pt.clone().sub(sample(grid,(Math.floor(i/W)-10)/3,(i%W)/4,d)));
 });
 function project({a,b,len,gain}){
  d.subVectors(b.x,a.x);
  const length=d.length();
  if(length<1e-9)return;
  const scale=gain*(length-len)/length;
  if(!a.pin)a.x.addScaledVector(d,scale);
  if(!b.pin)b.x.addScaledVector(d,-scale);
 }

 // Two tapered supports follow the actual bending arm in world space.
 const skin=silk[0].mesh.skeleton,side=rest[0][0].x>0?'Left':'Right';
 const joints=['UpperArm','LowerArm','Hand'].map(name=>({
  bone:skin.bones.find(b=>b.name===side+name),from:new V(),to:new V(),at:new V()
 }));
 const segments=[0,1].map(i=>({origin:joints[i].at,axis:new V(),i}));
 const across=new V(),along=new V(),fore=new V(),inside=new V(),centre=new V();
 function pose(t){
  for(const j of joints)j.at.lerpVectors(j.from,j.to,t);
  for(const seg of segments){
   seg.axis.subVectors(joints[seg.i+1].at,seg.origin);
   seg.inv=1/seg.axis.lengthSq();
  }
  along.copy(segments[0].axis).normalize();
  fore.copy(segments[1].axis).normalize();
  across.crossVectors(along,fore).normalize();

 }
 const normal=new V(),bias=new V();
 function clear(x,f,i,pad){
  for(const seg of segments){
   const {axis,origin,inv}=seg;
   normal.subVectors(x,origin);
   const t=Math.min(1,Math.max(0,normal.dot(axis)*inv));
   normal.addScaledVector(axis,-t);
   if(i%W===0&&view.clip.name==='chr_walk')continue;
   const radius=pad-.009*(1-smooth26(0,6,i%W))+(seg.i?.041-.012*t:.044+.016*(1-smooth26(0,.48,t))-.003*t);
   if(normal.lengthSq()>=radius*radius)continue;
   const length=normal.length();
   // Resolve deep initial overlaps towards the original side of the cut.
   if(length<radius*.65){
    const pt=rest[f][i];
    bias.set(0,pt.y-1.32,pt.z).transformDirection(panels[f].refs[i].m);
    normal.addScaledVector(bias,radius*.65-length);
   }
   x.copy(origin).addScaledVector(axis,t).addScaledVector(normal.normalize(),radius);
  }
 }
 // Follow the bent centreline, shortening the inside turn at the elbow.
 // The outside of the elbow fans around the joint instead of cutting through it.
 function bridge(x,f,i){
  const c=i%W;
  const pt=rest[f][i],left=side==='Left';
  const z=(left?1:-1)*pt.z;
  const angle=Math.atan2(Math.abs(z),pt.y-1.32);
  const radius=.053+.009*(1-smooth26(0,15,c));
  const y=radius*Math.cos(angle);
  const bend=Math.acos(Math.min(1,Math.max(-1,along.dot(fore))));
  const inset=Math.min(.125,Math.max(0,y)*Math.tan(.5*bend));
  const station=(c-36)*.0046;
  const axis=station<0?along:fore;
  inside.crossVectors(across,axis);
  centre.copy(joints[1].at).addScaledVector(axis,station+(station<0?-1:1)*inset*(1-Math.min(1,Math.abs(station)/(station<0?.19:.16))));
  if(y<0){
   inside.copy(along).applyAxisAngle(across,bend*smooth26(27,45,c));
   inside.crossVectors(across,inside);
  }
  centre.addScaledVector(inside,y).addScaledVector(across,(z>0?1:-1)*Math.sin(angle)*radius);
  // Interpolate directions about the upper arm, not chords through it.
  if(c>=12)x.copy(centre);
  else if(c){
   const t=smooth26(0,12,c);
   const a=normal.subVectors(x,joints[0].at).dot(along);
   const b=bias.subVectors(centre,joints[0].at).dot(along);
   normal.addScaledVector(along,-a);bias.addScaledVector(along,-b);
   const angle=Math.atan2(inside.crossVectors(normal,bias).dot(along),normal.dot(bias));
   const length=normal.length()*(1-t)+bias.length()*t;
   normal.applyAxisAngle(along,t*angle).setLength(length);
   x.copy(joints[0].at).addScaledVector(along,a+(b-a)*t).add(normal);
  }
 }
 const seam=Array.from({length:2*W},()=>new V());
 // Resolve the span between coarse particles as well as the nodes.
 // A concave elbow can otherwise lie between two legal endpoints.
 const mid=new V(),correction=new V();
 function spanContact({a,b}){
  if(a.r<4&&b.r<4)return;
  mid.lerpVectors(a.x,b.x,.5);
  correction.copy(mid);
  clear(mid,a.f,a.i,.004);
  correction.subVectors(mid,correction).multiplyScalar(a.pin||b.pin?2:1);
  if(!a.pin)a.x.add(correction);
  if(!b.pin)b.x.add(correction);
 }
 // Match the upper sleeve edge to the moving shoulder cover. Keep the
 // same material neighbours through the entire gesture.
 const cap=view.meshes.map(e=>e.mesh).find(m=>m.visible&&m.name.includes('Shoulder')&&m.geometry.attributes.position.count===(side==='Left'?2140:2137));
 if(!cap)throw Error('Missing shoulder cover');
 const cover=cap.geometry.attributes.position;
 const stitch=rest.map(face=>Array.from({length:21},(_,r)=>{
  const target=face[r*W],near=[];
  for(let k=0;k<cover.count;k++){
   const distance=d.fromBufferAttribute(cover,k).distanceToSquared(target);
   near.push({k,distance});
  }
  return near.sort((a,b)=>a.distance-b.distance).slice(0,6);
 }));
 const anchor=new V(),offset=new V(),point=new V();
 // Persistent shoulder patches chosen from the original cover using
 // bind proximity and minimum clearance through the mining stroke.
 const patches=side==='Right'?[
  [[1755,1830,1747,1837],[4,5,36,33],[28,30,26,1],[81,84,77,24]],
  [[1755,1830,1747,1837],[1573,1572,1570,1565],[1474,1475,1479,1399],[1389,1395,1386,1392]]
 ]:[
  [[528,527,531,529],[2131,2129,2097,2090],[2082,2084,2015,2012],[2012,2008,2009,2011]],
  [[528,527,531,529],[656,661,660,585],[634,701,637,697],[762,759,693,695]]
 ];
 const centres=patches.map(face=>face.map(()=>new V()));
 function locate(){
  for(const [f,face] of patches.entries())for(const [r,ids] of face.entries()){
   const x=centres[f][r].setScalar(0);
   for(const k of ids)x.add(cap.boneTransform(k,point.fromBufferAttribute(cover,k)).applyMatrix4(cap.matrixWorld));
   x.divideScalar(ids.length);
  }
 }
 function attach(p,f){
  for(let r=0;r<=20;r++){
   anchor.setScalar(0);
   for(const {k} of stitch[f][r]){
    cap.boneTransform(k,point.fromBufferAttribute(cover,k)).applyMatrix4(cap.matrixWorld);
    anchor.add(point);
   }
   anchor.divideScalar(stitch[f][r].length);
   if(view.clip.name==='chr_mine_pick'){
    const t=Math.min(r/5,3),j=Math.min(2,Math.floor(t));
    anchor.lerpVectors(centres[f][j],centres[f][j+1],t-j);
   }
   offset.subVectors(anchor,p.base[r*W]);
   for(let c=0;c<9;c++)p.base[r*W+c].addScaledVector(offset,(1-smooth26(0,9,c))*(1-smooth26(15,20,r)));
  }
 }
 // Turned hem. A doubled edge resists rolling back up either wall.
 // Share the moment with neighbouring stations and rotate around the
 // midpoint, leaving edge length and centre of mass unchanged.
 const folds=[];
 for(const sheet of sheets)for(let c=1;c<=C;c++)for(let r=6;r<R;r++){
  folds.push([sheet[r][c],sheet[r+1][c]]);
  // A crease can straddle the short edges at the transition from
  // the underarm to the deeper hanging cut. Share that bend too.
  if(r===7)folds.push([sheet[r][c],sheet[R][c]]);
  if(r===6&&c<=6)folds.push([sheet[r][c],sheet[R][c],true]);
 }
 function unroll([top,bottom,short]){
  if(short&&view.clip.name!=='chr_mine_pick')return;
  d.subVectors(bottom.x,top.x);
  const len=d.length();
  if(len<1e-7||d.y<-.12*len)return;
  const y=d.y-.24*(d.y+.12*len);
  const span=Math.hypot(d.x,d.z);
  if(span<1e-7)return;
  const delta=.5*(Math.sqrt(Math.max(0,len*len-y*y))/span-1);
  correction.set(delta*d.x,.5*(y-d.y),delta*d.z);
  top.x.sub(correction);bottom.x.add(correction);
 }
 // The sewn rear boundary is not free, but its lower return can
 // rotate under the arm. Keep each chord length and a common tip.
 const rear=[new V(),new V()],start=new V(),tip=new V(),end=new V();
 function rearReturn(){
  tip.copy(panels[0].base[40*W]);
  end.copy(tip);
  for(const [f,p] of panels.entries()){
   start.copy(p.base[28*W]);
   rear[f].copy(start);
   d.subVectors(tip,start);
   const len=d.length();
   if(len<1e-6||d.y<=-.18*len)continue;
   const y=-.18*len,span=Math.hypot(d.x,d.z);
   if(span<1e-6)continue;
   const scale=Math.sqrt(len*len-y*y)/span-1;
   correction.set(d.x*scale,y-d.y,d.z*scale);
   end.addScaledVector(correction,.5);
  }
  for(const [f,p] of panels.entries()){
   d.subVectors(tip,rear[f]);
   const span=Math.hypot(d.x,d.z);
   const y=Math.min(d.y,end.y-rear[f].y);
   const factor=span>1e-6?Math.sqrt(Math.max(0,d.lengthSq()-y*y))/span:1;
   offset.set(-d.x*(factor-1),end.y-tip.y+d.y-y,-d.z*(factor-1));
   for(let r=19;r<=40;r++){
    const t=smooth26(18,28,r);
    correction.copy(offset).lerp(u.subVectors(end,tip),Math.max(0,(r-28)/12)).multiplyScalar(t);
    for(let c=0;c<4;c++)p.base[r*W+c].addScaledVector(correction,1-smooth26(0,4,c));
   }
  }
 }
 let ready=false;
 function advance(dt){
  for(const p of panels)p.read();
  let reset=!ready||dt<0||dt>.16;
  for(const j of joints){
   j.from.copy(j.to);j.to.setFromMatrixPosition(j.bone.matrixWorld);
  }
  pose(1);
  if(view.clip.name!=='chr_walk'){
   for(const [f,p] of panels.entries())for(let i=0;i<11*W;i++)bridge(p.base[i],f,i);
  }
  if(view.clip.name==='chr_mine_pick')locate();
  if(view.clip.name!=='chr_walk')for(const [f,p] of panels.entries())attach(p,f);
  if(view.clip.name==='chr_mine_pick')rearReturn();
  for(const q of fixed){
   q.start.copy(q.x);
   q.end.copy(panels[q.f].base[q.i]);
   clear(q.end,q.f,q.i,.004);
   if(q.x.distanceTo(q.end)>(dt===0?.00001:.35))reset=true;
  }
  if(reset){
   for(const q of fixed)q.start.copy(q.end);
   // Start suspended from the actual skinned top. The bottom seam is shared.
   for(let c=1;c<=C;c++){
    const l=sheets[0][0][c].end,h=sheets[1][0][c].end;
    for(let f=0;f<2;f++){
     let arc=0;
     for(let r=1;r<=R;r++){
      arc+=rest[f][index(r,c)].distanceTo(rest[f][index(r-1,c)]);
      const q=sheets[f][r][c];
      q.x.lerpVectors(l,h,f+(0.5-f)*r/R);q.x.y-=arc;
      q.v.setScalar(0);
     }
    }
   }
  }
  const steps=reset?84:Math.ceil(dt*120);
  const h=reset?1/120:steps?dt/steps:0;
  // The two walls of the sleeve move a shared volume of air. Estimate
  // its translation from the mounted upper seam, excluding local twist.
  // Quadratic drag per unit mass = rho * Cd / (2 * areal density).
  const drag=1.2*1.2/(2*.08);
  const flow=sheets[0][0].map((_,c)=>{
   const v=new V();
   if(!reset&&dt>0)for(const sheet of sheets){
    const q=sheet[0][c];
    v.addScaledVector(d.subVectors(q.end,q.start),.5/dt);
   }
   return v;
  });
  // Share displaced air across the opening. A rotating wrist does not
  // advect each hem column independently at the speed of the cuff.
  const stream=new V();
  for(const v of flow)stream.add(v);
  stream.divideScalar(flow.length);
  for(let step=1;step<=steps;step++){
   if(!reset)pose(step/steps);
   for(const q of fixed)q.x.lerpVectors(q.start,q.end,step/steps);
   for(const q of free){
    q.last.copy(q.x);
    q.v.y-=9.81*h;
    air.copy(flow[q.c]).multiplyScalar(1-.28*q.r/R);
    if(view.clip.name==='chr_run'){
     // The open bottom vents vertical air instead of carrying the hem
     // upwards at the full speed of a rising forearm.
     air.lerp(stream,.65*q.r/R);
     air.y*=1-q.r/R;
    }
    wind.subVectors(q.v,air);
    q.v.copy(air).addScaledVector(wind,1/(1+h*(1.5+drag*wind.length())));
    q.x.addScaledVector(q.v,h);
   }
   for(let pass=0;pass<6;pass++){
    if(pass%2)for(let i=links.length-1;i>=0;i--)project(links[i]);
    else for(const link of links)project(link);
    if(pass<5){
     if(pass%2)for(let i=folds.length-1;i>=0;i--)unroll(folds[i]);
     else for(const fold of folds)unroll(fold);
    }
    if(pass===3||pass===5)for(const link of links)if(link.gain>=.44)spanContact(link);
    for(const q of free)clear(q.x,q.f,q.i,.005);
   }
   for(const q of free)q.v.subVectors(q.x,q.last).multiplyScalar(1/h);
  }
  if(reset)for(const q of free)q.v.setScalar(0);
  ready=true;
  for(const [f,{position,refs,base}] of panels.entries()){
   const sheet=sheets[f];
   for(let r=0;r<=40;r++)for(let c=0;c<W;c++){
    const i=r*W+c;
    if(r>10&&c){
    sample(sheet,(r-10)/3,c/4,d);
    // Rotate the residual by the skin blend, taper to the exact top and back seams.
    const v=detail[f][i];
    u.copy(v).transformDirection(refs[i].m).multiplyScalar(v.length());
    d.addScaledVector(u,r===40?0:1).sub(base[i]);
    d.multiplyScalar(smooth26(0,4,c)*(view.clip.name==='chr_walk'?smooth26(10,13,r):1));
    d.add(base[i]);
    }else d.copy(base[i]);
    clear(d,f,i,.003);
    if((r===40||!r)&&f)d.copy(seam[r?W+c:c]);
    else if(r===40||!r)seam[r?W+c:c].copy(d);
    d.subVectors(d,u.fromBufferAttribute(position,i).applyMatrix4(refs[i].m));
    for(const j of [i,i+N]){
     u.copy(d).applyMatrix3(refs[j].inv);
     position.setXYZ(j,position.getX(j)+u.x,position.getY(j)+u.y,position.getZ(j)+u.z);
    }
   }
  }
 }
 return advance;
}
