// Slide a webbing section medially when its outer edge meets the armhole.
   const support234=[];
   if(rain)for(const q of view.fabric26.parts){
    if(!q.binding||!q.mesh.visible)continue;
    const position=q.geo.attributes.position;
    for(let r=0;r<=20;r++)for(let c=0;c<=8;c++)for(const offset of [0,2337]){
     const i=offset+r*57+c,v=new V().fromBufferAttribute(position,i);
     q.mesh.boneTransform(i,v);
     support234.push(v.applyMatrix4(q.mesh.matrixWorld).applyMatrix4(frame));
    }
   }
   function seat234(profile){
    const pressure=new Float64Array(profile.length);
    const side=Math.sign(profile[0].c.x);
    const edges=profile.map(r=>r.ring.reduce((a,b)=>side*a.v.x>side*b.v.x?a:b).v);
    const edge=new V(),offset=new V();
    for(let j=0;j+1<profile.length;j++){
     if(!profile[j].rails[0].active&&!profile[j+1].rails[0].active)continue;
     const a=edges[j],b=edges[j+1];
     edge.subVectors(b,a);
     const den=Math.max(1e-10,edge.y**2+edge.z**2);
     for(const p of support234){
      offset.subVectors(p,a);
      const t=Math.min(1,Math.max(0,(offset.y*edge.y+offset.z*edge.z)/den));
      offset.addScaledVector(edge,-t);
      const gap=side*offset.x;
      if(gap>.003||gap<-.016)continue;
      const load=Math.min(.012,.003-gap)*(1-S(.004,.010,Math.hypot(offset.y,offset.z)))*S(-.016,-.011,gap);
      pressure[j]=Math.max(pressure[j],load);
      pressure[j+1]=Math.max(pressure[j+1],load);
     }
    }
    for(const [j,r] of profile.entries()){
     if(!r.rails[0].active)continue;
     let slide=0;
     for(let k=Math.max(0,j-3);k<=Math.min(j+3,profile.length-1);k++)
      slide=Math.max(slide,pressure[k]*(1-S(0,4,Math.abs(j-k))));
     for(const a of r.ring)a.v.x-=side*slide;
    }
   }
