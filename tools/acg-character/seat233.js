// Only the sewn shoulder can support the webbing. Free folds stay unloaded.
   const support233=[];
   if(rain)for(const q of view.fabric26.parts){
    if(!q.binding||!q.mesh.visible)continue;
    const position=q.geo.attributes.position;
    for(let r=0;r<=20;r++)for(let c=0;c<=8;c++)for(const offset of [0,2337]){
     const i=offset+r*57+c,v=new V().fromBufferAttribute(position,i);
     q.mesh.boneTransform(i,v);
     support233.push(v.applyMatrix4(q.mesh.matrixWorld).applyMatrix4(frame));
    }
   }
   function seat233(profile){
    const pressure=new Float64Array(profile.length),box=new T.Box3(),tri=new T.Triangle(),delta=new V(),n=new V();
    for(let j=0;j+1<profile.length;j++){
     const a=profile[j],b=profile[j+1];
     if(!a.rails[0].active&&!b.rails[0].active)continue;
     n.addVectors(a.n,b.n).normalize();
     box.makeEmpty();
     for(const ring of [a.ring,b.ring])for(const p of ring)box.expandByPoint(p.v);
     box.expandByScalar(.014);
     const width=a.ring.length/2;
     let load=0;
     function sample(p,x,y,z){
      tri.set(x,y,z).closestPointToPoint(p,delta);
      delta.subVectors(p,delta);
      const depth=delta.dot(n);
      if(depth<-.002||depth>.014)return;
      const lateral=delta.addScaledVector(n,-depth).length();
      load=Math.max(load,(depth+.002)*(1-S(.002,.005,lateral))*(1-S(.010,.014,depth)));
     }
     for(const p of support233)if(box.containsPoint(p)){
      for(let k=0;k<a.ring.length;k++){
       if(k%width===width-1)continue;
       const x=a.ring[k].v,y=a.ring[k+1].v,z=b.ring[k].v,w=b.ring[k+1].v;
       sample(p,x,y,z);sample(p,y,z,w);
      }
     }
     pressure[j]=Math.max(pressure[j],load);
     pressure[j+1]=load;
    }
    for(const [j,r] of profile.entries()){
     if(!r.rails[0].active)continue;
     let lift=0;
     for(let k=Math.max(0,j-3);k<=Math.min(j+3,profile.length-1);k++)
      lift=Math.max(lift,pressure[k]*(1-S(0,4,Math.abs(j-k))));
     if(lift)for(const a of r.ring)a.v.addScaledVector(r.n,lift);
    }
   }
