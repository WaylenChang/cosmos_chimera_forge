function waist351(nodes,links,columns){
 if(nodes.length>512||links.length>4096)throw Error('Waist capacity');
 const index=new Map(nodes.map((q,i)=>[q,i]));
 const cut=new ArrayBuffer(24*links.length),ids=new Int32Array(cut),values=new Float64Array(cut);
 for(const [i,q] of nodes.entries()){
  if(q.pin!==(i<columns)||q.inv!==undefined)throw Error('Waist pin layout');
 }
 for(const [i,e] of links.entries()){
  if(!index.has(e.a)||!index.has(e.b)||e.compression!==undefined)throw Error('Waist topology');
  ids[i*6]=index.get(e.a);ids[i*6+1]=index.get(e.b);
  values[3*i+1]=e.len;values[3*i+2]=e.gain;
 }
 const buf=cloth331.memory.buffer;
 const positions=new Float64Array(buf,cloth331.waist351(0),3*nodes.length);
 const edges=new Uint8Array(buf,cloth331.waist351(1),cut.byteLength),bytes=new Uint8Array(cut);
 const stats=window.waistStats351??={passes:0,prepared:0,shared:0,rows:0};
 return pass=>{
  if(!pass)edges.set(bytes);
  for(let i=0;i<nodes.length;i++)nodes[i].x.toArray(positions,3*i);
  cloth331.project351(links.length,columns,nodes.length,pass%2);
  for(let i=columns;i<nodes.length;i++)nodes[i].x.fromArray(positions,3*i);
  stats.passes++;
 };
}
