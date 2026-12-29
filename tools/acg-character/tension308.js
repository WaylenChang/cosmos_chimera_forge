 // Bound long chords by the sum of cut pitches. A short chord carries
 // no compressive load, so the folds can move freely under contact.
 function tension308(panels,opt){
  const seen=new Set(),edge=new V(),force=new V(),step=new V();
  for(const s of panels){
   if(!s.next||seen.has(s))continue;
   const group=[];
   for(let p=s;!seen.has(p);p=p.next){seen.add(p);group.push(p)}
   const w=group[0].width,rows=s.n/w,count=w*group.length;
   const x=[],f=[],len=[],change=[],sum=new Float64Array(count*rows);
   for(let r=0;r<rows;r++){
    let path=0;
    for(const p of group)for(let c=0;c<w;c++){
     const i=r*w+c;
     x.push(p.world[i]);f.push(new V());change.push(new V());len.push(p.length[i]);
     path+=c?p.restWidth[i]:p.prev.join[i+w-1];sum[x.length-1]=path;
    }
   }
   for(let it=0;it<opt.steps;it++){
    for(const v of f)v.setScalar(0);
    for(let r=1;r<rows;r++){
     const base=r*count,end=base+count,total=sum[end-1];
     for(let i=base;i<end;i++){
      for(const span of opt.spans){
       const j=i+span<end?i+span:i+span-count;
       const limit=sum[j]-sum[i]+(j<i?total:0);
       const size=edge.subVectors(x[j],x[i]).length();
       if(size<=limit||size<1e-10)continue;
       const k=(size-limit)/size;
       f[i].addScaledVector(edge,k);f[j].addScaledVector(edge,-k);
      }
     }
    }
    // Integrate the moment of weft tension around each pinned edge.
    // Rigid turns of the individual yarns preserve their local bends.
    for(let i=0;i<count;i++){
     const turn=change[i].setScalar(0);
     let inertia=0;
     for(let j=i+count;j<x.length;j+=count){
      edge.subVectors(x[j],x[i]);inertia+=edge.lengthSq();
      turn.add(force.crossVectors(edge,f[j]));
     }
     turn.multiplyScalar(opt.rate*(s.tension301??1)/(Math.max(inertia,1e-10)*opt.spans.length));
    }
    for(let k=0;k<opt.smooth;k++){
     for(let i=0;i<count;i++)f[i].copy(change[i]).multiplyScalar(2)
       .add(change[(i+count-1)%count]).add(change[(i+1)%count]).multiplyScalar(.25);
     for(let i=0;i<count;i++)change[i].copy(f[i]);
    }
    for(let i=0;i<count;i++){
     const turn=change[i],angle=turn.length();
     if(angle<1e-12)continue;
     turn.normalize();
     for(let j=i+count;j<x.length;j+=count)x[j].sub(x[i]).applyAxisAngle(turn,angle).add(x[i]);
    }
   }
  }
 }
