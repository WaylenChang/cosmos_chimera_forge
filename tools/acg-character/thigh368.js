 const stats368=window.thighStats368??={builds:0,checks:0,faces:0,slow:0,trees:0,
  pressure:0,fit:0,project:0,coupled:0,walls:0,contact:0,recover:0,spread:0,write:0,trim:0};
 let ready368=false,tree368=false;
 const points368=Array.from(points),order368=[];
 function flatten368(node){
  if(node.a){for(const r of node.a)order368.push(r);return}
  flatten368(node.left);flatten368(node.right);
 }
 flatten368(root);
 const ids368=new Map(points368.map(([,v],i)=>[v,i]));
 const triangles368=new Int32Array(4*rows.length);
 for(const [i,row] of order368.entries()){
  for(let k=0;k<3;k++)triangles368[4*i+k]=ids368.get(row.p[k]);
  triangles368[4*i+3]=row.id;
 }
 function treeReady368(){
  if(!tree368){refit(root);tree368=true;stats368.trees++}
 }
 function update368(){
  tree368=ready368=false;
  if(window.baseline329||points.size>32768||rows.length>32768){
   for(const [i,v] of points)read(i,v);
   treeReady368();stats368.slow++;return;
  }
  // The worker instances have separate scratch. Re-publish the topology
  // after any remount before updating the main instance's current points.
  const mem=cloth331.memory.buffer,sk=body.skeleton;
  const matrices=sk.bones.map((b,i)=>new THREE.Matrix4().multiplyMatrices(b.matrixWorld,sk.boneInverses[i]));
  const current=skin341(body,matrices);
  const positions=new Float64Array(mem,cloth331.buf365(0),3*points.size);
  new Int32Array(mem,cloth331.buf365(1),triangles368.length).set(triangles368);
  for(let j=0;j<points368.length;j++){
   const [i,v]=points368[j];
   current(i,v).applyMatrix4(body.matrixWorld).toArray(positions,3*j);
  }
  cloth331.refit365(rows.length,points.size);
  ready368=true;stats368.builds++;
 }
 function collisions368(s){
  const ix=s.t.geo.index.array;
  if(!ready368||s.n>4674||ix.length>3*24576){
   treeReady368();stats368.slow++;return null;
  }
  const mem=cloth331.memory.buffer;
  const surface=new Float64Array(mem,cloth331.buf365(2),6*s.n);
  const faces=new Int32Array(mem,cloth331.buf365(3),4*ix.length/3);
  if(ix.length%3)throw Error('Incomplete skirt triangle');
  for(let i=0;i<s.n;i++){
   s.world[i].toArray(surface,3*i);s.lining[i].toArray(surface,3*(s.n+i));
  }
  for(let i=0,j=0;i<ix.length;i+=3,j+=4){
   if(ix[i]>=2*s.n||ix[i+1]>=2*s.n||ix[i+2]>=2*s.n)throw Error('Skirt index outside both walls');
   faces[j]=ix[i];faces[j+1]=ix[i+1];faces[j+2]=ix[i+2];
  }
  stats368.checks++;stats368.faces+=ix.length/3;
  return cloth331.check365(ix.length/3,0,0,0);
 }
