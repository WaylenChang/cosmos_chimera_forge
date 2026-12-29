// One row per distinct blend on the two faces, including each lining.
// The outer and inner attributes are written in the sleeve lane itself.
function sleeveLayout413(panels,n){
 const slots=new Map(),ids=new Uint32Array(n*4);
 for(let f=0;f<2;f++){
  const {position:p,refs}=panels[f];
  if(p.count!==2*n||p.itemSize!==3||p.normalized||!(p.array instanceof Float32Array)||
     refs.length!==2*n)throw Error('Unexpected sleeve layout');
  for(let i=0;i<2*n;i++){
   const ref=refs[i];
   if(!slots.has(ref))slots.set(ref,slots.size);
   ids[f*2*n+i]=slots.get(ref);
  }
 }
 const rows=[...slots.keys()];
 const transforms=new Float64Array(new SharedArrayBuffer(rows.length*25*8));
 const positions=new Float32Array(new SharedArrayBuffer(12*n*4));
 return {ids,transforms,positions,send(){
  for(let i=0;i<rows.length;i++){
   rows[i].m.toArray(transforms,i*25);
   rows[i].inv.toArray(transforms,i*25+16);
  }
  for(let f=0;f<2;f++)positions.set(panels[f].position.array,6*n*f);
  transfer413.compact+=rows.length;transfer413.expanded+=4*n;
 },publish(){
  for(let f=0;f<2;f++)panels[f].position.array.set(positions.subarray(6*n*f,6*n*(f+1)));
  transfer413.write+=4*n;
 }};
}

function sleeveBatch413(config,n){
 const {ids413:ids,transforms413:transforms,positions413:positions}=config;
 if(ids.length!==4*n||transforms.length%25||positions.length!==12*n)throw Error('Sleeve buffer shape');
 const frames=Array.from({length:transforms.length/25},(_,i)=>({
  m:{elements:transforms.subarray(25*i,25*i+16)},
  inv:{elements:transforms.subarray(25*i+16,25*i+25)}
 }));
 const panels=[0,1].map(f=>({
  refs:Array.from(ids.subarray(2*n*f,2*n*(f+1)),j=>{
   if(!frames[j])throw Error('Invalid sleeve reference');
   return frames[j];
  }),
  p:Array.from({length:n},()=>new THREE.Vector3()),
  position:new THREE.BufferAttribute(positions.subarray(6*n*f,6*n*(f+1)),3)
 }));
 const a=new THREE.Vector3(),b=new THREE.Vector3(),c=new THREE.Vector3();
 return {panels,finish(draw,dirs){
  for(let f=0;f<2;f++){
   const panel=panels[f];
   for(let i=0;i<n;i++)panel.p[i].fromBufferAttribute(panel.position,i).applyMatrix4(panel.refs[i].m);
   write391(panel,draw[f],dirs[f],config.thickness413[f],a,b,c);
  }
 }};
}
