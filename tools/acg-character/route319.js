 // A raised thigh supports a fan of warp paths. Follow its changing
 // axis rather than forcing those paths to stay below the waistband.
 function routes319(view,panels){
  const bones=view.meshes.find(o=>o.mesh.userData.fittingOnlyLayer==='body').mesh.skeleton.bones;
  const at=name=>bones.find(b=>b.name===name).getWorldPosition(new V());
  const up=at('Spine').sub(at('Hips')).normalize();
  const legs=['Left','Right'].map(side=>{
   const a=at(side+'UpperLeg'),axis=at(side+'LowerLeg').sub(a).normalize();
   const load=THREE.MathUtils.smoothstep(axis.dot(up),-.68,-.06);
   return {a,axis,load};
  });
  for(const s of panels){
   s.route319=null;
   if(!s.next)continue;
   const {world:x,width:w,n}=s;
   const pin=x[Math.floor(w/2)];
   const leg=legs.reduce((u,v)=>u.a.distanceToSquared(pin)<v.a.distanceToSquared(pin)?u:v);
   const {a,axis,load}=leg;
   if(!load)continue;
   const normal=pin.clone().sub(a);
   normal.addScaledVector(axis,-normal.dot(axis)).normalize();
   const along=axis.dot(pin)-axis.dot(a);
   // Keep the free margin open away from the thigh. Where a warp
   // crosses the cylinder, use its sewn side to choose the support.
   const radial=new V();
   let closest=1;
   for(let i=w;i<n;i+=w){
    radial.subVectors(x[i+(w>>1)],a);
    const t=radial.dot(axis);
    if(t>.025)closest=Math.min(closest,radial.addScaledVector(axis,-t).length());
   }
   const gain=load*(1-THREE.MathUtils.smoothstep(closest,.065,.108));
   if(gain>0)s.route319={axis,normal,a,gain};
  }
 }
 const tangentDir319=new V();
 function bend319(s,i,x,origin,pitch){
  const {axis,normal,a,gain}=s.route319;
  const t=axis.dot(x)-axis.dot(a);
  if(t<.012||t>.34)return;
  const radius=(s.fabric.give?.081:.093)-.075*Math.max(0,t-.095);
  const signed=normal.dot(x)-normal.dot(a);
  if(signed>=radius)return;
  const dir=tangentDir319.subVectors(x,origin),dot=dir.dot(normal);
  dir.addScaledVector(normal,-dot);
  if(dot>=.92*pitch||dir.lengthSq()<1e-15)return;
  const d=dot+gain*THREE.MathUtils.smoothstep(t,.012,.064)*Math.min(radius-signed,.92*pitch-dot);
  x.copy(origin).addScaledVector(normal,d).add(dir.setLength(Math.sqrt(Math.max(0,pitch*pitch-d*d))));
 }
