 // Rotate a paired wall about its mid-surface or either face. Search
 // only at inverted fans, preserving each panel's path error envelope.
 function unfold320(s){
  if(!s.next||thigh.intersects(s))return;
  const {world:x,lining:y,width:w,n,fans,gap}=s;
  const a=new V(),b=new V(),d=new V(),e=new V();
  function flags(f){
   const {i,j,k}=f;
   a.crossVectors(d.subVectors(x[j],x[i]),e.subVectors(x[k],x[i])).multiplyScalar(f.sign);
   b.subVectors(y[i],x[i]).add(d.subVectors(y[j],x[j])).add(d.subVectors(y[k],x[k]));
   const rev=a.dot(b)<0;
   b.crossVectors(d.subVectors(y[j],y[i]),e.subVectors(y[k],y[i])).multiplyScalar(f.sign);
   return (rev?1:0)|(a.dot(b)<0?2:0);
  }
  const paths=[x,y].map((p,h)=>{
   const q=h?s.innerCut:s.pattern,u=new Float64Array(w),v=new Float64Array(n/w);
   for(let i=w;i<n;i++){
    u[i%w]+=p[i].distanceTo(p[i-w])-q[i].distanceTo(q[i-w]);
    if(i%w)v[Math.floor(i/w)]+=p[i].distanceTo(p[i-1])-q[i].distanceTo(q[i-1]);
   }
   return {p,u,v,warp:Math.max(...u.map(Math.abs)),width:Math.max(...v.map(Math.abs)),stretch:Math.max(0,...v),saved:p.map(t=>t.clone())};
  });
  const X=new V(),Y=new V(),ray=new V();
  let changed=false;
  for(let pass=0;pass<3;pass++)for(let j=w;j<n;j++){
   const i=pass%2?n-1-j+w:j,c=i%w,r=Math.floor(i/w),fan=fans[i];
   if(!gap[i]||!fan.some(flags))continue;
   const masks=fan.map(flags);
   X.copy(x[i]);Y.copy(y[i]);
   const warp=p=>p[i].distanceTo(p[i-w])+(i+w<n?p[i].distanceTo(p[i+w]):0);
   const width=p=>(c?p[i].distanceTo(p[i-1]):0)+(c<w-1?p[i].distanceTo(p[i+1]):0);
   for(const t of paths){t.du=t.u[c]-warp(t.p);t.dv=t.v[r]-width(t.p)}
   let continuePoint=false; outer:for(const pivot of (c&&c<w-1&&i+w<n?[.5,0,1]:[0]))search:for(let k=0;k<64;k++){
    const z=1-(2*k+1)/64,rho=Math.sqrt(1-z*z),angle=k*2.39996323;
    ray.set(rho*Math.cos(angle),rho*Math.sin(angle),z).multiplyScalar(gap[i]);
    x[i].copy(X).lerp(Y,pivot).addScaledVector(ray,-pivot);
    y[i].copy(x[i]).add(ray);
    if(paths.some(t=>Math.abs(t.du+warp(t.p))>t.warp+.00001||Math.abs(t.dv+width(t.p))>t.width+.00001||t.dv+width(t.p)>t.stretch+.00001))continue;
    let gain=false;
    for(let h=0;h<fan.length;h++){
     const mask=flags(fan[h]);
     if(mask&~masks[h])continue search;
     if(mask!==masks[h])gain=true;
    }
    if(!gain)continue;
    for(const t of paths){t.u[c]=t.du+warp(t.p);t.v[r]=t.dv+width(t.p)}
    changed=true;continuePoint=true;break outer;
   }
   if(!continuePoint){x[i].copy(X);y[i].copy(Y)}
  }
  if(changed&&thigh.intersects(s))for(const t of paths)for(let i=w;i<n;i++)t.p[i].copy(t.saved[i]);
 }
