 const prior181=rest.map(face=>face.map(()=>new V()));
 // Move toward the longer edge on its existing chord. Account for shortening
 // on the free span with the same material gradient as the length constraint.
 function transport181(){
  const g=Array.from({length:41},()=>new V()),v=new V(),u=new V(),a=new V(),b=new V();
  const save=Array.from({length:41},()=>new V());
  for(let f=0;f<2;f++){
   const p=draw154[f],q=rest[f],orig=prior181[f];
   for(let i=0;i<N;i++)orig[i].copy(p[i]);
   for(let it=0;it<6;it++)for(let r=1;r<40;r++)for(let j=1;j<W-1;j++){
    const i=r*W+(it%2?W-1-j:j);
    const l=p[i].distanceTo(p[i-1]),h=p[i].distanceTo(p[i+1]);
    const L=q[i].distanceTo(q[i-1]),H=q[i].distanceTo(q[i+1]);
    if(Math.max(l/L,h/H)<3)continue;
    const sign=h*L>l*H?1:-1;
    const step=Math.min(.002,.5*Math.abs(h*L-l*H)/(L+H));
    p[i].lerp(p[i+sign],step/Math.max(1e-9,sign>0?h:l));
   }
   for(let c=0;c<W;c++){
   const p=draw154[f],q=rest[f];
   let goal=0;
   for(let r=0,i=c;r<=40;r++,i+=W){
    save[r].copy(orig[i]);if(r)goal+=q[i].distanceTo(q[i-W]);
   }

   for(let it=0;it<5;it++)for(let j=1;j<40;j++){
    const r=it%2?40-j:j,i=r*W+c;
    const l=p[i].distanceTo(p[i-W]),h=p[i].distanceTo(p[i+W]);
    const L=q[i].distanceTo(q[i-W]),H=q[i].distanceTo(q[i+W]);
    if(Math.max(l/L,h/H)<3)continue;
    const sign=h*L>l*H?1:-1;
    const step=Math.min(.003,.5*Math.abs(h*L-l*H)/(L+H));
    p[i].lerp(p[i+sign*W],step/Math.max(1e-9,sign>0?h:l));

   }

   for(let k=0;k<=28;k++){
    let length=0,den=0;
    for(let r=1,i=c+W;r<=40;r++,i+=W){
     u.subVectors(p[i],p[i-W]);length+=u.length();u.normalize();
     if(r>13){
      const w=g[r-1].subVectors(v,u);
      a.copy(p[i-W]);clear(a,f,i-W,.006);
      if(a.distanceTo(p[i-W])>1e-8){a.sub(p[i-W]).normalize();w.addScaledVector(a,-w.dot(a));}
      den+=w.lengthSq();
     }
     v.copy(u);
    }
    const error=goal-length;
    if(Math.abs(error)<.00012)break;
    if(k===28||den<1e-7){
     for(let r=1;r<40;r++)p[r*W+c].copy(save[r]);break;
    }
    for(let r=13;r<40;r++){
     const i=r*W+c;
     b.copy(p[i]).addScaledVector(g[r],Math.max(-.0007,Math.min(.0007,.7*error/den)));
     a.copy(b);clear(a,f,i,.0045);
     if(a.distanceTo(b)<1e-8)p[i].copy(b);
    }
   }
  }}
 }
