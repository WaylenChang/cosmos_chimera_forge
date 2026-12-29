 // Measure each material path after final skinning. Keep the existing
 // lower-garment summary independent so disagreements remain detectable.
 const cache294=new WeakMap();
 function waist294(bottoms){
  const result={};
  for(const {mesh:m} of bottoms){
   const p=m.geometry.attributes.position;
   const ribbon=/^(Pennant|Prayer_slip)/.test(m.name);
   const w=p.count===570?15:p.count===1458?27:ribbon?4:0;
   if(!w)continue;
   const key=ribbon?m.name:m.userData.studyPart,n=p.count/2;
   const rec=result[key]??=[0,0,0,0,0,0,0];
   if(!cache294.has(m)){
    const cut=m.geometry.userData.cut156;
    const rest=Array.from({length:p.count},(_,i)=>new V().fromBufferAttribute(cut,i));
    const world=rest.map(()=>new V());
    cache294.set(m,{rest,world});
   }
   const {rest,world}=cache294.get(m);
   for(let i=0;i<p.count;i++)m.boneTransform(i,world[i].fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld);
   for(let f=0;f<2;f++){
    for(let c=0;c<w;c++){
     let error=0;
     for(let i=f*n+c+w;i<(f+1)*n;i+=w)
      error+=world[i].distanceTo(world[i-w])-rest[i].distanceTo(rest[i-w]);
     rec[f]=Math.max(rec[f],Math.abs(error)*1000);
    }
    for(let r=f*n;r<(f+1)*n;r+=w){
     let error=0;
     for(let i=r+1;i<r+w;i++)error+=world[i].distanceTo(world[i-1])-rest[i].distanceTo(rest[i-1]);
     rec[f+2]=Math.max(rec[f+2],Math.abs(error)*1000);
    }
   }
   const ix=m.geometry.index.array,d=new V(),e=new V(),g=new V(),a=new V(),b=new V(),h=new V();
   for(let j=0;j<ix.length;j+=3){
    const u=ix[j],v=ix[j+1],t=ix[j+2];
    if(Math.max(u,v,t)>=n)continue;
    function normal(q,k,out){
     return out.crossVectors(d.subVectors(q[v+k],q[u+k]),e.subVectors(q[t+k],q[u+k]));
    }
    function signed(q,out){
     g.subVectors(q[u+n],q[u]).add(h.subVectors(q[v+n],q[v])).add(h.subVectors(q[t+n],q[t]));
     return g.dot(normal(q,0,out));
    }
    if(signed(rest,b)*signed(world,a)<0)rec[4]++;
    if(a.dot(normal(world,n,b))<0)rec[5]++;
   }
   rec[6]++;
  }
  return result;
 }
