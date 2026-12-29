 // Keep feasible solutions along the existing tension continuation.
 // Never discard a clean cut just because a different cut in its ring hit.
 function state318(s){
  const {world:x,lining:y,width:w,n,pattern:q,innerCut:b,fans}=s;
  let flip=0,opposed=0,warp=0,stretch=0,width=0;
  const a=new V(),d=new V(),e=new V(),g=new V(),h=new V(),z=new V();
  for(let l=0;l<n;l++)for(const {i,j,k,sign} of fans[l])if(i===l){
   a.crossVectors(d.subVectors(x[j],x[i]),e.subVectors(x[k],x[i])).multiplyScalar(sign);
   g.subVectors(y[i],x[i]).add(h.subVectors(y[j],x[j])).add(h.subVectors(y[k],x[k]));
   z.crossVectors(d.subVectors(y[j],y[i]),e.subVectors(y[k],y[i])).multiplyScalar(sign);
   if(a.dot(g)<0)flip++;
   if(a.dot(z)<0)opposed++;
  }
  for(const [p,t] of [[x,q],[y,b]]){
   for(let c=0;c<w;c++){
    let u=0;
    for(let i=w+c;i<n;i+=w)u+=p[i].distanceTo(p[i-w])-t[i].distanceTo(t[i-w]);
    warp=Math.max(warp,Math.abs(u));
   }
   for(let r=0;r<n;r+=w){
    let u=0;
    for(let i=r+1;i<r+w;i++)u+=p[i].distanceTo(p[i-1])-t[i].distanceTo(t[i-1]);
    stretch=Math.max(stretch,u);
    width=Math.max(width,Math.abs(u));
   }
  }
  return {flip,opposed,warp,stretch,width,hits:thigh.count317(s),x:x.map(v=>v.clone()),y:y.map(v=>v.clone())};
 }
 function retain318(s){
  const ref=state318(s);
  let best=ref;
  for(const t of s.states318){
   if(t.flip>ref.flip||t.opposed>ref.opposed||t.warp>ref.warp+.00005||
      t.stretch>ref.stretch+.00005||t.width>ref.width+.0001)continue;
   if(t.hits<best.hits)best=t;
  }
  if(best!==ref)for(let i=s.width;i<s.n;i++){
   s.world[i].copy(best.x[i]);s.lining[i].copy(best.y[i]);
  }
  s.states318.length=0;
 }
