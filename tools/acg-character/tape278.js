 // Discrete bending flow with fixed pitches. The three multipliers restore
 // the end-to-end vector after smoothing the unit tangent field.
 function tape278(p,cut,u,g,sign){
  const w=57;
  const widths0=Array.from({length:41},(_,r)=>{
   let d=0;
   for(let i=r*w+1;i<(r+1)*w;i++)d+=p[i].distanceTo(p[i-1])-cut[i].distanceTo(cut[i-1]);
   return d;
  });
  const bound=Math.max(...widths0.map(Math.abs));
  const peaks=[];
  for(let r=1;r<40;r++){
   const i=r*w+56;
   const cost=1-new V().subVectors(p[i],p[i-w]).normalize().dot(new V().subVectors(p[i+w],p[i]).normalize());
   if(cost>.03)peaks.push({r,cost});
  }
  if(!peaks.length)return;
  const ab=new V(),ac=new V(),normal=new V();
  function quad(grid,i){
   const tri=(j,k)=>normal.crossVectors(ab.subVectors(grid[j],grid[i]),ac.subVectors(grid[k],grid[i])).length();
   return tri(i+1,i+w+1)+tri(i+w+1,i+w);
  }
  let areaError=0;
  for(let i=0;i<w*40;i++)if(i%w!==56)areaError+=quad(p,i)-quad(cut,i);
  peaks.sort((x,y)=>y.cost-x.cost);
  for(const {r} of peaks.slice(0,6)){
   let best=null,score=0;
   for(const [l,h] of [[4,4],[2,2],[7,7],[2,5],[5,2],[3,7],[7,3],[1,3],[3,1]]){
    const first=Math.max(0,r-l),last=Math.min(40,r+h);
    const original=Array.from({length:last-first+1},(_,j)=>p[(first+j)*w+56].clone());
    const saved=areaError,rows=widths0.slice();
    if(!segment(first,last-first))continue;
    const i=r*w+56,loss=new V().subVectors(p[i],p[i-w]).normalize().dot(new V().subVectors(p[i+w],p[i]).normalize())
      -new V().subVectors(original[r-first],original[r-first-1]).normalize().dot(new V().subVectors(original[r-first+1],original[r-first]).normalize());
    if(loss>score){
     best={first,areaError,rows:widths0.slice(),points:original.map((_,j)=>p[(first+j)*w+56].clone())};
     score=loss;
    }
    areaError=saved;
    original.forEach((v,j)=>{p[(first+j)*w+56].copy(v);widths0[first+j]=rows[first+j];});
   }
   if(best){
    areaError=best.areaError;
    best.points.forEach((v,j)=>{p[(best.first+j)*w+56].copy(v);widths0[best.first+j]=best.rows[best.first+j];});
   }
  }
  function segment(offset,H){
   const old=Array.from({length:H+1},(_,j)=>p[(offset+j)*w+56].clone());
   const len=old.slice(1).map((x,i)=>x.distanceTo(old[i]));
   if(len.some(d=>d<1e-7))return;
   const t=len.map((d,i)=>old[i+1].clone().sub(old[i]).divideScalar(d));
   function peak(s){
    let max=0;
    for(let i=1;i<H;i++)max=Math.max(max,1-s[i].dot(s[i-1]));
    return max;
   }
   const start=peak(t);
   if(start<.015)return;
   const target=old[H].clone().sub(old[0]),err=new V(),lambda=new V();
   const m=new THREE.Matrix3(),a=new V(),b=new V(),n=new V(),cross=new V();
   const trial=t.map(x=>x.clone());
   const widths=old.map((x,r)=>{
    return widths0[offset+r];
   });
   function wall(i,j,k){
    n.crossVectors(a.subVectors(p[j],p[i]),b.subVectors(p[k],p[i])).normalize();
    const z=sign*(n.dot(u[i])*g[i]+n.dot(u[j])*g[j]+n.dot(u[k])*g[k])/(g[i]+g[j]+g[k]);
    a.addScaledVector(u[j],g[j]).addScaledVector(u[i],-g[i]);
    b.addScaledVector(u[k],g[k]).addScaledVector(u[i],-g[i]);
    return (z<.5?1:0)|(z<0?2:0)|(cross.crossVectors(a,b).dot(n)<0?4:0);
   }
   function flags(r){
    const i=(r+offset)*w+55;
    return wall(i,i+1,i+w+1)|(wall(i,i+w+1,i+w)<<3);
   }
   function patch(){
    let area=0,rise=0;
    for(let r=offset;r<offset+H;r++){
     const i=r*w+56;
     area+=quad(p,i-1);
     rise+=Math.max(0,p[i+w].y-p[i].y);
    }
    return {area,rise};
   }
   const prev=patch();
   const initial=t.map((_,r)=>flags(r));
   for(let alpha=.32;alpha>.004;alpha*=.5){
    const smooth=t.map((x,j)=>x.clone().multiplyScalar(1-2*alpha)
     .addScaledVector(t[Math.max(0,j-1)],alpha).addScaledVector(t[Math.min(H-1,j+1)],alpha));
    lambda.set(0,0,0);
    for(let pass=0;pass<9;pass++){
     err.copy(target);
     let xx=0,xy=0,xz=0,yy=0,yz=0,zz=0;
     for(let i=0;i<H;i++){
      const v=trial[i].addVectors(smooth[i],lambda),d=v.length();
      if(d<1e-8)return;
      v.divideScalar(d);err.addScaledVector(v,-len[i]);
      const k=len[i]/d,{x,y,z}=v;
      xx+=k*(1-x*x);yy+=k*(1-y*y);zz+=k*(1-z*z);
      xy-=k*x*y;xz-=k*x*z;yz-=k*y*z;
     }
     if(err.lengthSq()<1e-24)break;
     m.set(xx,xy,xz,xy,yy,yz,xz,yz,zz);
     if(Math.abs(m.determinant())<1e-13)break;
     lambda.add(a.copy(err).applyMatrix3(m.invert()));
    }
    if(!(err.lengthSq()<1e-24&&peak(trial)<start))continue;
    for(let r=1;r<H;r++){
     const i=(r+offset)*w+56;
     p[i].copy(p[i-w]).addScaledVector(trial[r-1],len[r-1]);
    }
    // A rigid twist of the span compensates for signed area drift while
    // leaving its pitches, internal hinges and end points invariant.
    const axis=target.clone().normalize(),rot=new THREE.Quaternion();
    const solved=old.map((_,r)=>p[(offset+r)*w+56].clone());
    function rotate(theta){
     rot.setFromAxisAngle(axis,theta);
     for(let r=1;r<H;r++)p[(offset+r)*w+56].subVectors(solved[r],old[0]).applyQuaternion(rot).add(old[0]);
     return patch().area-prev.area;
    }
    let delta=patch().area-prev.area,theta=0;
    for(let attempt=0;attempt<5;attempt++){
     if(attempt){
      const slope=(rotate(theta+.0001)-delta)/.0001;
      if(Math.abs(slope)<1e-10)break;
      const goal=-Math.sign(areaError)*Math.min(1e-10,Math.abs(areaError));
      theta+=(goal-delta)/slope;
      if(Math.abs(theta)>.25)break;
      delta=rotate(theta);
     }
     if(Math.abs(areaError+delta)>Math.abs(areaError))continue;
     let ok=true;
     for(let r=1;r<H;r++){
      const i=(r+offset)*w+56;
      const L=cut[i].distanceTo(cut[i-1]),before=old[r].distanceTo(p[i-1]),after=p[i].distanceTo(p[i-1]);
      if(Math.abs(widths[r]+after-before)>bound+1e-12||Math.abs(after-L)>Math.max(.08*L,Math.abs(before-L))+.00002){ok=false;break;}
     }
     if(ok&&!initial.some((mask,r)=>flags(r)&~mask)){
      let loss=0,cap=0,turn=0;
      const current=patch(),area=areaError+current.area-prev.area;
      for(let r=0;r<=H;r++){
       const i=(offset+r)*w+56;
       if(i===56||i===40*w+56)continue;
       const bend=(a,b,c)=>1-new V().subVectors(b,a).normalize().dot(new V().subVectors(c,b).normalize());
       const before=bend(old[r-1]||p[i-w],old[r],old[r+1]||p[i+w]),after=bend(p[i-w],p[i],p[i+w]);
       turn+=Math.acos(Math.max(-1,Math.min(1,1-after)))-Math.acos(Math.max(-1,Math.min(1,1-before)));
       loss+=after-before;cap=Math.max(cap,after);
      }
      if(loss<0&&cap<=start+1e-10&&turn<=0&&current.rise<=prev.rise+1e-12&&Math.abs(area)<=Math.abs(areaError)){
       areaError=area;
       for(let r=1;r<H;r++){
        const i=(offset+r)*w+56;
        widths0[offset+r]+=p[i].distanceTo(p[i-1])-old[r].distanceTo(p[i-1]);
       }
       return true;
      }
     }
    }
    for(let r=1;r<H;r++)p[(offset+r)*w+56].copy(old[r]);
   }
  }
 }
