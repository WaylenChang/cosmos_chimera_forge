 // Minimize shear, stretch and bending on the product of fixed-length
 // warp segments. A turn moves every downstream particle of its yarn.
 function relax305(panels,steps){
  const edge=new V(),force=new V(),offset=new V();
  for(const s of panels){
   s.ref305??=s.world.map(()=>new V());
   s.force305??=s.world.map(()=>new V());
   s.increment305??=s.world.map(()=>new V());
   s.world.forEach((p,i)=>s.ref305[i].copy(p));
  }
  for(let pass=0;pass<steps;pass++){
   for(const s of panels)for(let i=0;i<s.n;i++)
    s.force305[i].subVectors(s.ref305[i],s.world[i]).multiplyScalar(.025);
   for(const s of panels){
    const {world:x,pattern:q,width:w,force305:f}=s;
    function link(i,t,j,k){
     const size=edge.subVectors(t.world[j],x[i]).length();
     if(size<1e-10)return;
     const d=k*(size-q[i].distanceTo(t.pattern[j]))/size;
     f[i].addScaledVector(edge,d);t.force305[j].addScaledVector(edge,-d);
    }
    for(let i=w;i<s.n;i++){
     if(i%w){
      link(i,s,i-1,1);
      link(i,s,i-w-1,.22);link(i-1,s,i-w,.22);
     }else if(s.prev)link(i,s.prev,i+w-1,3);
     if(i>=2*w)link(i,s,i-2*w,.35);
    }
   }
   for(const s of panels){
    const {world:x,width:w,force305:f,increment305:d,length}=s;
    for(let i=s.n-1;i>=w;i--){
     if(i+w<s.n)f[i].add(f[i+w]);
     edge.subVectors(x[i],x[i-w]).normalize();
     force.copy(f[i]).addScaledVector(edge,-edge.dot(f[i]));
     const count=Math.ceil((s.n-i)/w);
     d[i].copy(force).multiplyScalar(.18/(count*count));
    }
    for(let i=w;i<s.n;i++){
     edge.subVectors(x[i],x[i-w]).add(d[i-w]);
     offset.copy(edge).add(d[i]).setLength(length[i]).sub(edge);
     d[i].copy(offset).add(d[i-w]);
     x[i].add(d[i]);
    }
   }
  }
 }
