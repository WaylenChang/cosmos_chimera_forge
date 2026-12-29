 const kernel=new WebAssembly.Module(Uint8Array.from(atob("BINARY169"),c=>c.charCodeAt(0)));
 const api=new WebAssembly.Instance(kernel).exports;
 const solve169=faces.map((face,f)=>{
  const count=face.length,buf=new Float64Array(api.memory.buffer,api.buffer(f),12*count+10*W+9+2*H+15);
  let offset=3*count;
  for(const term of terms161){buf.set(term.shape,offset);offset+=W}
  for(const term of terms161)buf[offset++]=term.weight;
  buf.set(targets161[f],offset);offset+=H;
  for(let i=0;i<H;i++)buf[offset++]=smooth26(7,19,i);
  for(let i=0;i<count;i++){
   const q=smoothers[f*count+i];
   buf[offset++]=q.u;buf[offset++]=q.v;
  }
  const plane=offset,bias=plane+3*count,bound=bias+3*count,pad=bound+count,arm=pad+W;
  for(let i=0;i<W;i++)buf[pad+i]=.007+.002*(1-smooth26(0,6,i));
  buf[arm+14]=areas162[f];
  if(arm+15!==buf.length)throw Error('Sleeve kernel layout');
  const v=new V();
  return {buf,upload(){
   for(let i=0;i<count;i++){
    const pt=rest[f][i],q=planes162[f][i];
    q.toArray(buf,plane+3*i);buf[bound+i]=q.bound;
    v.set(0,pt.y-1.32,pt.z).transformDirection(panels[f].refs[i].m).toArray(buf,bias+3*i);
   }
   for(const seg of segments){
    const j=arm+7*seg.i;
    seg.origin.toArray(buf,j);seg.axis.toArray(buf,j+3);buf[j+6]=seg.inv;
   }
  }};
 });
 function upload169(){for(const part of solve169)part.upload()}
 function balance169(){
  for(let f=0;f<2;f++)for(let i=0;i<faces[f].length;i++)faces[f][i].toArray(solve169[f].buf,i*3);
  api.balance();
  for(let f=0;f<2;f++)for(let i=0;i<faces[f].length;i++)faces[f][i].fromArray(solve169[f].buf,i*3);
 }
