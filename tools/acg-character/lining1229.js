// Build a continuous inner short across the separate leg panels. The same
// skin weights carry it through hip flexion without pulling either cuff.
function hem1229(role){return role==='roen'?.632:.745}
function underShorts1229(role,y){
 return y>hem1229(role)&&y<=.942;
}
function lineShorts1229(view,role,find,cleanup,updates){
 if(role!=='roen'&&role!=='yeh_chengxi')return;
 const owner=find(role==='roen'?'Bermudas':'Trouser leg');
 if(!owner||owner.userData.wardrobeSlot!=='bottoms')throw Error('Missing shorts panel');
 const {mesh,source}=view.knees,attr=source.attributes;
 const indices=coverage.get(source)?.indices??source.index.array;
 const p=attr.position,n=attr.normal;
 const hem=hem1229(role);
 const vertices=new Map(),tri=[],pos=[],norm=[],weights=[],joints=[];
 function vertex(i){
  if(vertices.has(i))return vertices.get(i);
  const id=vertices.size;
  vertices.set(i,id);
  const y=p.getY(i),offset=.004*smooth26(hem,hem+.04,y)*(1-smooth26(.90,.942,y));
  for(let j=i*3;j<i*3+3;j++){
   pos.push(p.array[j]+n.array[j]*offset);
   norm.push(n.array[j]);
  }
  for(let j=i*4;j<i*4+4;j++){weights.push(attr.skinWeight.array[j]);joints.push(attr.skinIndex.array[j])}
  return id;
 }
 for(let k=0;k<indices.length;k+=3){
  const a=indices[k],b=indices[k+1],c=indices[k+2];
  const y=(p.getY(a)+p.getY(b)+p.getY(c))/3;
  if(!underShorts1229(role,y))continue;
  tri.push(vertex(a),vertex(b),vertex(c));
 }
 if(!tri.length||!mesh.bindMatrix.equals(owner.bindMatrix))throw Error('Short lining bind');
 const geo=new THREE.BufferGeometry();
 geo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
 geo.setAttribute('normal',new THREE.Float32BufferAttribute(norm,3));
 geo.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(joints,4));
 geo.setAttribute('skinWeight',new THREE.Float32BufferAttribute(weights,4));
 geo.setIndex(tri);
 const lining=new THREE.SkinnedMesh(geo,owner.material);
 lining.name='Short lining';lining.userData.reviewLayer='clothes';lining.userData.wardrobeSlot='bottoms';
 lining.bind(mesh.skeleton,mesh.bindMatrix);
 lining.frustumCulled=false;
 lining.visible=false;
 mesh.add(lining);
 mesh.lining1229=lining;
 updates.push(()=>{
  const active=owner.visible&&state.layer==='dressed'&&asset.outfit.get('bottoms')!=='off'&&freeMotion1229(view);
  lining.material=owner.material;
  if(lining.visible===active)return;
  lining.visible=active;
  if(mesh.visible)window.fitCoverage(mesh,state.layer==='dressed',wardrobeOptions());
 });
 cleanup.push(()=>{mesh.remove(lining);delete mesh.lining1229;geo.dispose();
  if(mesh.visible)window.fitCoverage(mesh,state.layer==='dressed',wardrobeOptions())});
}
