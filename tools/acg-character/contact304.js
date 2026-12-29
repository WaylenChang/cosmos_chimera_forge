 const face303=new THREE.Triangle(),closest303=new V();
 function nearest303(v,range){
  // On shared edges use original skin order, independent of BVH traversal.
  const eps=1e-15;
  let best=range*range,id=Infinity,contact;
  function scan(node){
   if(node.box.distanceToPoint(v)**2>best+eps)return;
   if(!node.a){scan(node.left);scan(node.right);return}
   for(const row of node.a){
    if(row.box.distanceToPoint(v)**2>best+eps)continue;
    face303.set(...row.p).closestPointToPoint(v,closest303);
    const d=closest303.distanceToSquared(v);
    if(d>best+eps||Math.abs(d-best)<=eps&&row.id>=id)continue;
    id=row.id;
    best=d;
    const normal=face303.getNormal(new V());
    contact={normal,depth:normal.dot(closest303)-normal.dot(v)};
   }
  }
  scan(root);
  return contact;
 }
 function correct303(active){
  // Rotate each yarn about its fixed attachment. Apply the same rigid
  // rotation to the lining so both path lengths and the gauge survive.
  const state=new Map(),arm=new V(),axis=new V(),p=new V(),jac=new V();
  const rotate=(out,v,u)=>out.copy(v).applyAxisAngle(axis.copy(u).normalize(),u.length());
  for(const s of active){
   const w=s.width,points=Array.from({length:w},()=>[]),spin=points.map(()=>new V());
   for(let i=w;i<s.n;i++){
    const c=nearest303(s.world[i],.035);
    if(!c)continue;
    c.depth+=s.gap[i]+.0006;
    c.delta=s.world[i].clone().sub(s.world[i%w]);
    points[i%w].push(c);
   }
   state.set(s,{points,spin,next:spin.map(()=>new V())});
  }
  for(let k=0;k<160;k++){
   for(const s of active){
    const {points,spin,next}=state.get(s),w=s.width;
    for(let i=0;i<w;i++){
     const l=i?spin[i-1]:state.get(s.prev)?.spin[w-1]||spin[i];
     const r=i<w-1?spin[i+1]:state.get(s.next)?.spin[0]||spin[i];
     const u=next[i].copy(l).add(r).multiplyScalar(.5);
     for(const c of points[i]){
      rotate(arm,c.delta,u);
      const depth=c.depth-p.subVectors(arm,c.delta).dot(c.normal);
      if(depth<=0)continue;
      jac.crossVectors(arm,c.normal);
      u.addScaledVector(jac,depth/(jac.lengthSq()+.00005)).clampLength(0,.22);
     }
    }
   }
   for(const a of state.values())[a.spin,a.next]=[a.next,a.spin];
  }
  for(const s of active){
   const {spin}=state.get(s);
   for(let i=0;i<s.n;i++){
    const root=s.world[i%s.width],u=spin[i%s.width];
    if(!u.lengthSq())continue;
    for(const x of [s.world[i],s.lining[i]]){
     if(x!==root)rotate(x,x.sub(root),u).add(root);
    }
   }
  }
 }
