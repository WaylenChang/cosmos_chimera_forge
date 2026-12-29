 // Evaluate the final lining, including the binding. Reject newly collapsed
 // triangles individually so a gain elsewhere cannot hide a new inversion.
 function protected238(depth){
  const a=new V(),b=new V(),n=new V(),d=new V(),e=new V(),m=new V();
  for(let f=0;f<2;f++){
   const g=thickness172[f];
   function quality(p,u,i,j,k){
    a.subVectors(p[j],p[i]);b.subVectors(p[k],p[i]);
    n.crossVectors(a,b);
    const area=n.length();
    if(!(area>1e-12))return 7;
    n.divideScalar(area);
    d.copy(u[i]).multiplyScalar(g[i]);
    e.copy(d).addScaledVector(u[j],g[j]).addScaledVector(u[k],g[k]);
    const gap=inward171[f]*n.dot(e)/(g[i]+g[j]+g[k]);
    a.sub(d).addScaledVector(u[j],g[j]);b.sub(d).addScaledVector(u[k],g[k]);
    return (gap<.5?1:0)|(gap<0?2:0)|(m.crossVectors(a,b).dot(n)<0?4:0);
   }
   function loss(i,j,k){
    const now=quality(draw154[f],dirs172[f],i,j,k);
    return now&&(now&~quality(saved206[f],lining206[f],i,j,k));
   }
   for(let r=0;r<depth;r++)for(let c=0;c<W-1;c++){
    const i=r*W+c;
    if(loss(i,i+1,i+W+1)||loss(i,i+W+1,i+W))return false;
   }
  }
  return true;
 }
