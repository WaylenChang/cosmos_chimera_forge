  accessories(pieces,matrices,groups94){
   const base=1048576;
   let layout=this.layout;
   if(!layout||layout.pieces!==pieces||layout.parts.some(r=>r.visible!==r.piece.m.visible||
        r.ids!==groups94(r.piece)||r.skin!==r.piece.m.skeleton)){
    const parts=[],skeletons=new Map();
    let n=0,groups=0;
    for(const piece of pieces){
     const {m,p}=piece;
     const record={piece,skin:m.skeleton,ids:groups94(piece),visible:m.visible};
     parts.push(record);
     if(!m.visible)continue;
     record.start=n;n+=p.count;
    }
    let next=5*n;
    for(const r of parts)if(r.visible){
     const {piece,skin,ids}=r;
     const {skinIndex:s,skinWeight:w}=piece.g.attributes;
     if(!skeletons.has(skin)){skeletons.set(skin,next);next+=16*skin.bones.length}
     const bind=next;next+=16;r.bind=bind;
     r.part=next;next+=17;
     r.map=new Uint32Array(ids.length);
     const used=new Map();
     for(let i=0;i<ids.length;i++){
      const id=ids[i];
      if(!used.has(id)){
       const pos=base+42*groups++;
       if(pos+42>data.length)return false;
       data[pos]=skeletons.get(skin);data[pos+1]=bind;
       for(let j=0;j<4;j++){
        data[pos+2+j]=s.array[i*4+j];data[pos+6+j]=w.array[i*4+j];
       }
       used.set(id,pos+10);
      }
      r.map[i]=used.get(id);
     }
    }
    if(next>base-2)return false;
    layout=this.layout={pieces,parts,skeletons,groups,n};
    stats.groups=groups;stats.vertices=n;
   }
   for(const [sk,offset] of layout.skeletons){
    let bones=matrices.get(sk);
    if(!bones){bones=[];matrices.set(sk,bones)}
    for(let i=0;i<sk.bones.length;i++){
     const b=bones[i]??=new THREE.Matrix4().multiplyMatrices(sk.bones[i].matrixWorld,sk.boneInverses[i]);
     b.toArray(data,offset+16*i);
    }
   }
   for(const r of layout.parts)if(r.visible)r.piece.m.bindMatrix.toArray(data,r.bind);
   data[base-2]=data[base-1]=0;
   run(101,layout.groups);
   if(data[base-2]||data[base-1])return false;
   const pivot=new THREE.Vector3();
   for(const r of layout.parts){
    const {g,p,rest,normal,group:a,fade}=r.piece;
    rest.set(p.array);normal.set(g.attributes.normal.array);
    if(!r.visible)continue;
    const j=r.part;
    a.origin.toArray(data,j);a.q.toArray(data,j+3);
    data[j+7]=a.top;data[j+8]=fade||0;data[j+9]=a.tail?.joint||0;
    if(a.tail){
     pivot.copy(a.tail.pivot).sub(a.origin).applyQuaternion(a.q).add(a.origin);
     pivot.toArray(data,j+10);a.tail.q.toArray(data,j+13);
    }
    const src=p.array;
    let i=5*r.start;
    for(let v=0;v<p.count;v++){
     data[i++]=src[3*v];data[i++]=src[3*v+1];data[i++]=src[3*v+2];
     data[i++]=r.map[v];data[i++]=j;
    }
   }
   run(0,layout.n);
   stats.matrixBatches++;
   return true;
  },
