// Last draw repair. Keep the integrated drape and never write to solver history.
function recover317(s,count,nearest){
 const {world:x,lining:y,pattern:q,innerCut:b,n,width:w,fans,gap}=s;
 const a=new V(),d=new V(),e=new V(),g=new V(),h=new V(),z=new V();
 function flag(f){
  const {i,j,k,sign}=f;
  a.crossVectors(d.subVectors(x[j],x[i]),e.subVectors(x[k],x[i])).multiplyScalar(sign);
  g.subVectors(y[i],x[i]).add(h.subVectors(y[j],x[j])).add(h.subVectors(y[k],x[k]));
  z.crossVectors(d.subVectors(y[j],y[i]),e.subVectors(y[k],y[i])).multiplyScalar(sign);
  return (a.dot(g)<0?1:0)|(a.dot(z)<0?2:0);
 }
 function flags(){
  let r=0,o=0;
  for(let i=0;i<n;i++)for(const f of fans[i])if(f.i===i){
   const m=flag(f);r+=m&1;o+=m>>1;
  }
  return [r,o];
 }
 const initial=flags();
 let hits=count(s);
 if(!hits&&!initial[0]&&!initial[1])return;
 const X=x.map(p=>p.clone()),Y=y.map(p=>p.clone());
 function restore(){
  for(let i=w;i<n;i++){x[i].copy(X[i]);y[i].copy(Y[i]);}
 }
 function lengths(p,t){
  const warp=new Float64Array(w),side=new Float64Array(n/w);
  for(let i=1;i<n;i++){
   if(i>=w)warp[i%w]+=p[i].distanceTo(p[i-w])-t[i].distanceTo(t[i-w]);
   if(i%w)side[Math.floor(i/w)]+=p[i].distanceTo(p[i-1])-t[i].distanceTo(t[i-1]);
  }
  return {warp,side,vertical:Math.max(...warp.map(Math.abs)),horizontal:Math.max(...side.map(Math.abs)),extension:Math.max(0,...side)};
 }
 const inside=lengths(y,b),outside=lengths(x,q);
 const fits=(m,ref)=>m.vertical<=ref.vertical+.00005&&m.horizontal<=ref.horizontal+.0001&&m.extension<=ref.extension+.00005;
 if(hits){
  // Estimate the outward moment about the waist chord. A common angular
  // displacement preserves warp lengths without separating adjacent yarns.
  const axis=new V().subVectors(x[w-1],x[0]).normalize();
  let torque=0;
  for(let i=w;i<n;i+=3){
   const near=nearest(x[i],.055);
   if(near&&near.depth>0)torque+=a.crossVectors(d.subVectors(x[i],x[i%w]),near.normal).dot(axis)*near.depth;
  }
  const turn=angle=>{
   const rot=new THREE.Quaternion().setFromAxisAngle(axis,angle);
   for(let i=w;i<n;i++){
    const pin=X[i%w];
    x[i].subVectors(X[i],pin).applyQuaternion(rot).add(pin);
    y[i].subVectors(Y[i],pin).applyQuaternion(rot).add(pin);
   }
  };
  let best=0;
  if(torque&&axis.lengthSq()>.9)for(const radius of [.045,.09,.15,.22,.3]){
   const angle=Math.sign(torque)*radius;
   turn(angle);
   if(!fits(lengths(x,q),outside)||!fits(lengths(y,b),inside))continue;
   const [r,o]=flags();
   if(r>initial[0]||o>initial[1])continue;
   const cost=count(s);
   if(cost<hits){hits=cost;best=angle;if(!hits)break;}
  }
  restore();
  if(best)turn(best);
 }
 // A local director can unfold the inner face without moving the shell.
 // Bound the accumulated length change on both incident material paths.
 const saved=y.map(p=>p.clone()),m=lengths(y,b);
 const old=new V(),goal=new V(),v=new V(),normal=new V();
 let changed=false;
 for(let pass=0;pass<2;pass++)for(let j=w;j<n;j++){
  const i=pass?n-1-j+w:j,fan=fans[i];
  if(gap[i]<1e-9||!fan.length)continue;
  goal.setScalar(0);
  let bad=0;
  for(const f of fan){
   f.before317=flag(f);
   if(!f.before317)continue;
   bad++;
   normal.copy(a).normalize();
   if(f.before317&1)goal.add(normal);
   if(f.before317&2){
    const l=i===f.i?f.j:i===f.j?f.k:f.i,r=i===f.i?f.k:i===f.j?f.i:f.j;
    goal.addScaledVector(v.crossVectors(normal,d.subVectors(y[r],y[l])).normalize(),f.sign);
   }
  }
  if(!bad||goal.lengthSq()<1e-12)continue;
  const c=i%w,row=Math.floor(i/w);
  const warp=()=>y[i].distanceTo(y[i-w])+(i+w<n?y[i].distanceTo(y[i+w]):0);
  const side=()=>(c?y[i].distanceTo(y[i-1]):0)+(c<w-1?y[i].distanceTo(y[i+1]):0);
  const u=warp(),t=side();
  old.copy(y[i]);goal.normalize();
  for(const step of [.18,.4,.7,1]){
   y[i].subVectors(old,x[i]).normalize().lerp(goal,step);
   if(y[i].lengthSq()<1e-12){y[i].copy(old);continue;}
   y[i].setLength(gap[i]).add(x[i]);
   const vertical=m.warp[c]+warp()-u,horizontal=m.side[row]+side()-t;
   let gain=0;
   if(Math.abs(vertical)<=inside.vertical+.00005&&Math.abs(horizontal)<=inside.horizontal+.0001&&horizontal<=inside.extension+.00005){
    for(const f of fan){
     const now=flag(f);
     if(now&~f.before317){gain=0;break;}
     gain+=f.before317-now;
    }
   }
   if(gain){m.warp[c]=vertical;m.side[row]=horizontal;changed=true;break;}
   y[i].copy(old);
  }
 }
 if(changed&&count(s)>hits)for(let i=w;i<n;i++)y[i].copy(saved[i]);
}
