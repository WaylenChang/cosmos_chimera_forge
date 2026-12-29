 // Match the two selvages in pattern space before the character moves.
 function ring290(pieces){
  for(const part of ['Red skirt','Over skirt']){
   const group=pieces.filter(s=>s.part===part&&!s.ribbon&&!s.tube);
   if(group.length<2)continue;
   const claimed=new Set();
   for(const s of group){
    let best=Infinity;
    for(const t of group){
     if(t===s||s.n!==t.n||s.width!==t.width)continue;
     let sum=0;
     for(let i=0;i<s.n;i+=s.width)sum+=s.pattern[i+s.width-1].distanceToSquared(t.pattern[i]);
     if(sum<best){s.next=t;best=sum}
    }
    if(!s.next||claimed.has(s.next))throw Error('Ambiguous pleat join');
    claimed.add(s.next);
    s.next.prev=s;
   }
  }
 }
 function cloth290(pieces,passes){
  const d=new V(),axis=new V(),force=new V(),step=new V();
  const panels=pieces.filter(s=>!s.tube);
  for(const s of panels){
   const {world:p,pattern:q,width:w}=s;
   if(!s.restWidth){
    s.restWidth=q.map((v,i)=>i%w?v.distanceTo(q[i-1]):0);
    s.join=q.map((v,i)=>s.next&&i%w===w-1?v.distanceTo(s.next.pattern[i+1-w]):0);
    s.offset=q.map(()=>new V());
   }
   if(s.next)for(let i=w-1;i<p.length;i+=w){
    const delta=s.offset[i].subVectors(s.next.world[i+1-w],p[i]);
    if(delta.length()>s.join[i])delta.setLength(s.join[i]);
   }
  }
  for(let r=1;r<Math.max(...panels.map(s=>s.n/s.width));r++){
   for(let it=0;it<passes;it++){
    let peak=0;
    for(let m=0;m<panels.length;m++){
     const s=panels[it%2?panels.length-1-m:m],{world:p,width:w}=s,first=r*w;
     if(first>=p.length)continue;
     for(let k=0;k<w;k++){
      const c=it%2?w-1-k:k,i=first+c;
      const x=p[i],origin=p[i-w],pitch=s.length[i];
      if(pitch<1e-8)continue;
      axis.subVectors(x,origin).normalize();
      force.setScalar(0);
      for(let j=c-1;j<=c+1;j+=2){
       if(j<0||j>=w)continue;
       const len=d.subVectors(p[first+j],x).length();
       if(len<1e-9)continue;
       const error=len-s.restWidth[first+Math.max(c,j)];
       force.addScaledVector(d,error*(error>0?1:.2)/len);
      }
      const seam=s.next&&(c===0||c===w-1);
      if(seam){
       if(c===0) d.subVectors(s.prev.world[i+w-1],x).add(s.prev.offset[i+w-1]);
       else d.subVectors(s.next.world[first],x).sub(s.offset[i]);
       force.addScaledVector(d,4);
      }
      force.addScaledVector(axis,-force.dot(axis));
      peak=Math.max(peak,force.lengthSq());
      step.copy(force).multiplyScalar(seam?.18:c===0||c===w-1?.72:.48);
      if(step.lengthSq()>pitch*pitch*.09)step.setLength(.3*pitch);
      x.sub(origin).add(step).setLength(pitch).add(origin);
     }
    }
    if(peak<1e-12)break;
   }
  }
 }
