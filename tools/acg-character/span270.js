 // Rotate connected warp spans about their endpoint chord. This gives the
 // weft a longer lever arm without changing a single longitudinal pitch.
 function span270(p,cut,u,g,sign){
  const w=57,H=41;
  const row=new Float64Array(H),width=new Float64Array(H);
  let high=0,low=0;
  for(let i=1;i<p.length;i++)if(i%w){
   const r=Math.floor(i/w),d=cut[i].distanceTo(cut[i-1]);
   row[r]+=p[i].distanceTo(p[i-1])-d;width[r]+=d;
  }
  const active=[];
  for(let r=1;r<H-1;r++){
   high=Math.max(high,row[r]);low=Math.min(low,row[r]);
   if(row[r]>.04*width[r])active.push(r);
  }
  if(!active.length)return;
  const a=new V(),b=new V(),n=new V(),v=new V(),ax=new V(),d=new V(),q=new THREE.Quaternion();
  const backup=Array.from({length:H},()=>new V());
  const delta=new Float64Array(H),limits=new Uint8Array(4*H);
  function area(points,i,j,k){
   return n.crossVectors(a.subVectors(points[j],points[i]),b.subVectors(points[k],points[i])).length();
  }
  let error=0;
  for(let i=w+1;i<p.length;i++)if(i%w)for(const j of [i-1,i-w])error+=area(p,i-w-1,j,i)-area(cut,i-w-1,j,i);
  const budget=Math.abs(error);
  let total=0,index=0;
  function valid(i,j,k,save){
   const size=area(p,i,j,k);
   total+=size;
   if(size<1e-12)return false;
   n.divideScalar(size);
   const gap=sign*(n.dot(u[i])*g[i]+n.dot(u[j])*g[j]+n.dot(u[k])*g[k])/(g[i]+g[j]+g[k]);
   a.addScaledVector(u[j],g[j]).addScaledVector(u[i],-g[i]);
   b.addScaledVector(u[k],g[k]).addScaledVector(u[i],-g[i]);
   const jac=v.crossVectors(a,b).dot(n)/size;
   const mask=(gap<.5?1:0)|(gap<0?2:0)|(jac<0?4:0);
   if(save)limits[index]=mask;
   return !(mask&~limits[index++]);
  }
  function patch(c,l,h,save){
   total=0;index=0;
   for(let r=l;r<h;r++)for(let i=r*w+c-1;i<=r*w+c;i++){
    if(!valid(i,i+1,i+w+1,save)||!valid(i,i+w+1,i+w,save))return false;
   }
   return true;
  }
  active.sort((r,s)=>row[s]-row[r]);
  for(const radius of [4,2,6]){
   const used=new Uint8Array(H);
   for(const r of active){
    if(used[r])continue;
    const l=Math.max(0,r-radius),h=Math.min(H-1,r+radius);
    used.fill(1,l,h+1);
    for(let c=1;c<w-1;c++){
     const origin=p[l*w+c];
     ax.subVectors(p[h*w+c],origin).normalize();
     if(ax.lengthSq()<.9)continue;
     let torque=0,stiff=0,initial=0;
     for(let j=l+1;j<h;j++){
      const i=j*w+c;
      backup[j].copy(p[i]);
      v.subVectors(p[i],origin).crossVectors(ax,v);
      for(const k of [i-1,i+1]){
       const len=d.subVectors(p[i],p[k]).length(),e=len-cut[i].distanceTo(cut[k]);
       const slope=d.dot(v)/(len+1e-12);
       torque-=slope*(e+row[j]/(w-1));stiff+=slope*slope;
       initial+=e*e+row[j]*row[j]/(2*(w-1));
      }
     }
     const angle=Math.max(-.15,Math.min(.15,torque/(stiff+1e-8)));
     if(Math.abs(angle)<1e-5||!patch(c,l,h,true))continue;
     const before=total;
     let accepted=false;
     for(let scale=.75;scale>.03;scale*=.5){
      q.setFromAxisAngle(ax,angle*scale);
      let cost=0;
      for(let j=l+1;j<h;j++){
       const i=j*w+c;
       p[i].subVectors(backup[j],origin).applyQuaternion(q).add(origin);
       let shift=0;
       for(const k of [i-1,i+1]){
        const len=p[i].distanceTo(p[k]),e=len-cut[i].distanceTo(cut[k]);
        shift+=len-backup[j].distanceTo(p[k]);cost+=e*e;
       }
       delta[j]=shift;
       const y=row[j]+shift;
       if(y<low||y>high||(j===r&&shift>=0))cost=Infinity;
       cost+=y*y/(w-1);
      }
      if(cost>=initial||!patch(c,l,h,false)||Math.abs(error+total-before)>budget)continue;
      for(let j=l+1;j<h;j++)row[j]+=delta[j];
      error+=total-before;accepted=true;break;
     }
     if(!accepted)for(let j=l+1;j<h;j++)p[j*w+c].copy(backup[j]);
    }
   }
  }
 }
