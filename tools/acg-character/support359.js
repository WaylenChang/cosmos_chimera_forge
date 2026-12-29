  const {api}=weave('line207');
  const base=14*N,buf=new Float64Array(api.memory.buffer,api.pose359(),base+40+3*ids172.length);
  origin.toArray(buf,base);axis.toArray(buf,base+3);buf[base+6]=inv;
  let n=0;
  for(let j=0;j<32;j++){
   buf[base+7+j]=n;
   for(const point of bins172[j])point.toArray(buf,base+40+3*n++);
  }
  buf[base+39]=n;
  for(let f=0;f<2;f++){
   buf.set(thickness172[f],(12+f)*N);
   for(let i=0;i<N;i++)draw154[f][i].toArray(buf,3*(f*N+i));
  }
  if(!api.support359(...inward171))throw Error('Degenerate sleeve basis');
  for(let f=0;f<2;f++)for(let i=0;i<N;i++){
   draw154[f][i].fromArray(buf,3*(f*N+i));
   dirs172[f][i].fromArray(buf,3*((2+f)*N+i));
  }
