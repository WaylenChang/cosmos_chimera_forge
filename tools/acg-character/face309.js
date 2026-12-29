 // A negative projected lining area means the two cloth faces disagree.
 // Restore the oriented area by rotating the three thickness vectors.
 function face309(s){
  const {world:x,lining:y,fans,gap,width:w}=s;
  const a=new V(),b=new V(),cross=new V(),u=new V(),v=new V();
  function area(f){
   const {i,j,k}=f;
   return f.sign*f.axis.dot(cross.crossVectors(a.subVectors(y[j],y[i]),b.subVectors(y[k],y[i])));
  }
  function height(f){
   const {i,j,k}=f;
   return f.axis.dot(u.subVectors(y[i],x[i]).add(v.subVectors(y[j],x[j])).add(a.subVectors(y[k],x[k])))*f.scale;
  }
  const bad=[];
  for(let i=0;i<x.length;i++)for(const f of fans[i])if(f.i===i&&area(f)<0)bad.push(f);
  if(!bad.length)return;
  const saved=[new V(),new V(),new V()],grad=saved.map(()=>new V());
  for(let pass=0;pass<8;pass++)for(const f of bad){
   const prior=area(f);
   if(prior>=0)continue;
   const ids=[f.i,f.j,f.k],near=new Set();
   let denom=0;
   for(let r=0;r<3;r++){
    const i=ids[r],j=ids[(r+1)%3],k=ids[(r+2)%3];
    saved[r].copy(y[i]);
    if(i<w||gap[i]<1e-9){grad[r].setScalar(0);continue}
    const g=grad[r].crossVectors(a.subVectors(y[j],y[k]),f.axis).multiplyScalar(f.sign);
    u.subVectors(y[i],x[i]).normalize();
    g.addScaledVector(u,-g.dot(u));
    denom+=g.lengthSq();
    for(const t of fans[i])near.add(t);
   }
   if(denom<1e-16)continue;
   for(const t of near){t.before309=area(t);t.height309=height(t)}
   let accept=false;
   for(let step=1.12;step>.01;step*=.5){
    for(let r=0;r<3;r++){
     const i=ids[r];
     if(!grad[r].lengthSq())continue;
     y[i].subVectors(saved[r],x[i]).addScaledVector(grad[r],-prior*step/denom).setLength(gap[i]).add(x[i]);
    }
    if(area(f)<=prior+1e-13)continue;
    accept=true;
    for(const t of near){
     if(area(t)<Math.min(0,t.before309)-1e-14||height(t)<Math.min(0,t.height309)-1e-10){accept=false;break}
    }
    if(accept)break;
   }
   if(!accept)for(let r=0;r<3;r++)y[ids[r]].copy(saved[r]);
  }
 }
