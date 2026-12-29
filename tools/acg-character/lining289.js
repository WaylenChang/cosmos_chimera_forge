 // Preserve the measured wall spacing exactly while allowing the lining
 // to slide tangentially. Bound its rotation relative to the skinned cut.
 function lining289(x,y,guide,cut,w,gap){
  const d=new V(),normal=new V(),e=new V(),adj=new V();
  for(let it=0;it<10;it++){
   for(let k=w;k<x.length;k++){
    const i=it%2?x.length-1-k+w:k;
    if(gap[i]<1e-8)continue;
    normal.subVectors(y[i],x[i]).normalize();
    d.setScalar(0);
    for(const j of [i-w,i+w,i-1,i+1]){
     if(j>=x.length||Math.abs(i-j)===1&&Math.floor(i/w)!==Math.floor(j/w))continue;
     const len=e.subVectors(y[j],y[i]).length();
     if(len<1e-9)continue;
     const strength=Math.abs(i-j)===1?.12:.85;
     d.addScaledVector(e,strength*(len-cut[j].distanceTo(cut[i]))/len);
    }
    d.addScaledVector(normal,-normal.dot(d)).multiplyScalar(.45);
    adj.copy(normal).multiplyScalar(gap[i]).add(d).normalize();
    if(adj.dot(guide[i])>.9)y[i].copy(x[i]).addScaledVector(adj,gap[i]);
   }
  }
 }
