 // A separate double-sided inset for each ring. The boundary vertices
 // inherit the exact lining skin, including changes after side pressure.
 // No seam length is prescribed and no force is applied to the pleats.
 const joins419=[];
 function drop419(){
  for(const {mesh} of joins419){
   mesh.parent?.remove(mesh);
   mesh.geometry.dispose();
   mesh.material.dispose();
  }
  joins419.length=0;
 }
 cleanup.push(drop419);
 function bindPleats419(active){
  drop419();
  for(const [part,count] of [['Red skirt',22],['Over skirt',20]]){
   const cuts=active.filter(t=>t.m.userData.studyPart===part&&/^Knife_pleat/.test(t.m.name)&&t.geo.attributes.position.count===570);
   if(!cuts.length)continue;
   const theta=t=>{
    const p=t.geo.userData.cut156;
    return Math.atan2(p.getX(7),p.getZ(7));
   };
   cuts.sort((a,b)=>theta(a)-theta(b));
   if(cuts.length!==count)throw Error('Incomplete pleat ring '+part+' '+cuts.length);
   const owner=cuts[0].m,rows=19,slots=2*rows*count;
   const g=new THREE.BufferGeometry(),index=[],links=[];
   const pos=new THREE.BufferAttribute(new Float32Array(slots*3),3);
   const ids=new THREE.BufferAttribute(new Uint16Array(slots*4),4);
   const weights=new THREE.BufferAttribute(new Float32Array(slots*4),4);
   for(let i=0;i<count;i++){
    const left=cuts[i],right=cuts[(i+1)%count];
    const start=links.length;
    for(let r=0;r<rows;r++){
     const k=start+r*2;
     if(r)index.push(k-2,k-1,k,k,k-1,k+1);
     for(let j=0;j<2;j++){
      const t=j?right:left,a=t.geo.attributes,at=285+15*r+(j?0:14);
      if(t.m.skeleton!==owner.skeleton||!t.m.bindMatrix.equals(owner.bindMatrix))throw Error('Incompatible pleat bind');
      ids.copyAt(k+j,a.skinIndex,at);
      weights.copyAt(k+j,a.skinWeight,at);
      links.push([a.position,at]);
     }
    }
   }
   g.setAttribute('position',pos);g.setAttribute('skinIndex',ids);
   g.setAttribute('skinWeight',weights);g.setIndex(index);
   const mat=owner.material.clone();
   mat.side=THREE.DoubleSide;mat.transparent=false;mat.opacity=1;
   mat.color.multiplyScalar(.79);
   const mesh=new THREE.SkinnedMesh(g,mat);
   mesh.name='Pleat_inset419_'+part;mesh.frustumCulled=false;
   mesh.userData={studyPart:part,wardrobeSlot:'bottoms',reviewLayer:owner.userData.reviewLayer};
   mesh.bind(owner.skeleton,owner.bindMatrix);
   owner.add(mesh);
   joins419.push({mesh,links,pos});
  }
 }
 function updatePleats419(){
  for(const {mesh,links,pos} of joins419){
   for(let i=0;i<links.length;i++)pos.copyAt(i,links[i][0],links[i][1]);
   pos.needsUpdate=true;
   mesh.geometry.computeVertexNormals();
  }
 }
