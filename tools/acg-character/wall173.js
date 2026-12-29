 // Project the inner face onto positive signed area and preserve gauge
 // by restricting each displacement to the tangent of its offset sphere.
 const changed173=new Int8Array(N);
 function wall173(f,face,field,gauge,inward){
  // A unit vector with a normal component of 0.6 before renormalising
  // retains at least half of the nominal projected thickness.
  const ref=temp172;
  changed173.fill(0);
  let epoch=1;
  function restrict(i){
   const v=field[i],d=v.dot(ref[i]);
   if(d<.6)v.addScaledVector(ref[i],.6-d).normalize();
  }
  for(let i=0;i<N;i++){
   lining171(f,Math.floor(i/W),i%W,i);
   ref[i].copy(u).normalize();
   restrict(i);
  }
  const e=new V(),h=new V(),n=new V(),a=new V(),b=new V(),c=new V();
  function tangent(g,i){
   if(i<W||i>=N-W)return g.setScalar(0);
   return g.addScaledVector(field[i],-field[i].dot(g));
  }
  function step(i,g,s){
   if(!g.lengthSq())return;
   field[i].addScaledVector(g,s/gauge[i]).normalize();
   restrict(i);
   changed173[i]=epoch;
  }
  function triangle(i,j,k,pass){
   // A satisfied face only needs revisiting after an incident update.
   if(changed173[i]<pass&&changed173[j]<pass&&changed173[k]<pass)return;
   e.subVectors(face[j],face[i]);h.subVectors(face[k],face[i]);
   n.crossVectors(e,h);
   const area=n.length();
   if(area<1e-12)return;
   n.divideScalar(area);
   const x=field[i],y=field[j],z=field[k];
   const dx=gauge[i],dy=gauge[j],dz=gauge[k];
   if(pass<9){
    const deficit=.78*(dx+dy+dz)-inward*(dx*n.dot(x)+dy*n.dot(y)+dz*n.dot(z));
    if(deficit>0){
     tangent(a.copy(n),i);tangent(b.copy(n),j);tangent(c.copy(n),k);
     const gain=inward*Math.min(.0007,.5*deficit/(.1+a.lengthSq()+b.lengthSq()+c.lengthSq()));
     step(i,a,gain);step(j,b,gain);step(k,c,gain);
    }
   }
   e.addScaledVector(y,dy).addScaledVector(x,-dx);
   h.addScaledVector(z,dz).addScaledVector(x,-dx);
   b.crossVectors(h,n);
   const error=.27*area-e.dot(b);
   if(error<=0)return;
   c.crossVectors(n,e);
   a.addVectors(b,c).negate();
   tangent(a,i);tangent(b,j);tangent(c,k);
   const gain=.9*error/(1e-10+a.lengthSq()+b.lengthSq()+c.lengthSq());
   step(i,a,gain);step(j,b,gain);step(k,c,gain);
  }
  for(let pass=0;pass<12;pass++){
   epoch=pass+1;
   for(let v=0;v<N-W;v++){
    const i=pass%2?N-W-1-v:v;
    if(i%W===W-1)continue;
    triangle(i,i+1,i+W+1,pass);
    triangle(i,i+W+1,i+W,pass);
   }
  }
 }
