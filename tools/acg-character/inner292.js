 // Slide the inner yarn along its offset sphere. Use the derivative of
 // total longitudinal length and preserve every incident wall class.
 function inner292(s,passes){
  const {world:x,lining:y,innerCut:q,gap,width:w,fans}=s;
  const a=new V(),b=new V(),n=new V(),g=new V(),normal=new V(),step=new V(),old=new V();
  function valid(fan,save){
   for(const f of fan){
    const {i,j,k,axis,scale,sign}=f;
    const z=axis.dot(g.subVectors(y[i],x[i]).add(a.subVectors(y[j],x[j])).add(b.subVectors(y[k],x[k])))*scale;
    const jac=sign*axis.dot(n.crossVectors(a.subVectors(y[j],y[i]),b.subVectors(y[k],y[i])));
    const flags=(z<.5?1:0)|(z<0?2:0)|(jac<0?4:0);
    if(save)f.before=flags;
    else if(flags&~f.before)return false;
   }
   return true;
  }
  const residual=new Float64Array(w);
  for(let i=w;i<y.length;i++)residual[i%w]+=y[i].distanceTo(y[i-w])-q[i].distanceTo(q[i-w]);
  const reference=y.map((p,i)=>p.clone().sub(x[i]).normalize());
  for(let pass=0;pass<passes;pass++)for(let j=w;j<y.length;j++){
   const i=pass%2?y.length-1-j+w:j,c=i%w;
   if(gap[i]<1e-8||Math.abs(residual[c])<1e-5)continue;
   const p=y[i],up=i-w,down=i+w<y.length?i+w:i;
   const left=c?i-1:i,right=c<w-1?i+1:i;
   const e=p.distanceTo(y[up])-q[i].distanceTo(q[up]),h=p.distanceTo(y[down])-q[i].distanceTo(q[down]);
   const l=p.distanceTo(y[left])-q[i].distanceTo(q[left]),r=p.distanceTo(y[right])-q[i].distanceTo(q[right]);
   const cost=residual[c]**2+.35*(e*e+h*h)+.5*(l*l+r*r);
   normal.subVectors(p,x[i]).normalize();
   step.subVectors(p,y[up]).normalize().add(a.subVectors(p,y[down]).normalize());
   step.addScaledVector(normal,-step.dot(normal));
   step.multiplyScalar(-residual[c]/(.12+step.lengthSq()));
   if(step.lengthSq()>gap[i]*gap[i]*.04)step.setLength(.2*gap[i]);
   old.copy(p);valid(fans[i],true);
   let ok=false;
   for(let amount=1;amount>.1;amount*=.5){
    p.copy(normal).multiplyScalar(gap[i]).addScaledVector(step,amount).normalize();
    if(p.dot(reference[i])<.91)continue;
    p.multiplyScalar(gap[i]).add(x[i]);
    const u=p.distanceTo(y[up])-q[i].distanceTo(q[up]),v=p.distanceTo(y[down])-q[i].distanceTo(q[down]);
    const m=p.distanceTo(y[left])-q[i].distanceTo(q[left]),t=p.distanceTo(y[right])-q[i].distanceTo(q[right]);
    const next=residual[c]+u+v-e-h;
    if(Math.abs(next)>=Math.abs(residual[c])||next*next+.35*(u*u+v*v)+.5*(m*m+t*t)>=cost)continue;
    if(!valid(fans[i],false))continue;
    residual[c]=next;ok=true;break;
   }
   if(!ok)p.copy(old);
  }
 }
