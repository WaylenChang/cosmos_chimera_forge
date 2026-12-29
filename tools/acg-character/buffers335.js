// These views never alias live mesh buffers. Only the owner of a claimed ticket
// can publish a result. The next input is written after the consumer returns.
function buffers335(n,bodyCount,sab){
 const size=16+8*(n*(6+6+24+18)+3*bodyCount+24);
 const storage=sab||new SharedArrayBuffer(size);
 if(storage.byteLength!==size)throw Error('Sleeve buffer layout');
 let offset=16;
 function take(length){
  const a=new Float64Array(storage,offset,length);
  offset+=length*8;
  return a;
 }
 const data={storage,flag:new Int32Array(storage,0,4),pre:take(6*n),prior:take(6*n),
  refs:take(24*n),out:take(6*n),dir:take(6*n),support:take(6*n),points:take(3*bodyCount),pose:take(24)};
 if(offset!==size)throw Error('Sleeve capacity');
 return data;
}
function store335(target,faces){
 const n=faces[0].length;
 for(let f=0;f<2;f++)for(let i=0;i<n;i++)faces[f][i].toArray(target,3*(f*n+i));
}
function read335(target,faces){
 const n=faces[0].length;
 for(let f=0;f<2;f++)for(let i=0;i<n;i++)faces[f][i].fromArray(target,3*(f*n+i));
}
