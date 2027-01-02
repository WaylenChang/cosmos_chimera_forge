// Free trim is solved in world space. Only the top fastener follows the
// garment rotation. Write through the current skin after the garment join.
function mountTrim153(view, bob, skin) {
 const T=THREE, V=T.Vector3, Q=T.Quaternion, M=T.Matrix4;
 const down=new V(0,-1,0), tmp=new V();
 const parts=new Map(), owned=new Set(), pendulums=[];
 const suffix=i=>i?'.'+String(i).padStart(3,'0'):'';
 const get=(name,id=0)=>parts.get(name+suffix(id));
 const mean=(p,start=0,count=p.count)=>{
  const v=new V();
  for(let i=start;i<start+count;i++)v.add(tmp.fromBufferAttribute(p,i));
  return v.divideScalar(count);
 };
 for(const {mesh:m} of view.meshes){
  const {name,wardrobeSlot:slot}=m.userData;
  if(!m.isSkinnedMesh||!name)continue;
  const base=name.split('.')[0];
  const tassel=['middle','pack'].includes(slot)&&['Tassel tie','Tassel cord','Ferrule','Fringe','Silk gleam'].includes(base);
  const lamp=slot==='pack'&&['Lantern','Holder','Dapple'].includes(base);
  const game=slot==='bottoms'&&['Game strap','Game strap cord','Pocket game ivory','Pocket game shell','Key','D pad','Screen','Tab','Attachment'].includes(base);
  const sling=slot==='bottoms'&&['Clasp','Waist sling'].includes(base);
  if(!(tassel||lamp||game||sling))continue;
  // The skirt owns its private clone and the worker's buffer identity.
  const source=m.geometry,g=slot==='bottoms'?source:source.clone();
  m.geometry=g;
  const p=g.attributes.position;
  const piece={m,g,p,source,rest:p.clone(),normal:g.attributes.normal.clone(),base,game,center:mean(p)};
  if(parts.has(name))throw Error('Duplicate trim '+name);
  parts.set(name,piece);owned.add(m);
 }
 let stamp,dirty=false;
 function frame(piece,i){
  const a=groups94(piece)[i];
  if(a.stamp!==stamp){
   a.forward.copy(skin(piece,i));
   a.inverse.copy(a.forward).invert();
   a.stamp=stamp;
  }
  return a;
 }
 function write(piece,fn){
  if(!piece.m.visible)return;
  const {p,rest,g}=piece;
  for(let i=0;i<p.count;i++){
   const v=tmp.fromBufferAttribute(rest,i);
   fn(v,i);
   v.applyMatrix4(frame(piece,i).inverse);
   p.setXYZ(i,v.x,v.y,v.z);
  }
  p.needsUpdate=true;normals94(g);
 }
 function point(piece,i,posed=false){
  return new V().fromBufferAttribute(posed?piece.p:piece.rest,i).applyMatrix4(frame(piece,i).forward);
 }
 function ring(piece,start,width,posed=false){
  const u=new V();
  for(let i=start;i<start+width;i++)u.add(point(piece,i,posed));
  return u.divideScalar(width);
 }
 function inertia(length,limit){
  const mass=bob(Math.sqrt(9.81/length),limit);
  return (anchor,dt)=>{
   if(view.rebase808&&dt>0)mass.shift808(view.rebase808);
   mass.step(anchor,down,dt);
   return mass.x;
  };
 }
 // Preserve the knot's two diverging cords. Their ferrules carry a common
 // rigid frame for the fringe and the decorative silk on each side.
 for(let j=0;j<4;j++){
  const pack=j>=2, cord=get(pack?'Tassel tie':'Tassel cord',j%2);
  const cap=get('Ferrule',j), fringe=get('Fringe',j);
  const fibres=[fringe,...[0,1,2].map(k=>get('Silk gleam',3*j+k)).filter(Boolean)];
  const top=mean(cord.rest,0,9), hub=cap.center;
  const box=new T.Box3().setFromBufferAttribute(fringe.rest);
  // Straighten the fibre centreline without tilting the cut of the hem.
  function edge(y){
   const result=new V();let n=0;
   for(let i=0;i<fringe.rest.count;i++)if(Math.abs(fringe.rest.getY(i)-y)<.003){
    result.add(tmp.fromBufferAttribute(fringe.rest,i));n++;
   }
   return result.divideScalar(n);
  }
  const upper=edge(box.max.y),hem=edge(box.min.y);
  const slope=hem.clone().sub(upper).divideScalar(upper.y-hem.y);
  slope.y=0;
  const swing=inertia(.064,.018);
  const pivot=new V(),axis=new V(),q=new Q(),carry=new M(),delta=new V();
  pendulums.push({pack,advance(dt){
   carry.copy(frame(cord,0).forward);
   pivot.copy(hub).applyMatrix4(carry);
   const normal=new V(0,0,pack?-1:1).transformDirection(carry);
   const offset=swing(top.clone().applyMatrix4(carry),dt);
   delta.copy(offset).multiplyScalar(pack?.38:.24);
   delta.addScaledVector(normal,Math.max(0,-delta.dot(normal))+(pack?.002:.012));
   if(!pack)delta.addScaledVector(new V(1,0,0).transformDirection(carry),j?.003:-.003);
   pivot.add(delta);
   axis.copy(down).addScaledVector(offset,1/.064).normalize();
   // The apron or pocket prevents the thread from swinging through the body.
   const inside=axis.dot(normal);
   if(inside<-.07)axis.addScaledVector(normal,-.07-inside).normalize();
   q.setFromUnitVectors(down.clone().transformDirection(carry),axis);
  },draw(){
   if(!cord.m.visible)return;
   write(cord,(v,i)=>v.applyMatrix4(carry).addScaledVector(delta,smooth26(0,cord.p.count/9-1,Math.floor(i/9))));
   write(cap,v=>v.applyMatrix4(carry).add(delta));
   const lin=new T.Matrix3().setFromMatrix4(carry);
   for(const part of fibres)write(part,v=>v.addScaledVector(slope,v.y-upper.y).sub(hub).applyMatrix3(lin).applyQuaternion(q).add(pivot));
  }});
 }
 for(let j=0;j<2;j++){
  const cord=get('Holder',j),shell=get('Lantern',j),sign=j?1:-1;
  const origin=new V(sign*.197,1.156,-.167),hook=new V(sign*.239,1.124,-.215);
  const hanger=inertia(.072,.016);
  const root=new V(),elbow=new V(),center=new V(),dir=new V(),rotation=new Q(),carry=new M();
  const spans=Array.from({length:11},(_,i)=>mean(cord.rest,i*9,9));
  const body=[shell,...[...parts.values()].filter(p=>p.base==='Dapple'&&Math.sign(p.center.x)===sign)];
  pendulums.push({pack:true,advance(dt){
   carry.copy(frame(cord,0).forward);
   root.copy(origin).applyMatrix4(carry);elbow.copy(hook).applyMatrix4(carry);
   dir.copy(down).addScaledVector(hanger(elbow,dt),1/.072).normalize();
   const outward=new V(sign*.78,0,-.62).transformDirection(carry);
   if(dir.dot(outward)<-.045)dir.addScaledVector(outward,-.045-dir.dot(outward)).normalize();
   center.copy(elbow).addScaledVector(dir,.072);
   rotation.setFromUnitVectors(down.clone().transformDirection(carry),dir);
  },draw(){
   if(!cord.m.visible)return;
   const points=spans.map((_,i)=>{
    const t=i/10;
    if(t>=.66)return elbow.clone().addScaledVector(dir,.048*(t-.66)/.34);
    const u=t/.66;
    return root.clone().lerp(elbow,1-(1-u)**1.55).addScaledVector(dir,-.012*Math.sin(Math.PI*u));
   });
   const rotations=spans.map((s,i)=>{
    const a=Math.max(0,i-1),b=Math.min(10,i+1);
    return new Q().setFromUnitVectors(spans[b].clone().sub(spans[a]).transformDirection(carry),points[b].clone().sub(points[a]).normalize());
   });
   const lin=new T.Matrix3().setFromMatrix4(carry);
   write(cord,(v,i)=>{
    const r=Math.floor(i/9);v.sub(spans[r]).applyMatrix3(lin).applyQuaternion(rotations[r]).add(points[r]);
   });
   for(const part of body)write(part,v=>v.sub(shell.center).applyMatrix3(lin).applyQuaternion(rotation).add(center));
  }});
 }
 // The console is suspended in front of the skirt. The strap follows the thigh
 // envelope, but both gold edges and sliders must use the same curved path.
 const strap=get('Game strap'),casePart=get('Pocket game shell');
 const controls=[...parts.values()].filter(p=>p.game&&!['Game strap','Game strap cord','Tab','Attachment'].includes(p.base));
 const sway=inertia(.154,.024),lean=new V(),rootFrame=new M();
 const rows=Array.from({length:7},(_,j)=>mean(strap.rest,j*4,4).lerp(mean(strap.rest,j*4+28,4),.5));
 const edges=[0,1].map(i=>Array.from({length:11},(_,j)=>mean(get('Game strap cord',i).rest,j*9,9)));
 // The alternate coat changes both the strap length and case proportions.
 const shell=get('Pocket game shell');
 const size=new T.Box3().setFromBufferAttribute(shell.rest).getSize(new V());
 const caseRoot=shell.center.clone().add(new V(.005,size.y*.36,0));
 const origin=rows[0];
 pendulums.push({pack:false,advance(dt){
  rootFrame.copy(frame(strap,0).forward);
  lean.copy(sway(origin.clone().applyMatrix4(rootFrame),dt));
 },draw(){
  if(!strap.m.visible)return;
  const forward=new V(-.40,0,.92).transformDirection(rootFrame);
  const lateral=new V(.92,0,.40).transformDirection(rootFrame);
  const guide=rows.map((row,i)=>{
   const t=i/6;
   const rail=ring(strap,4*i,4).lerp(ring(strap,4*i+28,4),.5);
   const plumb=origin.clone().applyMatrix4(rootFrame).addScaledVector(down,origin.y-row.y);
   const free=plumb.sub(rail).multiplyScalar(.32*t).clampLength(0,.025).addScaledVector(lean,t*t);
   free.addScaledVector(forward,Math.max(0,-free.dot(forward))+.024*smooth26(0,.66,t));
   return rail.add(free);
  });
  const curve=new T.CatmullRomCurve3(guide);
  function basis(t){
   const pos=curve.getPoint(t),up=curve.getTangent(t).negate();
   const z=new V().crossVectors(lateral,up).normalize(),x=new V().crossVectors(up,z).normalize();
   return {pos,x,z,q:new Q().setFromRotationMatrix(new M().makeBasis(x,up,z))};
  }
  const sections=rows.map((_,i)=>basis(i/6));
  write(strap,(v,i)=>{
   const section=sections[Math.floor(i%28/4)];
   v.copy(section.pos).addScaledVector(section.x,(i%4-1.5)*.012).addScaledVector(section.z,i<28?.003:-.003);
  });
  const lower=sections[6],axis=down.clone().addScaledVector(lean,1/.19).normalize();
  const normal=lower.z.clone().lerp(forward,.45).normalize();
  if(axis.dot(normal)<0)axis.addScaledVector(normal,-axis.dot(normal)).normalize();
  const up=axis.negate(),across=new V().crossVectors(up,normal).normalize();
  const rotation=new Q().setFromRotationMatrix(new M().makeBasis(across,up,new V().crossVectors(across,up)));
  rotation.multiply(new Q().setFromAxisAngle(new V(0,0,1),-.15));
  const seat=lower.pos.clone().addScaledVector(lower.z,.003);
  for(const part of controls)write(part,v=>v.sub(caseRoot).applyQuaternion(rotation).add(seat));
  for(const [k,t,tilt] of [['Attachment',.33,.245],['Tab',.68,.18]]){
   const part=get(k),b=basis(t);
   const turn=b.q.multiply(new Q().setFromAxisAngle(new V(0,0,1),-tilt));
   write(part,v=>v.sub(part.center).applyQuaternion(turn).add(b.pos).addScaledVector(b.z,.005));
  }
  const stations=Array.from({length:11},(_,i)=>basis(.33+.67*i/10));
  for(let j=0;j<2;j++){
   const cord=get('Game strap cord',j);
   write(cord,(v,i)=>{
    const k=Math.floor(i/9),b=stations[k];
    v.sub(edges[j][k]).applyQuaternion(b.q).add(b.pos).addScaledVector(b.x,j?.017:-.017).addScaledVector(b.z,.005);
   });
  }
 }});
 function joinSling(){
  const halves=[get('Waist sling'),get('Waist sling',1)];
  if(!halves.every(p=>p.m.visible))return;
  const ends=halves.map(p=>ring(p,336,14,true));
  const seam=ends[0].clone().lerp(ends[1],.5);
  for(const [j,band] of halves.entries()){
   const shift=seam.clone().sub(ends[j]);
   for(let i=280;i<350;i++){
    const v=point(band,i,true).addScaledVector(shift,smooth26(19,24,Math.floor(i/14))).applyMatrix4(frame(band,i).inverse);
    band.p.setXYZ(i,v.x,v.y,v.z);
   }
   band.p.needsUpdate=true;normals94(band.g);
   const stud=get('Clasp',j),pin=ring(band,14*6,14,true);
   pin.addScaledVector(new V(j?.7:-.7,0,.71).transformDirection(frame(stud,0).forward),.010);
   const lin=new T.Matrix3().setFromMatrix4(frame(stud,0).forward);
   write(stud,v=>v.sub(stud.center).applyMatrix3(lin).add(pin));
  }
 }
 return {
  owns:m=>owned.has(m),
  advance(dt,packDt){
   stamp={};
   for(const item of pendulums)item.advance(item.pack?packDt:dt);
  },
  draw(){
   for(const item of pendulums)item.draw();
   joinSling();dirty=true;
  },
  restore(){
   if(!dirty)return;
   for(const {g,p,rest,normal} of parts.values()){
    p.array.set(rest.array);p.needsUpdate=true;
    g.attributes.normal.array.set(normal.array);g.attributes.normal.needsUpdate=true;
   }
   dirty=false;
  },
  dispose(){
   for(const {m,g,source} of parts.values())if(g!==source){
    if(m.geometry===g)m.geometry=source;
    g.dispose();
   }
  }
 };
}
