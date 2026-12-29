   const swing=v.fabric26.swing85;
   const groups={},meshes=[];
   for(const a of swing.groups.values()){
    if(!a.tail)continue;
    const chain=a.fabric;
    const arc=chain?chain.root.x.distanceTo(chain.joint.x)+chain.joint.x.distanceTo(chain.end.x):null;
    groups[a.key]={arc,length:a.length,root:a.origin.toArray(),q:a.q.toArray(),bend:a.tail.q.toArray(),
     angle:2*Math.acos(Math.min(1,Math.abs(a.q.w))),fold:2*Math.acos(Math.min(1,Math.abs(a.tail.q.w)))};
   }
   for(const {m,p,g,group:a,rest} of swing.pieces){
    if(!a.tail||!m.visible)continue;
    if(g!==m.geometry||p!==g.attributes.position)throw Error('Mesh mismatch '+m.name);
    function world(buf){
     const save=p.array;
     try{
      p.array=buf;
      return Array.from({length:p.count},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld));
     }finally{p.array=save}
    }
    const before=world(rest),after=world(p.array);
    let peak=0,maxStretch=0,maxShrink=0,energy=0,count=0;
    for(let i=0;i<p.count;i++)peak=Math.max(peak,before[i].distanceTo(after[i]));
    const idx=g.index?.array;
    for(let i=0;i<(idx?.length??p.count);i++){
     const j=i%3===2?i-2:i+1,x=idx?idx[i]:i,y=idx?idx[j]:j;
     const l=before[x].distanceTo(before[y]);
     if(l<1e-6)continue;
     const d=after[x].distanceTo(after[y])-l;
     maxStretch=Math.max(maxStretch,d);maxShrink=Math.max(maxShrink,-d);energy+=d*d;count++;
    }
    if(!count||!Number.isFinite(peak+energy))throw Error('Invalid mesh '+m.name);
    meshes.push({name:m.name,group:a.key,count,peak,maxStretch,maxShrink,rms:Math.sqrt(energy/count)});
   }
   if(!meshes.length)throw Error('No visible soft assemblies');
   results.push({j,t,groups,meshes});
   if([0,6,12,18,21].includes(j))pictures[j]=['nape77','hip','rear','low','full'].map(k=>shot(k));
 }
 return {summary:n,pictures,results};
})()
