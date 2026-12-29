 function paired398(passes,paired=false,tension=false){
  const run=f=>fold212(draw154[f],rest[f],dirs172[f],thickness172[f],inward171[f],passes,paired,tension);
  const done=weave('line207').send398('fold',[N,inward171[1],passes,+paired,+tension],values=>{
   for(let i=0;i<N;i++){
    draw154[1][i].toArray(values,3*i);
    dirs172[1][i].toArray(values,3*N+3*i);
   }
  },()=>run(0),values=>{
   for(let i=57;i<N-57;i++)draw154[1][i].fromArray(values,i*3);
   stats330.jobs++;
  });
  if(done===false)run(0);
  if(!done)run(1);
 }
