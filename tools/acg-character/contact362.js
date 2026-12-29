const api362=new WebAssembly.Instance(new WebAssembly.Module(
 Uint8Array.from(atob('BINARY362'),c=>c.charCodeAt(0))),{env:{hypot2:Math.hypot,hypot3:Math.hypot,angle:Math.atan2}}).exports;
function projector362(nodes,links,columns){
 const index=new Map(nodes.map((q,i)=>[q,i]));
 if(nodes.length!==10*columns||links.length>4096||![3,8,32].includes(columns))throw Error('Waist layout');
 const cut=new ArrayBuffer(24*links.length),ids=new Int32Array(cut),values=new Float64Array(cut);
 for(const [i,q] of nodes.entries()){
  if(q.pin!==(i<columns)||q.inv!==undefined||q.r!==Math.floor(i/columns))throw Error('Waist pin layout');
 }
 for(const [i,e] of links.entries()){
  if(!index.has(e.a)||!index.has(e.b)||e.compression!==undefined)throw Error('Waist topology');
  ids[i*6]=index.get(e.a);ids[i*6+1]=index.get(e.b);
  values[3*i+1]=e.len;values[3*i+2]=e.gain;
 }
 const mem=api362.memory.buffer;
 const positions=new Float64Array(mem,api362.waist351(0),3*nodes.length);
 const edges=new Uint8Array(mem,api362.waist351(1),cut.byteLength),bytes=new Uint8Array(cut);
 const state=new Float64Array(mem,api362.buffer362(0),19*nodes.length);
 const matrices=new Float64Array(mem,api362.buffer362(1),48);
 const fields=new Float32Array(mem,api362.buffer362(2),8320);
 const stats=window.waistStats351??={passes:0,prepared:0,shared:0,loads:0,substeps:0,slips:0};
 return (legs,phase,h,red,closed,support,step)=>{
  const gap=red?.009:closed?.016:columns===8?.025:0;
  const slip=!!nodes[columns].slip322;
  if(!step)edges.set(bytes);
  if(gap)legs.export362(matrices,step?null:fields);
  for(let i=0;i<nodes.length;i++){
   const q=nodes[i];
   q.x.toArray(positions,3*i);
   if(i<columns)continue;
   const j=19*i,base=!red&&closed?support[step]?.[i]:null;
   q.target.toArray(state,j);
   state[j+3]=Math.abs(q.end.y-q.start.y)/.065;
   state[j+4]=+!!base;
   if(base){base.toArray(state,j+5);if(slip)base.velocity322.toArray(state,j+8)}
  }
  api362.project362(links.length,columns,nodes.length,phase,gap,+slip,h);
  for(let i=columns;i<nodes.length;i++){
   const q=nodes[i],j=19*i;
   q.x.fromArray(positions,3*i);
   q.loaded318=!!state[j+11];
   if(q.loaded318)stats.loads++;
   if(slip&&q.loaded318){
    const s=q.slip322;
    s.load=state[j+12];s.normal.fromArray(state,j+13);s.base.fromArray(state,j+16);
    stats.slips++;
   }
   if(red){
    const point=q.x.clone();
    point.velocity322=new THREE.Vector3().subVectors(q.x,q.last).multiplyScalar(1/h);
    (support[step]??=[])[i]=point;
   }
  }
  stats.passes+=6;stats.substeps++;
 };
}
