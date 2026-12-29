 // Project a folded lining triangle on its three thickness spheres.
 // The two sewn ends share directors and are fixed in this local solve.
 function orient311(p,u,g,sign,cut){
  const w=57,n=p.length,A=new V(),B=new V(),C=new V(),D=new V();
  const axes=new Map(),bad=[];
  function face(i,j,k,cache){
   const key=i*n+j;
   if(cache&&axes.has(key))return axes.get(key);
   const a=C.crossVectors(A.subVectors(p[j],p[i]),B.subVectors(p[k],p[i]));
   const size=a.length();
   if(size<1e-12)return null;
   a.divideScalar(size);
   const scale=sign/(g[i]+g[j]+g[k]);
   const h=scale*(g[i]*a.dot(u[i])+g[j]*a.dot(u[j])+g[k]*a.dot(u[k]));
   A.addScaledVector(u[j],g[j]).addScaledVector(u[i],-g[i]);
   B.addScaledVector(u[k],g[k]).addScaledVector(u[i],-g[i]);
   if(!cache&&h>=.5&&D.crossVectors(A,B).dot(a)>=0)return null;
   const f={ids:[i,j,k],axis:a.clone(),size,scale};
   axes.set(key,f);
   return f;
  }
  function cell(i,visit,cache){
   visit(face(i,i+1,i+w+1,cache));visit(face(i,i+w+1,i+w,cache));
  }
  const add=f=>{if(f)bad.push(f)};
  for(let i=0;i<n-w;i++)if(i%w<w-1)cell(i,add,false);
  if(!bad.length)return false;
  function quality(f){
   const [i,j,k]=f.ids,a=f.axis;
   f.h=f.scale*(g[i]*a.dot(u[i])+g[j]*a.dot(u[j])+g[k]*a.dot(u[k]));
   A.subVectors(p[j],p[i]).addScaledVector(u[j],g[j]).addScaledVector(u[i],-g[i]);
   B.subVectors(p[k],p[i]).addScaledVector(u[k],g[k]).addScaledVector(u[i],-g[i]);
   f.area=C.crossVectors(A,B).dot(a)/f.size;
  }
  const saved=[new V(),new V(),new V()],grad=saved.map(()=>new V());
  // Retain the cut's lining yarn lengths as well as the outer path.
  function strain(f){
   let sum=0;
   for(const i of f.ids)for(const j of [i-1,i+1,i-w,i+w]){
    if(j<0||j>=n||Math.abs(i%w-j%w)>1||(j<i&&f.ids.includes(j)))continue;
    const d=A.subVectors(p[i],p[j]).addScaledVector(u[i],g[i]).addScaledVector(u[j],-g[j]).length();
    sum+=(d-cut[i].distanceTo(cut[j]))**2;
   }
   return sum;
  }
  const initial=u.map(v=>v.clone());
  let changed=false;
  for(const f of bad){
   const patch=new Set(),include=t=>{if(t)patch.add(t)};
   for(const i of f.ids){
    if(i<w||i>=n-w)continue;
    if(i%w){cell(i-1,include,true);cell(i-w-1,include,true)}
    if(i%w<w-1){cell(i,include,true);cell(i-w,include,true)}
   }
   f.patch=patch;
  }
  for(let pass=0;pass<3;pass++)for(const f of bad){
   quality(f);
   const area=f.area<0&&f.h>=0;
   const loss=area?.005-f.area:f.h<0?.005-f.h:.505-f.h;
   if(!area&&f.h>=.5)continue;
   const prior=area?f.area:f.h;
   const constraints=[];
   for(let r=0;r<3;r++)saved[r].copy(u[f.ids[r]]);
   function plane(q,isArea,rhs){
    const v=f.ids.map(i=>{
     const t=q.ids.indexOf(i),d=new V();
     if(t<0||i<w||i>=n-w)return d;
     if(isArea){
      const j=q.ids[(t+1)%3],k=q.ids[(t+2)%3];
      A.subVectors(p[j],p[k]).addScaledVector(u[j],g[j]).addScaledVector(u[k],-g[k]);
      d.crossVectors(A,q.axis).multiplyScalar(g[i]/q.size);
     }else d.copy(q.axis).multiplyScalar(q.scale*g[i]);
     return d.addScaledVector(u[i],-d.dot(u[i]));
    });
    const norm=v.reduce((s,d)=>s+d.lengthSq(),0);
    if(norm>1e-16)constraints.push({v,rhs,norm});
   }
   plane(f,area,loss*1.1);
   if(!constraints.length)continue;
   for(const q of f.patch){
    quality(q);
    q.minH=Math.min(q.h,q.h>=.5?.50001:.00001);
    q.minA=Math.min(q.area,.00001);
    if(q!==f||area)plane(q,false,(q.minH-q.h)*.9+1e-5);
    if(q!==f||!area)plane(q,true,(q.minA-q.area)*.9+1e-5);
   }
   for(const v of grad)v.setScalar(0);
   for(let sweep=0;sweep<8;sweep++)for(const {v,rhs,norm} of constraints){
    const residual=rhs-v[0].dot(grad[0])-v[1].dot(grad[1])-v[2].dot(grad[2]);
    if(residual>0)for(let r=0;r<3;r++)grad[r].addScaledVector(v[r],residual/norm);
   }
   const max=Math.max(...grad.map(v=>v.length()));
   const before=strain(f);
   let ok=false;
   for(let step=Math.min(1,.11/max),k=0;k<5;k++,step*=.5){
    for(let r=0;r<3;r++)if(grad[r].lengthSq())u[f.ids[r]].copy(saved[r]).addScaledVector(grad[r],step).normalize();
    quality(f);
    if((area?f.area:f.h)<=prior+1e-8)continue;
    ok=true;
    for(const q of f.patch){
     quality(q);
     if(q.h<q.minH-1e-12||q.area<q.minA-1e-12){ok=false;break}
    }
    if(ok&&strain(f)<=before&&f.ids.every(i=>initial[i].dot(u[i])>=.96)){changed=true;break}
    ok=false;
   }
   if(!ok)for(let r=0;r<3;r++)u[f.ids[r]].copy(saved[r]);
  }
  return changed;
 }
