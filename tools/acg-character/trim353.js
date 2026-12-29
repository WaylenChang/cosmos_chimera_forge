const trimStats353=window.trimStats353={piping:0,fabric:0,matrices:0,fallback:0};
function trim353(vertices,edges,pipe){
 const n=vertices.length;
 if(!n||n>cloth331.panelLimit()||edges.length>6*cloth331.panelLimit())return null;
 const buf=cloth331.memory.buffer;
 const view=k=>new Float64Array(buf,cloth331.panelBuffer(k),k===5?n:3*n);
 const x=view(0),best=view(1),rest=view(2),fixed=view(5);
 const ids=new Map(vertices.map((v,i)=>[v,i]));
 const raw=new ArrayBuffer(16*edges.length),ints=new Int32Array(raw),values=new Float64Array(raw);
 const table=new Uint8Array(buf,cloth331.edges353(),raw.byteLength),bytes=new Uint8Array(raw);
 for(let i=0;i<edges.length;i++){
  const e=edges[i],a=ids.get(pipe?e[0]:e.x),b=ids.get(pipe?e[1]:e.y);
  if(a===undefined||b===undefined)throw Error('Invalid trim topology');
  ints[4*i]=a;ints[4*i+1]=b;
  if(pipe)values[2*i+1]=e[2];
 }
 return ()=>{
  table.set(bytes);
  for(let i=0;i<n;i++){
   const q=vertices[i];
   if(pipe)q.toArray(x,3*i);
   else{
    q.x.toArray(x,3*i);q.rest.toArray(rest,3*i);fixed[i]=+q.fixed;
   }
  }
  if(pipe)trimStats353.piping++;else trimStats353.fabric++;
  if(!cloth331.fit353(n,edges.length,+pipe))return false;
  for(let i=0;i<n;i++){
   if(pipe)vertices[i].fromArray(x,3*i);
   else vertices[i].best.fromArray(best,3*i);
  }
  return true;
 };
}
