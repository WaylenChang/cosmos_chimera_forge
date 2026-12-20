// Retain both material primitives and their shared edges. Each half has
// 41 sections. The lining owns stations 0..7, the shell returns via 8..14.
function hood33(meshes){
 const V=THREE.Vector3,S=smooth26,shapes=new Map();
 for(const sign of [-1,1]){
  const group=meshes.filter(m=>/^Hood/.test(m.name)&&Math.sign(m.geometry.attributes.position.getX(0))===sign);
  const shell=group.find(m=>m.name.endsWith('_1')),inner=group.find(m=>m.name.endsWith('_2'));
  const binding=group.find(m=>m.name.startsWith('Hood_binding')),stitch=group.find(m=>m.name.startsWith('Hood_stitch'));
  if(group.length!==4||!shell||!inner||!binding||!stitch)throw Error('Hood sections missing');
  for(const m of group){
   const p=m.geometry.attributes.position;
   if(p.count!==(m===shell?381:328))throw Error('Unexpected hood topology');
   shapes.set(m,p.clone());
  }
  const src=inner.geometry.attributes.position;
  function write(m,i,v){shapes.get(m).setXYZ(i,v.x,v.y,v.z)}
  for(let i=0;i<=40;i++){
   const u=i/40,wide=S(0,.25,u),back=S(.42,.91,u);
   const foot=new V().fromBufferAttribute(src,8*i),edge=new V().fromBufferAttribute(src,8*i+7);
   const reach=edge.clone().sub(foot);
   const radial=new V(reach.x,0,reach.z).normalize();
   const rise=reach.y;
   // A folded hem turns back on itself over a narrow seam allowance.
   // Keep the lining close to the outer cloth through the entire return.
   const flutter=(.004*Math.sin(u*23)+.003*Math.cos(u*39))*wide*(1-S(.9,1,u));
   const surface=t=>{
    const p=foot.clone().lerp(edge,t);
    // Turn the free edge down over the shoulder, then gather at the nape.
    const drop=S(.22,.44,u)*(.008+.02*back+.027*S(.74,1,u));
    p.y=foot.y+rise*t*(.96-.08*back)+flutter*t-drop*S(.48,1,t);
    p.y+=wide*(.013-.048*back)*Math.sin(Math.PI*t);
    p.x*=1-.055*S(.16,.4,u)*t;
    p.z-=.029*back*Math.sin(Math.PI*t);
    p.z+=.016*back*t*t;
    p.y+=.015*wide*(1-back)*t;
    p.x+=sign*.009*(1-S(.15,.28,u))*S(0,.09,u);
    p.z-=.005*(1-S(.17,.28,u));
    p.addScaledVector(radial,wide*(.005*Math.sin(t*Math.PI)+.004*Math.sin(3*Math.PI*t+u*9)*Math.sin(t*Math.PI)));
    p.y+=wide*.003*Math.sin(2*Math.PI*t+u*12)*Math.sin(t*Math.PI);
    return p;
   };
   const station=(t,outer)=>{
    const p=surface(t);
    if(!outer)return p;
    const tangent=surface(Math.min(1,t+.07)).sub(surface(Math.max(0,t-.07)));
    const normal=radial.clone().multiplyScalar(tangent.y);
    normal.y=-tangent.dot(radial);
    return p.addScaledVector(normal.normalize(),.0034*(.35+.65*wide));
   };
   const start=i===0?0:i===40?366:15+(i-1)*9;
   const end=i===0||i===40;
   for(let k=0;k<=7;k++){
    const p=station(k/7,false);
    write(inner,i*8+k,p);
    if(end||k===0||k===7)write(shell,start+(end?k:k/7),p);
   }
   for(let k=0;k<7;k++)write(shell,start+(end?8:2)+k,station((6.85-k*1.12)/7,true));
   for(const m of [binding,stitch]){
    const rim=m===binding,c=station(rim?1:.34,!rim),r=rim?.0023:.00085;
    for(let j=0;j<8;j++){
     const angle=j*Math.PI/4,p=c.clone().addScaledVector(radial,r*Math.cos(angle));
     p.y+=r*Math.sin(angle);write(m,i*8+j,p);
    }
   }
  }
 }
 return shapes;
}




