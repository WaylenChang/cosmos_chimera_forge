 // At a fixed outer surface the projected gauge and signed area of each
 // adjacent inner triangle depend linearly on one displaced lining vertex.
 function shell209(p,u,g,sign,passes){
  const w=57,n=p.length,ring=[-w,1,w+1,w,-1,-w-1,-w];
  const star=Array.from({length:6},()=>({normal:new V(),slope:new V()}));
  const e=new V(),h=new V(),t=new V(),a=new V(),b=new V(),v=new V(),m=new V(),best=new V();
  function loss(gap,area){
   return Math.max(0,.64-gap)**2+2*Math.max(0,.18-area)**2;
  }
  function update(i){
   const lo=i%w===w-1?3:0,hi=i%w===0?3:6;
   let cost=0,active=false;
   for(let k=lo;k<hi;k++){
    const j=i+ring[k],l=i+ring[k+1],s=star[k];
    e.subVectors(p[j],p[i]);h.subVectors(p[l],p[i]);
    const normal=s.normal.crossVectors(e,h),size=normal.length();
    if(size<1e-12)return;
    normal.divideScalar(size);
    e.addScaledVector(u[j],g[j]).addScaledVector(u[i],-g[i]);
    h.addScaledVector(u[l],g[l]).addScaledVector(u[i],-g[i]);
    s.area=t.crossVectors(e,h).dot(normal)/size;
    s.slope.crossVectors(t.subVectors(e,h),normal).multiplyScalar(g[i]/size);
    normal.multiplyScalar(sign/(g[i]+g[j]+g[l]));
    s.gap=g[i]*normal.dot(u[i])+g[j]*normal.dot(u[j])+g[l]*normal.dot(u[l]);
    normal.multiplyScalar(g[i]);
    if(s.gap<.56||s.area<.1)active=true;
    cost+=loss(s.gap,s.area);
   }
   if(!active)return;
   const x=u[i];
   a.set(Math.abs(x.x)<.8?1:0,Math.abs(x.x)<.8?0:1,0).cross(x).normalize();
   b.crossVectors(x,a);
   let changed=false;
   for(const step of [.36,.12,.04])for(let r=0;r<12;r++){
    v.copy(x).addScaledVector(a,step*Math.cos(r*Math.PI/6)).addScaledVector(b,step*Math.sin(r*Math.PI/6)).normalize();
    m.subVectors(v,x);
    let next=0;
    for(let k=lo;k<hi;k++){
     const s=star[k],gap=s.gap+s.normal.dot(m),area=s.area+s.slope.dot(m);
     if(gap<Math.min(s.gap,.54)-1e-10||area<Math.min(s.area,.08)-1e-10){next=Infinity;break}
     next+=loss(gap,area);
     if(next>=cost)break;
    }
    if(next<cost-1e-10){cost=next;best.copy(v);changed=true}
   }
   if(changed)x.copy(best);
  }
  for(let pass=0;pass<passes;pass++)for(let i=w;i<n-w;i++)update(pass%2?n-1-i:i);
 }
 function settle209(){
  copy185(lining206,dirs172);
  for(let f=0;f<2;f++)shell209(draw154[f],dirs172[f],thickness172[f],inward171[f],2);
  if(resolve196(true))copy185(dirs172,lining206);
 }
