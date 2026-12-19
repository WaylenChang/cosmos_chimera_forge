// Local fitting overlay. Mount only on the Review26 geometry streams.
const sewnMeshes27=new WeakSet();
function sown27(mesh){return sewnMeshes27.has(mesh)}
function insignia27(navy,sign){
 const canvas=document.createElement('canvas');
 canvas.width=canvas.height=512;
 const c=canvas.getContext('2d');
 c.lineJoin='round';c.lineCap='round';
 const path=(points,fill,stroke,width=5)=>{
  c.beginPath();
  points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));
  if(fill){c.closePath();c.fillStyle=fill;c.fill()}
  if(stroke){c.lineWidth=width;c.strokeStyle=stroke;c.stroke()}
 };
 if(navy){
  const shield=[[54,82],[458,82],[458,319],[256,460],[54,319]];
  path(shield,'#273961','#192340',12);
  c.setLineDash([9,8]);
  path([[70,99],[442,99],[442,311],[256,440],[70,311],[70,99]],null,'#91a2c6',4);
  c.setLineDash([]);
  const white='#fff6df';
  c.strokeStyle=white;c.lineWidth=22;c.beginPath();c.arc(256,169,36,0,Math.PI*2);c.stroke();
  path([[256,209],[256,375]],null,white,26);
  path([[182,228],[330,228]],null,white,22);
  path([[131,299],[256,380],[381,299]],null,white,26);
  for(const x of [-1,1])path([[256+x*141,266],[256+x*73,285],[256+x*130,339]],white);
 }else{
  path([[32,121],[408,121],[484,255],[408,391],[32,391]],'#504c60','#28263a',13);
  c.setLineDash([10,9]);
  path([[48,141],[397,141],[462,255],[397,371],[48,371],[48,141]],null,'#b6adc0',5);
  c.setLineDash([]);
  for(const [a,b] of [[65,233],[250,353]]){
   path([[a,173],[b,173],[b+45,337],[a+45,337]],'#ff922f','#342638',10);
   path([[a+9,184],[b-6,184]],null,'#ffd486',8);
  }
 }
 const map=new THREE.CanvasTexture(canvas);
 if('colorSpace' in map)map.colorSpace=THREE.SRGBColorSpace;
 else map.encoding=THREE.sRGBEncoding;
 map.anisotropy=4;
 return map;
}

// A pinned chain in scene coordinates. Each edge keeps its length. The
// tangent spring resists sharp folds without making the strip rigid.
function chain27(length,count){
 const V=THREE.Vector3,spacing=length/count;
 const nodes=Array.from({length:count+1},()=>new V()),prev=nodes.map(p=>p.clone());
 const tmp=new V(),old=new V(),target=new V(),edge=new V();
 let initialized=false,priorH=0;
 function step(root,dir,dt,front){
  if(!initialized||dt<0||root.distanceTo(nodes[0])>.3){
   for(let i=0;i<=count;i++){
    nodes[i].copy(root).addScaledVector(dir,i*spacing);
    prev[i].copy(nodes[i]);
   }
   initialized=true;priorH=0;return;
  }
  if(!dt)return;
  // Transport part of the root movement with the sewn fabric. Leave the
  // rest to inertia, progressively increasing toward the free end.
  const shift=root.clone().sub(nodes[0]);
  for(let i=1;i<=count;i++){
   const gain=.92-.34*i/count;
   nodes[i].addScaledVector(shift,gain);
   prev[i].addScaledVector(shift,gain);
  }
  const steps=Math.ceil(dt*90),h=dt/steps,start=nodes[0].clone().addScaledVector(shift,.85);
  for(let k=1;k<=steps;k++){
   nodes[0].lerpVectors(start,root,k/steps);
   for(let i=1;i<=count;i++){
    const p=nodes[i];
    tmp.copy(p).sub(prev[i]).multiplyScalar(Math.exp(-7*h)*(priorH?h/priorH:1));
    prev[i].copy(p);
    target.copy(nodes[0]).addScaledVector(dir,i*spacing).sub(p);
    p.add(tmp).addScaledVector(target,h*h*(90+210*(1-i/count)));
    p.y-=9.81*h*h;
   }
   priorH=h;
   for(let pass=0;pass<6;pass++){
    for(let i=1;i<count;i++){
     tmp.addVectors(nodes[i-1],nodes[i+1]).multiplyScalar(.5).sub(nodes[i]);
     nodes[i].addScaledVector(tmp,.21);
    }
    for(let i=count;i>0;i--){
     edge.subVectors(nodes[i],nodes[i-1]);
     const factor=(1-spacing/Math.max(1e-7,edge.length()))*(i===1?1:.5);
     nodes[i].addScaledVector(edge,-factor);
     if(i>1)nodes[i-1].addScaledVector(edge,factor);
    }
   }
   for(let i=1;i<=count;i++){
    edge.subVectors(nodes[i],nodes[i-1]).normalize();
    old.copy(dir);
    if(i>1)old.subVectors(nodes[i-1],nodes[i-2]).normalize();
    if(edge.dot(old)<.96)edge.lerp(old,.78).normalize();
    const limit=length>.2?.54:.32;
    if(edge.dot(dir)<limit){
     edge.addScaledVector(dir,-edge.dot(dir)).normalize().multiplyScalar(Math.sqrt(1-limit*limit)).addScaledVector(dir,limit).normalize();
    }
    if(front){
     const inward=edge.dot(front);
     if(inward<0)edge.addScaledVector(front,-inward).normalize();
    }
    nodes[i].copy(nodes[i-1]).addScaledVector(edge,spacing);
   }
  }
 }
 function sample(distance,out){
  const t=Math.max(0,Math.min(count,distance/spacing)),i=Math.min(count-1,Math.floor(t));
  return out.lerpVectors(nodes[i],nodes[i+1],t-i);
 }
 return {step,sample,nodes,length};
}

