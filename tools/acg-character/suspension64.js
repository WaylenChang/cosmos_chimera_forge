// Group trim and payload with their moving support. Dimensions below are mm.
function suspension64(meshes,role,parts,updates,cleanup){
 const T=THREE,V=T.Vector3,M=T.Matrix4,groups=new Map();
 function add(m,id,xyz,axis,rate,limit,shift=[0,0,0],fade=0){
  const pivot=new V(...xyz).multiplyScalar(.001);
  if(!groups.has(id))groups.set(id,{pivot,axis:new V(...axis).normalize(),rate,limit,pieces:[],nearest:Infinity});
  const set=groups.get(id),src=m.geometry,g=src.clone(),p=g.attributes.position;
  const part=parts.find(q=>q.mesh===m);
  if(part)part.geo=g;
  m.geometry=g;
  cleanup.push(()=>{if(part)part.geo=src;if(m.geometry===g)m.geometry=src;g.dispose()});
  const pos=new V(),delta=new V(...shift).multiplyScalar(.001),weights=[];
  for(let i=0;i<p.count;i++){
   pos.fromBufferAttribute(p,i);
   const dist=pos.distanceTo(pivot);
   if(dist<set.nearest){
    set.nearest=dist;set.support=m;set.vertex=i;
   }
   const w=fade?smooth26(0,fade,1000*dist):1;
   weights.push(w);
   pos.addScaledVector(delta,w);
   p.setXYZ(i,pos.x,pos.y,pos.z);
  }
  set.pieces.push({g,rest:p.clone(),weights});
 }
 for(const m of meshes){
  if(!m.isSkinnedMesh||!m.geometry.drawRange.count)continue;
  const n=m.userData.name||m.name,b=n.split('.')[0],slot=m.userData.wardrobeSlot;
  const box=new T.Box3().setFromBufferAttribute(m.geometry.attributes.position),c=box.getCenter(new V());
  const side=Math.sign(c.x),down=[0,-1,0],top=[c.x*1000,box.max.y*1000,c.z*1000];
  if(role==='roen'){
   if(slot==='outer'&&/^(Cord|Crimp)$/.test(b))add(m,'cord'+side,[73*side,1365,126],down,18,.19,[0,0,9],42);
   if(b==='Zip pull')add(m,n,top,down,26,.21);
   if(slot==='pack'&&/^(Lanyard|Puzzle|Tile)$/.test(b))add(m,'cube',[-232,1168,-138],down,15,.12,[-9,0,-6],65);
   if(slot==='pack'&&b==='Tag')add(m,n,top,down,22,.14);
  }
  if(role==='yeh_chengxi'){
   if(b==='Scarf tail')add(m,n,[side*19,1275,157],down,14,.16,[0,0,4],73);
   if(b==='Wrist tie')add(m,'wrist'+side,[side*440,1357,23],[side,0,0],21,.18,undefined,35);
   if(slot==='bottoms'&&/^(Case|Dial|Compass rose|Needle|Pivot|Wind rose|Bezel|Bail)$/.test(b))
    add(m,'compass',[-74,913,117],down,17,.125,[0,0,10],12);
   if(slot==='pack'&&/^(Netting|Satchel|Crystal|Refraction|Snap hook)$/.test(b))
    add(m,'pouch',[-178,1121,100],down,19,.09,undefined,55);
   if(slot==='pack'&&b==='Tie end')add(m,n,top,down,17,.16,undefined,24);
  }
  if(role==='amemori_sumiha'){
   if(slot==='ear'&&/^(Braided drop|Tip)$/.test(b))add(m,'ear'+side,[83*side,1475,17],[0,-.82,.57],17,.21);
   if(slot==='hat'&&['Brocade.003','Gold thread','Ribbon binding.003'].includes(n))
    add(m,'ribbon',[-125,1614,60],down,15,.15,undefined,85);
   if(slot==='middle'&&/^(Fringe|Silk gleam|Tassel cord|Ferrule)$/.test(b)){
    const right=c.x>.04;
    add(m,'fringe'+right,[right?32:14,1132,114],down,16,.14,undefined,49);
   }
   if(slot==='pack'&&/^(Lantern|Dapple|Holder)$/.test(b))
    add(m,'lantern'+side,[side*205,1177,-165],down,18,.09,[-side*8,0,-28],56);
   if(slot==='bottoms'){
    if(/^(Game strap|Game strap cord|Pocket game ivory|Pocket game shell|Key|D pad|Screen|Tab)$/.test(b))
     add(m,'console',[-110,1090,106],down,19,.075,[24,0,30],136);
    if(n==='Prayer slip')add(m,n,[101,1076,100],down,15,.11,[10,0,56],122);
    if(b==='Pennant')add(m,n,[163,1061,-92],down,14,.09,undefined,170);
    if(/^(Front banner|Banner trim|Embroidered crest|Footer|Thread)$/.test(b))
     add(m,'banner',[36,1077,112],down,19,.046,undefined,135);
   }
  }
 }
 for(const set of groups.values()){
  const {support:m,vertex:i,pivot,axis,rate,limit,pieces}=set;
  const {skinIndex,skinWeight}=m.geometry.attributes,skin=m.skeleton;
  const frame=new M(),bone=new M(),speed=new V(),angle=new V(),q=new T.Quaternion(),v=new V();
  set.angle=angle;let last,velocity;
  updates.push(dt=>{
   frame.elements.fill(0);
   for(let k=0;k<4;k++){
    const j=skinIndex.array[4*i+k],w=skinWeight.array[4*i+k];
    if(!w)continue;
    bone.multiplyMatrices(skin.bones[j].matrixWorld,skin.boneInverses[j]);
    for(let a=0;a<16;a++)frame.elements[a]+=bone.elements[a]*w;
   }
   // A short lever samples angular as well as translational motion in world space.
   const point=pivot.clone().addScaledVector(axis,.045).applyMatrix4(frame);
   const reset=!last||dt<0||point.distanceTo(last)>.35;
   if(reset){speed.setScalar(0);angle.setScalar(0);velocity=null}
   else if(dt>1e-5){
    const vel=point.clone().sub(last).divideScalar(dt);
    const acc=vel.clone().sub(velocity||vel).divideScalar(dt).clampLength(0,38);
    velocity=vel;
    const load=new V(0,-9.81,0).addScaledVector(vel,-2.4).addScaledVector(acc,-.64);
    load.applyMatrix3(new T.Matrix3().setFromMatrix4(frame.invert()));
    const torque=axis.clone().cross(load).multiplyScalar(5.8);
    const steps=Math.ceil(dt*120),h=dt/steps;
    for(let j=0;j<steps;j++){
     speed.addScaledVector(torque,h).addScaledVector(angle,-rate*rate*h).multiplyScalar(Math.exp(-1.26*rate*h));
     angle.addScaledVector(speed,h).clampLength(0,limit);
    }
   }
   last=point;
   q.setFromAxisAngle(angle.clone().normalize(),angle.length());
   for(const {g,rest,weights} of pieces){
    const p=g.attributes.position;
    for(let j=0;j<p.count;j++){
     v.fromBufferAttribute(rest,j).sub(pivot).applyQuaternion(q).add(pivot);
     const w=weights[j];
     p.setXYZ(j,v.x*w+rest.getX(j)*(1-w),v.y*w+rest.getY(j)*(1-w),v.z*w+rest.getZ(j)*(1-w));
    }
    p.needsUpdate=true;g.computeVertexNormals();g.computeBoundingSphere();
   }
  });
 }
 return groups;
}

