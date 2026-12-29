 // Interpolate both hip coordinates and the measured radial envelope.
 // A sloping obstacle permits sliding uphill instead of stretching a warp.
 const prior=field.slice(),oldHip=new M(),hip=new M(),toWorld=new M();
 const local318=new V(),other318=new V(),normal318=new V();
 let valid318=false;
 function advance318(){
  prior.set(field);oldHip.copy(inv);
  update();
  if(!valid318){prior.set(field);oldHip.copy(inv);valid318=true}
 }
 function frame318(t){
  for(let i=0;i<16;i++)hip.elements[i]=oldHip.elements[i]*(1-t)+inv.elements[i]*t;
  toWorld.copy(hip).invert();
 }
 function slide318(node,t,gap,base){
  const x=local318.copy(node.x).applyMatrix4(hip);
  const r=Math.hypot(x.x,x.z),v=(x.y-limit)*100;
  if(r<.025||v<1||v>=H-2)return;
  const u=W*(.5+Math.atan2(x.x,x.z)/wrap),a=Math.floor(u),b=Math.floor(v);
  const sample=(k,j)=>{const i=at(k,j);return prior[i]*(1-t)+field[i]*t};
  const line=j=>sample(a,j)*(1-u+a)+sample(a+1,j)*(u-a);
  const radius=line(b)*(1-v+b)+line(b+1)*(v-b);
  const load=smooth26(.165,.225,radius);
  if(!load)return;
  let depth=radius+gap-r;
  if(base){
   other318.copy(base).applyMatrix4(hip);
   // One-sided normal contact leaves both in-plane directions free.
   depth=Math.max(depth,(x.x*other318.x+x.z*other318.z)/r+.006-r);
  }
  if(depth<=0)return;
  const slope=Math.max(0,Math.min(3,(line(b-1)-line(b+1))*50));
  normal318.set(x.x/r,slope,x.z/r);
  x.addScaledVector(normal318,load*Math.min(depth,gap===.009?.002:.0004)/normal318.lengthSq());
  node.x.copy(x).applyMatrix4(toWorld);
  node.loaded318=true;
 }
