 // Search the gauge sphere along the projected length gradient and along
 // both sides of it when neighbouring faces constrain the direct step.
 function tighten307(s){
  const {world:x,lining:y,innerCut:q,gap,width:w,fans}=s;
  const a=new V(),b=new V(),d=new V(),n=new V(),axis=new V(),side=new V(),old=new V(),best=new V(),normal=new V();
  function valid(fan,save){
   for(const f of fan){
    const {i,j,k,axis,sign,scale}=f;
    const h=axis.dot(d.subVectors(y[i],x[i]).add(a.subVectors(y[j],x[j])).add(b.subVectors(y[k],x[k])))*scale;
    const det=sign*axis.dot(n.crossVectors(a.subVectors(y[j],y[i]),b.subVectors(y[k],y[i])));
    const flags=(h<.5?1:0)|(h<0?2:0)|(det<0?4:0);
    if(save)f.old307=flags;
    else if(flags&~f.old307)return false;
   }
   return true;
  }
  const residual=new Float64Array(w);
  for(let i=w;i<y.length;i++)residual[i%w]+=y[i].distanceTo(y[i-w])-q[i].distanceTo(q[i-w]);
  if(!residual.some(v=>Math.abs(v)>.0001))return;
  const ref=y.map((p,i)=>p.clone().sub(x[i]).normalize());
  for(let pass=0;pass<8;pass++)for(let j=w;j<y.length;j++){
   const i=pass%2?y.length+w-1-j:j,c=i%w;
   if(Math.abs(residual[c])<.00005||gap[i]<1e-8)continue;
   const p=y[i],up=i-w,down=i+w<y.length?i+w:i,left=c?i-1:i,right=c<w-1?i+1:i;
   const span=()=>p.distanceTo(y[up])+p.distanceTo(y[down]);
   const widthCost=()=> (p.distanceTo(y[left])-q[i].distanceTo(q[left]))**2+(p.distanceTo(y[right])-q[i].distanceTo(q[right]))**2;
   const original=span();
   normal.subVectors(p,x[i]).normalize();
   axis.subVectors(p,y[up]).normalize().add(a.subVectors(p,y[down]).normalize());
   axis.addScaledVector(normal,-normal.dot(axis));if(axis.lengthSq()<1e-12)continue;axis.normalize().multiplyScalar(-Math.sign(residual[c]));
   side.crossVectors(normal,axis);
   old.copy(p);best.copy(p);valid(fans[i],true);
   let cost=residual[c]**2+.04*widthCost(),remain=residual[c];
   for(const h of [.36,.12,.04,.012])for(const angle of [0,1,-1]){
    p.copy(normal).addScaledVector(axis,angle?h*.54:h).addScaledVector(side,h*angle*.84).normalize();
    if(p.dot(ref[i])<.7)continue;
    p.multiplyScalar(gap[i]).add(x[i]);
    const r=residual[c]+span()-original;
    if(Math.abs(r)>=Math.abs(remain)-1e-9)continue;
    const score=r*r+.04*widthCost()+.01*p.distanceToSquared(old);
    if(score>=cost-1e-13||!valid(fans[i],false))continue;
    best.copy(p);cost=score;remain=r;
   }
   p.copy(best);residual[c]=remain;
  }
 }
