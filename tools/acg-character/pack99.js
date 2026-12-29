  prepare(cloth,cache,frame,name){
   let total=0;
   for(const {m,faces,used} of cloth){
    if(!m.visible||!m.parent.visible)continue;
    const {position:p,skinWeight:w,skinIndex:s}=m.geometry.attributes;
    total+=faces.length;
    if(total>131072||!(p.array instanceof Float32Array)||!(w.array instanceof Float32Array)||
       p.itemSize!==3||s.itemSize!==4||w.itemSize!==4||s.count!==p.count||w.count!==p.count||
       p.isInterleavedBufferAttribute||w.isInterleavedBufferAttribute||s.isInterleavedBufferAttribute||
       p.count*92+4*(used.size+1+faces.length*3)+8+128*(4+m.skeleton.bones.length)>16*1024*1024)return false;
   }
   let count=0;
   const dst=ptr+8*base,mat=ptr+24*1024*1024;
   for(const piece of cloth){
    const {m,faces,used}=piece;
    if(!m.visible||!m.parent.visible)continue;
    const {position:p,skinWeight:w,skinIndex:s}=m.geometry.attributes;
    const sk=m.skeleton;
    let bones=cache.get(sk);
    if(!bones){bones=[];cache.set(sk,bones)}
    let offset=(mat-ptr)/8;
    for(const matrix of [m.bindMatrix,m.bindMatrixInverse,m.matrixWorld,frame]){
     matrix.toArray(data,offset);offset+=16;
    }
    for(let i=0;i<sk.bones.length;i++){
     const b=bones[i]??=new THREE.Matrix4().multiplyMatrices(sk.bones[i].matrixWorld,sk.boneInverses[i]);
     b.toArray(data,offset);offset+=16;
    }
    const index=piece.stream98??=Uint32Array.from([...used,faces.length,...faces.flat()]);
    const pos=ptr+offset*8,weights=pos+p.array.byteLength,ids=weights+w.array.byteLength,idx=ids+4*s.array.length;
    const points=Math.ceil((idx+index.byteLength)/8)*8;
    const bytes=k.memory.buffer;
    new Float32Array(bytes,pos,p.array.length).set(p.array);
    new Float32Array(bytes,weights,w.array.length).set(w.array);
    new Uint32Array(bytes,ids,s.array.length).set(s.array);
    new Uint32Array(bytes,idx,index.length).set(index);
    const sleeve=/^(Balloon sleeve|Puffed cotton|Shoulder facing)/.test(name(m));
    count=k.pack(dst,ptr,count,mat,pos,weights,ids,idx,used.size,points,+sleeve);
   }
   stats.faces=count;
   pending=worker&&Atomics.load(flag,0)===0;
   input=pending?tri:spare;
   input.set(data.subarray(0,count*9));
   job=[count,360,680];
   if(pending){flag.set(job,1);Atomics.store(flag,0,1);Atomics.notify(flag,0)}
   k.refit(dst,count);
   return true;
  },
