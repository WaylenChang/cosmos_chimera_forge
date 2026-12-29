 // Carry the orientation of the turned edge down from the two supported
 // faces. Reduce the restoring moment away from the heavier binding.
 const returns=[];
 if(mining)for(let r=1;r<R;r++)for(let c=6;c<=C;c++){
  const front=sheets[0][r][c],back=sheets[1][r][c];
  const span=rest[0][front.i].distanceTo(rest[1][back.i]);
  const gain=smooth26(5,C,c);
  returns.push({r,c,front,back,span,gain});
 }
 const widthAxis=new V(),targetSpan=new V();
 function returnEdge(){
  for(const {r,c,front,back,span,gain} of returns){
   d.subVectors(front.x,back.x);
   widthAxis.subVectors(sheets[0][0][c].x,sheets[1][0][c].x);
   widthAxis.y*=1-.85*smooth26(0,6,r);
   widthAxis.normalize();
   targetSpan.copy(widthAxis).multiplyScalar(span);
   correction.subVectors(d,targetSpan).multiplyScalar(.057*gain);
   const width=d.length();
   if(width>span)correction.addScaledVector(d,.16*gain*(width-span)/width);
   front.x.sub(correction);back.x.add(correction);
  }
 }
