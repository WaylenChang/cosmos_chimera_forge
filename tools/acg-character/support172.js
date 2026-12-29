 // Project shell clearance with the actual skinned upper arm. Keep each
 // sewn cross-section together so contact cannot stretch either grain line.
 const body172=view.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 const attr172=(body172.geometry.fittingSource||body172.geometry).attributes;
 const ids172=[];
 for(let i=0;i<attr172.position.count;i++){
  let best=0;
  for(let k=1;k<4;k++)if(attr172.skinWeight.array[4*i+k]>attr172.skinWeight.array[4*i+best])best=k;
  if(body172.skeleton.bones[attr172.skinIndex.array[4*i+best]].name===side+'UpperArm')ids172.push(i);
 }
 if(!ids172.length)throw Error('Missing upper arm surface');
 const bins172=Array.from({length:32},()=>[]);
 const samples172=ids172.map(()=>new V());
 const station172=new V(),reaction172=new V();
 const shift172=Array.from({length:W},()=>new V());
 const dirs172=rest.map(face=>face.map(()=>new V()));
 const temp172=rest[0].map(()=>new V());
 const thickness172=rest.map((face,f)=>face.map((p,i)=>
  p.distanceTo(new V().fromBufferAttribute(silk[f].source.attributes.position,i+N))+loft156(Math.floor(i/W),i%W)));
 function normals172(){
  for(let f=0;f<2;f++){
   const field=dirs172[f];
   for(let i=0;i<N;i++){
    lining171(f,Math.floor(i/W),i%W,i);
    field[i].copy(u).normalize();
   }
   // Filter direction only. Renormalise before applying the cut gauge.
   for(let pass=0;pass<3;pass++){
    for(let i=W;i<N-W;i++){
     const q=temp172[i].copy(field[i]).multiplyScalar(2).add(field[i-W]).add(field[i+W]);
     if(i%W)q.add(field[i-1]);
     if(i%W<W-1)q.add(field[i+1]);
    }
    for(let i=W;i<N-W;i++)if(temp172[i].lengthSq()>1e-12)field[i].copy(temp172[i]).normalize();
   }
  }
 }
 function support172(){
  normals172();
  const {origin,axis,inv}=segments[0];
  for(const bin of bins172)bin.length=0;
  for(let k=0;k<ids172.length;k++){
   const v=samples172[k];
   body172.boneTransform(ids172[k],v.fromBufferAttribute(attr172.position,ids172[k])).applyMatrix4(body172.matrixWorld).sub(origin);
   const t=v.dot(axis)*inv;
   if(t<0||t>=1)continue;
   v.addScaledVector(axis,-t);
   bins172[Math.floor(32*t)].push(v);
  }
  for(let c=0;c<W;c++){
   const correction=shift172[c].setScalar(0);
   for(let f=0;f<2;f++)for(let i=c;i<N;i+=W){
    const v=station172.copy(draw154[f][i]).addScaledVector(dirs172[f][i],thickness172[f][i]).sub(origin);
    const t=v.dot(axis)*inv;
    if(t<=.09||t>=.86)continue;
    v.addScaledVector(axis,-t);
    const radius=v.length();
    if(radius>.065||radius<.001)continue;
    v.divideScalar(radius);
    let outer=0;
    const b=Math.floor(t*32);
    for(let j=b-1;j<=b+1;j++)for(const p of bins172[j]){
     const dot=p.dot(v);
     if(dot>outer&&dot*dot>.976*p.lengthSq())outer=dot;
    }
    const limit=Math.min(.004,(outer+.0008-radius)*smooth26(.09,.23,t)*(1-smooth26(.72,.86,t)));
    if(limit>0&&limit*limit>correction.lengthSq())correction.copy(v).multiplyScalar(limit);
   }
  }
  for(let c=0;c<W;c++){
   reaction172.copy(shift172[c]).multiplyScalar(.6)
    .addScaledVector(shift172[Math.max(0,c-1)],.2).addScaledVector(shift172[Math.min(W-1,c+1)],.2);
   for(const face of draw154)for(let i=c;i<N;i+=W)face[i].add(reaction172);
  }
 }
