  // A change of one offset has a linear effect on the signed area of
  // each incident lining face. Use this to bound the final rotation.
  const ring=[-W,1,W+1,W,-1,-W-1,-W];
  const star=Array.from({length:6},()=>({normal:new V(),slope:new V()}));
  const direction=new V(),trial=new V(),move=new V();
  function correct(i){
   const start=i%W===W-1?3:0,end=i%W===0?3:6,di=gauge[i];
   direction.setScalar(0);
   let norm=0,loss=0;
   for(let slot=start;slot<end;slot++){
    const j=i+ring[slot],k=i+ring[slot+1];
    const s=star[slot];
    e.subVectors(face[j],face[i]);h.subVectors(face[k],face[i]);
    const m=s.normal.crossVectors(e,h);
    const area=m.length();
    if(area<1e-12)return;
    m.divideScalar(area);
    e.addScaledVector(field[j],gauge[j]).addScaledVector(field[i],-di);
    h.addScaledVector(field[k],gauge[k]).addScaledVector(field[i],-di);
    s.slope.crossVectors(a.subVectors(e,h),m);
    s.area=b.crossVectors(e,h).dot(m);
    s.reserve=Math.max(0,s.area-.08*area);
    m.multiplyScalar(inward);
    s.gap=di*m.dot(field[i])+gauge[j]*m.dot(field[j])+gauge[k]*m.dot(field[k]);
    s.rest=di+gauge[j]+gauge[k];
    const deficit=.78*s.rest-s.gap;
    if(deficit<=0)continue;
    direction.addScaledVector(m,deficit);
    norm+=1-m.dot(field[i])**2;
    loss+=deficit*deficit;
   }
   if(!loss)return;
   direction.addScaledVector(field[i],-direction.dot(field[i])).multiplyScalar(.85/(.05+norm));
   // Project the descent direction against the active area constraints.
   for(let pass=0;pass<4;pass++)for(let slot=start;slot<end;slot++){
    const s=star[slot],slack=s.slope.dot(direction)+s.reserve;
    const room=s.normal.dot(direction)+Math.max(0,s.gap-.62*s.rest);
    if(room<0){
     a.copy(s.normal).addScaledVector(field[i],-s.normal.dot(field[i]));
     direction.addScaledVector(a,-room/(a.lengthSq()+1e-12));
    }
    if(slack<0){
     a.copy(s.slope).addScaledVector(field[i],-s.slope.dot(field[i]));
     direction.addScaledVector(a,-slack/(a.lengthSq()+1e-12));
    }
   }
   for(let scale=1;scale>.04;scale*=.5){
    trial.copy(field[i]).addScaledVector(direction,scale/di).normalize();
    if(trial.dot(ref[i])<.52)continue;
    move.subVectors(trial,field[i]).multiplyScalar(di);
    let next=0;
    for(let slot=start;slot<end;slot++){
     const s=star[slot],gap=s.gap+s.normal.dot(move);
     if(s.slope.dot(move)<-s.reserve-1e-14||gap<Math.min(s.gap,.62*s.rest)-1e-12){next=Infinity;break}
     next+=Math.max(0,.78*s.rest-gap)**2;
    }
    if(next<loss){field[i].copy(trial);return}
   }
  }
  for(let cycle=0;cycle<2;cycle++)for(let k=W;k<N-W;k++)correct(cycle%2?N-1-k:k);