function tailor27(view,role,parts,streams){
 const T=THREE,V=T.Vector3,cleanup=[],updates=[],panels=new Map(),chains=[];
 const name=m=>m.userData.name||m.name;
 const meshes=view.meshes.map(e=>e.mesh);
 const find=n=>meshes.find(m=>name(m)===n);
 function hide(m){
  if(!m)return;
  const g=m.geometry;
  const copy=g.clone();copy.setDrawRange(0,0);m.geometry=copy;
  cleanup.push(()=>{if(m.geometry===copy)m.geometry=g;copy.dispose()});
 }
 function attach(m,g,mat,skinned=false){
  mat.skinning=skinned;mat.morphTargets=false;mat.morphNormals=false;
  const obj=skinned?new T.SkinnedMesh(g,mat):new T.Mesh(g,mat);
  obj.frustumCulled=false;
  if(skinned)obj.bind(m.skeleton,m.bindMatrix);
  m.add(obj);obj.updateMatrixWorld(true);
  cleanup.push(()=>{m.remove(obj);g.dispose();mat.map?.dispose();mat.dispose()});
  return obj;
 }
 function patch(m,navy,sign){
  // Use the actual sleeve triangles and their weights so the stitching
  // follows elbow flexion and the material can change independently.
  const g=m.geometry.clone(),p=g.attributes.position;
  const uv=new T.BufferAttribute(new Float32Array(2*p.count),2);
  for(let i=0;i<p.count;i++){
   const x=sign*p.getX(i),y=p.getY(i)-(navy?1.321:1.333),z=p.getZ(i)-(navy?.026:0);
   const theta=Math.atan2(y,z);
   const u=(x-(navy?.196:.231))/(navy?.082:.106);
   const v=(theta-(navy?.67:1.075))/(navy?1.36:1.04);
   uv.setXY(i,.5+(navy?v:-u),.5+(navy?-u:v));
  }
  const indices=[];
  for(let i=0;i<g.index.count;i+=3){
   const tri=[g.index.getX(i),g.index.getX(i+1),g.index.getX(i+2)];
   if(tri.every(j=>p.getZ(j)>(navy?.016:-.018)&&p.getY(j)>1.30))indices.push(...tri);
  }
  g.setIndex(indices);
  g.setAttribute('uv',uv);
  const mat=new T.MeshBasicMaterial({map:insignia27(navy,sign),alphaTest:.35,
   polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,side:T.DoubleSide});
  attach(m,g,mat,true);
 }
 if(role==='yeh_chengxi'){
  hide(find('Arm patch'));patch(find('Puffed cotton'),true,-1);
 }
 if(role==='roen'){
  for(const suffix of ['', '.001']){
   for(const n of ['Patch','Service stripe','Reflector'])hide(find(n+suffix));
   patch(find('Balloon sleeve'+suffix),false,suffix?-1:1);
  }
 }
 function grid(cols,rows){
  const g=new T.BufferGeometry(),indices=[];
  g.setAttribute('position',new T.BufferAttribute(new Float32Array((cols+1)*(rows+1)*3),3));
  for(let i=0;i<rows;i++)for(let j=0;j<cols;j++){
   const a=i*(cols+1)+j,b=a+cols+1;
   indices.push(a,b,a+1,a+1,b,b+1);
  }
  g.setIndex(indices);return g;
 }
 function plain(m){
  const mat=m.material.clone();mat.side=T.DoubleSide;mat.map=null;
  return mat;
 }
 function replace(part){
  part.geo.setDrawRange(0,0);
  sewnMeshes27.add(part.mesh);
  cleanup.push(()=>sewnMeshes27.delete(part.mesh));
 }
 function ribbon(part){
  const {mesh,key,source}=part,s=streams.get(key),n=name(mesh);
  const tape=n.startsWith('Utility'),pass=n==='Lanyard.001';
  const box=new T.Box3().setFromBufferAttribute(source.attributes.position);
  const length=box.max.y-box.min.y;
  const width=tape?.027:pass?.023:n.startsWith('Tie')?.017:.03;
  const count=14,cloth=chain27(length,count),g=grid(6,count);
  chains.push({key,cloth,grid:g,mesh});
  const pos=g.attributes.position;
  replace(part);attach(mesh,g,plain(mesh));
  const root=s.anchor.clone();
  if(!tape&&!pass)root.copy(box.getCenter(new V())).setY(box.max.y);
  // Pin to the blended seam, including the small hip contribution.
  const src=source.attributes,skin=mesh.skeleton;
  const influence=new Map();
  let total=0;
  for(let i=0;i<src.position.count;i++){
   if(src.position.getY(i)<box.max.y-.006)continue;
   for(let k=0;k<4;k++){
    const id=src.skinIndex.array[4*i+k],w=src.skinWeight.array[4*i+k];
    if(!w)continue;
    influence.set(id,(influence.get(id)||0)+w);total+=w;
   }
  }
  if(!total)throw Error('Missing sewn edge '+n);
  const dir=new V(),widthAxis=new V(),normal=new V(),tangent=new V(),v=new V();
  const inverse=new T.Matrix4();
  updates.push(dt=>{
   const origin=new V();
   for(const [id,w] of influence){
    origin.addScaledVector(v.copy(root).applyMatrix4(skin.boneInverses[id]).applyMatrix4(skin.bones[id].matrixWorld),w/total);
   }
   const front=new V(0,0,1).transformDirection(s.frame);
   dir.set(0,-1,0).transformDirection(s.frame);
   cloth.step(origin,dir,dt,s.front?front:null);
   inverse.copy(mesh.matrixWorld).invert();
   widthAxis.set(1,0,tape?-Math.sign(root.x)*.46:0).transformDirection(s.frame);
   for(let i=0;i<=count;i++){
    const t=i/count;
    tangent.subVectors(cloth.nodes[Math.min(count,i+1)],cloth.nodes[Math.max(0,i-1)]).normalize();
    widthAxis.addScaledVector(tangent,-tangent.dot(widthAxis)).normalize();
    normal.crossVectors(widthAxis,tangent).normalize();
    for(let j=0;j<=6;j++){
     const u=j/3-1;
     v.copy(cloth.nodes[i]).addScaledVector(widthAxis,width*.5*u)
      .addScaledVector(normal,.0016*u*u+.0006*Math.sin(t*8)*u).applyMatrix4(inverse);
     pos.setXYZ(i*7+j,v.x,v.y,v.z);
    }
   }
   pos.needsUpdate=true;g.computeVertexNormals();
   // Move end stitching and the laminated pass with their own station.
   for(const q of parts){
    if(q.key!==key||q===part)continue;
    const rest=q.source.attributes.position,out=q.geo.attributes.position;
    const local=s.frame.clone().invert(),offset=new V();
    for(let i=0;i<rest.count;i++){
     v.fromBufferAttribute(rest,i);
     const d=Math.min(length,Math.max(0,root.y-v.y));
     cloth.sample(d,offset).applyMatrix4(local).sub(root);offset.y+=d;
     v.add(offset);out.setXYZ(i,v.x,v.y,v.z);
    }
    out.needsUpdate=true;
   }
  });
 }
 if(role==='roen')for(const part of parts){
  if(!streams.get(part.key)?.strap)continue;
  sewnMeshes27.add(part.mesh);cleanup.push(()=>sewnMeshes27.delete(part.mesh));
  if(/^(Utility tape|Webbing|Tie)(\.001)?$|^Lanyard\.001$/.test(name(part.mesh)))ribbon(part);
 }
 if(role==='amemori_sumiha')for(const key of ['Left','Right']){
  const side=key==='Left'?1:-1,s=streams.get(key);
  const pieces=parts.filter(q=>q.key===key&&q.upper);
  const upper=pieces[0].upper;
  const liner=pieces.find(q=>name(q.mesh).startsWith('Cuff lining'));
  const g=grid(48,10),pos=g.attributes.position;
  // Replace the filled end cap with a hollow return. The two end loops
  // deliberately have no disk spanning the arm.
  replace(liner);attach(liner.mesh,g,plain(liner.mesh));
  const ribs=[.245,.32,.395].map((x,i)=>{
   const cloth=chain27([.215,.32,.37][i],16);
   chains.push({key:key+i,cloth});
   return {x,cloth,delta:cloth.nodes.map(()=>new V())};
  });
  const v=new V(),u=new V(),delta=new V(),inv=new T.Matrix4(),rel=new T.Matrix4();
  function at(x,y,z,out){
   out.set(x,y,z);
   return out.lerp(u.copy(out).applyMatrix4(rel),smooth26(.277,.376,Math.abs(x)));
  }
  updates.push(dt=>{
   const arm=upper();
   inv.copy(arm).invert();rel.multiplyMatrices(inv,s.frame);
   const local=liner.mesh.matrixWorld.clone().invert().multiply(s.frame);
   for(let i=0;i<=10;i++){
    const t=i/10,x=side*(.316+.082*t);
    for(let j=0;j<=48;j++){
     const a=j*Math.PI/24,r=.043+.012*t+.002*Math.sin(4*a+t);
     v.set(x,1.323+r*Math.cos(a),r*Math.sin(a)).applyMatrix4(local);
     pos.setXYZ(i*49+j,v.x,v.y,v.z);
    }
   }
   pos.needsUpdate=true;g.computeVertexNormals();
   for(const {x,cloth,delta} of ribs){
    const root=at(side*x,1.255,0,new V()).applyMatrix4(arm);
    const dir=new V(side*.14,-1,-.1).normalize();
    cloth.step(root,dir,dt,null);
    for(let k=0;k<cloth.nodes.length;k++){
     const d=cloth.length*k/(cloth.nodes.length-1);
     delta[k].copy(cloth.nodes[k]).sub(root);
     // Keep the underarm panel on the outside of the torso.
     if(side*delta[k].x<-.045)delta[k].x=-side*.045;
     delta[k].applyMatrix3(new T.Matrix3().setFromMatrix4(inv));
     delta[k].y+=d;
    }
   }
  });
  const a=new V(),b=new V();
  function offset(r,d,out){
   const t=Math.min(16,d*16/r.cloth.length),i=Math.min(15,Math.floor(t));
   return out.lerpVectors(r.delta[i],r.delta[i+1],t-i);
  }
  for(const q of pieces){
   if(q===liner)continue;
   const p=q.geo.attributes.position,rest=q.source.attributes.position;
   const drop=q.source.morphAttributes.position[0];
   panels.set(q.mesh,()=>{
    q.mesh.morphTargetInfluences.fill(0);
    for(let i=0;i<p.count;i++){
     const x=rest.getX(i),y=rest.getY(i),z=rest.getZ(i),d=drop.getX(i);
     at(x,y,z,v);
     if(d>0){
      const f=Math.min(2,Math.max(0,(Math.abs(x)-.245)/.075)),j=Math.min(1,Math.floor(f));
      offset(ribs[j],d,a);offset(ribs[j+1],d,b);
      delta.copy(a).lerp(b,f-j);
      // Crosswise tension keeps the three sewn columns together.
      delta.lerp(offset(ribs[1],d,a),.58);
      // Subtract the bent rest vector before adding the scene-space drape.
      at(x,y+d,z,v);v.y-=d;v.add(delta);
      const fold=Math.sin(65*(Math.abs(x)-.24)+8*d)*Math.min(1,d/.105);
      v.z+=fold*.006;
     }
     p.setXYZ(i,v.x,v.y,v.z);
    }
    p.needsUpdate=true;q.geo.computeVertexNormals();
   });
  }
 }
 return {chains,step(dt){for(const update of updates)update(dt)},
  dress(m){const update=panels.get(m);if(!update)return false;update();return true},
  dispose(){for(const remove of cleanup.reverse())remove()}};
}
