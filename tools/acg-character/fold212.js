 // Bend around the chord joining the neighbouring warp vertices. Both
 // longitudinal segment lengths are invariant under this rotation.
 function fold212(p,cut,u,g,sign,passes){
  const w=57,n=p.length,ring=[-w,1,w+1,w,-1,-w-1,-w];
  const a=new V(),b=new V(),h=new V(),x=new V(),axis=new V(),best=new V(),q=new THREE.Quaternion();
  const normals=Array.from({length:6},()=>new V());
  const error=new Float64Array(n/w);
  for(let i=1;i<n;i++)if(i%w)error[Math.floor(i/w)]+=p[i].distanceTo(p[i-1])-cut[i].distanceTo(cut[i-1]);
  let residual=0,local=0;
  function area(face,i,j,k){
   return h.crossVectors(a.subVectors(face[j],face[i]),b.subVectors(face[k],face[i])).length();
  }
  for(let i=w+1;i<n;i++)if(i%w){
   for(const j of [i-w,i-1])residual+=area(p,i-w-1,j,i)-area(cut,i-w-1,j,i);
  }
  const areaLimit=Math.abs(residual),rowLimit=error.slice();
  const reserve=new Float64Array(12);
  // Boundary vertices have an open fan with only three triangles.
  let lo=0,hi=6;
  function sharp(i){
   for(let k=lo;k<hi;k++){
    a.subVectors(p[i+ring[k]],p[i]);b.subVectors(p[i+ring[k+1]],p[i]);
    normals[k].crossVectors(a,b).normalize();
    if(k>lo&&normals[k-1].dot(normals[k])<-.2)return true;
   }
   return hi-lo===6&&normals[5].dot(normals[0])<-.2;
  }
  function energy(i,reference){
   let cost=0;local=0;
   for(let k=lo;k<hi;k++){
    const j=i+ring[k],l=i+ring[k+1];
    a.subVectors(p[j],p[i]);b.subVectors(p[l],p[i]);
    const m=normals[k].crossVectors(a,b),area=m.length();
    if(area<1e-12)return Infinity;
    local+=area;
    m.divideScalar(area);
    const gap=sign*(m.dot(u[i])*g[i]+m.dot(u[j])*g[j]+m.dot(u[l])*g[l])/(g[i]+g[j]+g[l]);
    a.addScaledVector(u[j],g[j]).addScaledVector(u[i],-g[i]);
    b.addScaledVector(u[l],g[l]).addScaledVector(u[i],-g[i]);
    const jac=h.crossVectors(a,b).dot(m)/area;
    if(reference){
     // Protect threshold crossings even inside the numerical margin.
     reserve[k]=gap>=.4999?Math.min(.51,gap):gap>=-.0001?Math.min(.005,gap):gap;
     reserve[k+6]=Math.min(.015,jac);
    }else if(gap<reserve[k]-1e-10||jac<reserve[k+6]-1e-10)return Infinity;
    cost+=Math.max(0,.65-gap)**2+Math.max(0,.15-jac)**2;
    const rest=h.crossVectors(a.subVectors(cut[j],cut[i]),b.subVectors(cut[l],cut[i])).length();
    cost+=.1*((area-rest)/(rest+1e-10))**2;
   }
   for(let k=lo;k<(hi-lo===6?6:hi-1);k++)cost+=Math.max(0,.4-normals[k].dot(normals[(k+1)%6]))**2;
   return cost;
  }
  for(let pass=0;pass<passes;pass++)for(let v=w;v<n-w;v++){
   const i=pass%2?n-1-v:v;
   lo=i%w===w-1?3:0;hi=i%w===0?3:6;
   if(!sharp(i))continue;
   let cost=energy(i,true);
   if(!Number.isFinite(cost))continue;
   axis.subVectors(p[i+w],p[i-w]).normalize();
   if(axis.lengthSq()<.9)continue;
   x.copy(p[i]);best.copy(x);
   const row=Math.floor(i/w);
   let used=0,areaUsed=0;
   const initial=local;
   const left=i%w===0?i:i-1,right=i%w===w-1?i:i+1;
   const width=x.distanceTo(p[left])+x.distanceTo(p[right]);
   for(const angle of [-.24,.24,-.08,.08,-.025,.025,-.008,.008,-.48,.48]){
    q.setFromAxisAngle(axis,angle);
    p[i].subVectors(x,p[i-w]).applyQuaternion(q).add(p[i-w]);
    const dw=p[i].distanceTo(p[left])+p[i].distanceTo(p[right])-width;
    if(Math.abs(dw)>.00045||(error[row]+dw)*rowLimit[row]<0||Math.abs(error[row]+dw)>Math.abs(rowLimit[row]))continue;
    const next=energy(i,false)+dw*dw*1e6;
    const delta=local-initial;
    if(next<cost&&Math.abs(residual+delta)<=areaLimit){
     cost=next;best.copy(p[i]);used=dw;areaUsed=delta;
    }
   }
   p[i].copy(best);error[row]+=used;residual+=areaUsed;
  }
 }

 function relax212(){
  copy185(saved206,draw154);
  for(let f=0;f<2;f++)fold212(draw154[f],rest[f],dirs172[f],thickness172[f],inward171[f],2);
  if(resolve196(true))copy185(draw154,saved206);
 }
