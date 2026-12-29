 // Reorient a lining vertex only if every incident triangle preserves its
 // signed wall class and the inner wall remains consistently oriented.
 function orient291(s){
  const {world:x,lining:y,pattern:p,innerCut:q,gap}=s;
  const ab=new V(),ac=new V(),n=new V(),v=new V(),g=new V(),target=new V();
  function face(points,i,j,k){
   return n.crossVectors(ab.subVectors(points[j],points[i]),ac.subVectors(points[k],points[i])).normalize();
  }
  if(!s.fans){
   const ix=s.t.geo.index.array;
   s.fans=x.map(()=>[]);
   for(let h=0;h<ix.length;h+=3){
    const i=ix[h],j=ix[h+1],k=ix[h+2];
    if(Math.max(i,j,k)>=x.length)continue;
    g.subVectors(q[i],p[i]).add(v.subVectors(q[j],p[j])).add(v.subVectors(q[k],p[k]));
    const sign=Math.sign(g.dot(face(p,i,j,k)));
    if(!sign)continue;
    const f={i,j,k,sign,axis:new V(),scale:1/(gap[i]+gap[j]+gap[k])};
    s.fans[i].push(f);s.fans[j].push(f);s.fans[k].push(f);
   }
  }
  const old=new V(),best=new V(),ray=new V();
  function loss(fan,init){
   let error=0;
   for(const f of fan){
    const {i,j,k,axis,scale,sign}=f;
    const z=axis.dot(g.subVectors(y[i],x[i]).add(v.subVectors(y[j],x[j])).add(v.subVectors(y[k],x[k])))*scale;
    const det=sign*axis.dot(face(y,i,j,k));
    const mask=(z<.5?1:0)|(z<0?2:0)|(det<0?4:0);
    if(init){
     f.mask=mask;
     if(z<.65)target.addScaledVector(axis,.65-z);
    }else if(mask&~f.mask)return Infinity;
    error+=Math.max(0,.65-z)**2+Math.max(0,.12-det)**2+(mask&1?1:0)+(mask&2?2:0)+(mask&4?5:0);
   }
   return error;
  }
  for(let r=0;r<x.length;r++)for(const f of s.fans[r])if(f.i===r)f.axis.copy(face(x,f.i,f.j,f.k)).multiplyScalar(f.sign);
  for(let pass=0;pass<3;pass++)for(let r=0;r<x.length;r++){
   const i=pass%2?x.length-1-r:r,fan=s.fans[i];
   if(!fan.length||gap[i]<1e-9)continue;
   target.setScalar(0);
   let cost=loss(fan,true);
   if(cost<.001||target.lengthSq()<1e-10)continue;
   target.normalize();old.copy(y[i]);best.copy(old);
   ray.subVectors(old,x[i]).normalize();
   for(const step of [.15,.35,.65,1]){
    y[i].copy(ray).lerp(target,step).normalize();
    if(y[i].dot(s.guide[i])<.65)continue;
    y[i].multiplyScalar(gap[i]).add(x[i]);
    const next=loss(fan,false);
    if(next<cost){cost=next;best.copy(y[i])}
   }
   y[i].copy(best);
  }
 }
