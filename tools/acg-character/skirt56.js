// Apply a shared side pressure to the skirt, pleats and their trim. The
// contact map lives in world space. Each mesh receives its own skin inverse.
function skirt56(view,meshes,parts,cleanup){
 const V=THREE.Vector3, M=THREE.Matrix4;
 const targets=meshes.filter(m=>m.isSkinnedMesh&&m.userData.wardrobeSlot==='bottoms').map(m=>{
  const source=m.geometry,geo=source.clone();
  m.geometry=geo;
  cleanup.push(()=>{if(m.geometry===geo)m.geometry=source;geo.dispose()});
  return {m,source,geo,dirty:false};
 });
 const N=80,step=.009,field=new Float32Array(2*N*N);
 const v=new V(),center=new V(),inv=new M(),temp=new M(),shift=new V();
 return ()=>{
  const live=['chr_idle','chr_walk','chr_run'].includes(view.clip?.name)&&sleeveCycle47.has(view);
  for(const t of targets)if(t.dirty){
   t.geo.attributes.position.copyArray(t.source.attributes.position.array);
   t.geo.attributes.position.needsUpdate=true;
   if(!live)t.geo.computeVertexNormals();
   t.dirty=false;
  }
  if(!live)return;
  view.bones.get('Hips').getWorldPosition(center);
  field.fill(.45);
  for(const q of parts){
   if(!q.binding||!q.mesh.visible)continue;
   const side=q.key==='Left'?1:-1,start=side>0?N*N:0;
   const world=q.upper(),pos=q.geo.attributes.position;
   for(let i=57*5;i<2337;i++){
    if(i%57<6)continue;
    v.fromBufferAttribute(pos,i).applyMatrix4(world).sub(center);
    const y=v.y/step+28,z=v.z/step+40,x=side*v.x;
    if(y>64||x>.30||x<.055)continue;
    for(let j=Math.max(0,Math.ceil(y-4));j<=Math.min(N-1,y+4);j++)
     for(let k=Math.max(0,Math.ceil(z-4));k<=Math.min(N-1,z+4);k++){
      const at=start+j*N+k;
      field[at]=Math.min(field[at],x-.015+.0011*((j-y)**2+(k-z)**2));
     }
   }
  }
  const matrices=new Map();
  for(const t of targets){
   const {m,geo}=t;
   if(!m.visible||m.geometry!==geo)continue;
   const running=view.clip.name==='chr_run';
   if(running&&!/^Waist_sling/.test(m.name))continue;
   const pennant=/^Pennant/.test(m.name);
   const {position:p,skinWeight:w,skinIndex:ids}=geo.attributes;
   let bones=matrices.get(m.skeleton);
   if(!bones){
    bones=m.skeleton.bones.map((bone,i)=>new M().multiplyMatrices(bone.matrixWorld,m.skeleton.boneInverses[i]));
    matrices.set(m.skeleton,bones);
   }
   for(let i=0;i<p.count;i++){
    m.boneTransform(i,v.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).sub(center);
    const side=v.x>0?1:-1,x=Math.abs(v.x);
    if(x<.075)continue;
    const y=v.y/step+28,z=v.z/step+40,j=Math.floor(y),k=Math.floor(z);
    if(j<0||j>=N-1||k<0||k>=N-1)continue;
    const a=(side>0?N*N:0)+j*N+k,b=y-j,c=z-k;
    const bound=(1-b)*((1-c)*field[a]+c*field[a+1])+b*((1-c)*field[a+N]+c*field[a+N+1]);
    // Allow the loose side pennant to yield before the heavier pleats.
    const depth=x-bound+(pennant?.023:0);
    if(depth<=-.012)continue;
    const push=Math.min(running?.028:pennant?.105:.087,Math.max(0,x-(pennant?.071:.077)),depth>.012?depth:(depth+.012)**2/.048);
    if(push<=0)continue;
    inv.elements.fill(0);
    for(let n=4*i;n<4*i+4;n++){
     if(!w.array[n])continue;
     const mat=bones[ids.array[n]].elements;
     for(let l=0;l<16;l++)inv.elements[l]+=mat[l]*w.array[n];
    }
    inv.multiply(m.bindMatrix);
    temp.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);
    inv.premultiply(temp);
    if(Math.abs(inv.determinant())<1e-6)throw Error('Invalid skirt skin transform');
    inv.invert();
    shift.fromArray(inv.elements).multiplyScalar(-side*push);
    v.fromBufferAttribute(p,i).add(shift);
    p.setXYZ(i,v.x,v.y,v.z);
    t.dirty=true;
   }
   if(t.dirty){p.needsUpdate=true;geo.computeVertexNormals()}
  }
 };
}
