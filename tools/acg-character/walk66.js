// A walk-only fitting layer. Read the final cloth and pendulum buffers, never feed
// corrections back into integration or the next pose. Distances are metres.
function walk65(view,role,pressureTargets=null){
 const T=THREE,S=smooth26,items=[];
 for(const {mesh:m} of view.meshes){
  if(!m.isSkinnedMesh||!m.geometry.drawRange.count)continue;
  const n=m.userData.name||m.name,b=n.split('.')[0],slot=m.userData.wardrobeSlot;
  let offset;
  if(role==='roen'){
   if(b==='Headband')offset=(p,x,y,z)=>{
    const rear=1-S(-.08,-.005,z);
    p.y+=.019*(1-rear)-.009*rear+.016*S(-.02,.046,z)*(1-S(.084,.105,z));
    p.z+=.012*rear+.031*S(.01,.095,z);
    p.x*=1-.04*rear-.11*S(-.105,-.071,z)*(1-S(-.035,.003,z))-.065*S(.03,.08,z);
   };
   if(b==='Monitor')offset=p=>{p.z+=.027;p.y+=.009};

   if(n==='Tool loop')offset=(p,x,y,z)=>{
    const free=1-S(.961,.992,y);
    p.x+=.012*free*S(.06,.15,x);p.z+=.016*free*S(-.02,.075,z);p.y-=.012*free;p.z+=.016*(1-S(.056,.085,x));
   };

  }
  if(role==='yeh_chengxi'){
   if(slot==='pack'&&/^(Netting|Satchel|Crystal|Refraction|Snap hook)$/.test(b))
    offset=(p,x,y)=>{const w=b==='Snap hook'?1-S(1.055,1.12,y):1;p.x+=.054*w;p.z+=.067*w;if(b==='Crystal'||b==='Refraction'){p.y-=.016;p.x+=.005;p.z+=.003}};
   if(slot==='pack'&&/^(Tool roll|Tie\.00[23])$/.test(n))offset=p=>{p.x-=.022;p.z+=.028};
   if(slot==='bottoms'&&/^(Map wallet|Map flap|Map keeper|Map tape|Press stud|Pouch mount)$/.test(b))
    offset=p=>{p.x-=b==='Pouch mount' ? .010+.011*(1-S(-.179,-.153,p.x)) : .022};
   if(slot==='pack'&&b==='Strap end')offset=(p,x,y,z)=>{
    const w=(1-S(1.122,1.187,y))*(1-S(.079,.128,z));
    p.x-=Math.sign(x)*.038*w;p.z+=.030*w;
   };
   if(b==='Wrist tie')offset=(p,x)=>{p.z+=.006*S(.44,.47,Math.abs(x))};
  }
  if(role==='amemori_sumiha'){
   if(slot==='bottoms'){
    if(b==='Clasp')offset=p=>{p.x+=Math.sign(p.x)*.015;p.z+=.009;p.y+=.018};
    if(b==='Waist sling')offset=(p,x,y,z)=>{
     const w=S(.868,.982,y)*(1-S(1.04,1.115,y));
     p.x+=Math.sign(x)*.012*w*S(.04,.13,Math.abs(x));p.y+=.018*w;
     p.z+=w*(.009-.027*(1-S(-.15,.015,z)));
     const underHand=(1-S(.93,.99,y))*S(.125,.19,Math.abs(x));
     p.x-=Math.sign(x)*.005*underHand;p.z+=.009*underHand;p.y+=.014*underHand;
    };
    if(b==='Knife pleat')offset=(p,x,y)=>{p.x-=Math.sign(x)*.009*S(.095,.145,Math.abs(x))*S(.86,.971,y)*(1-S(1.02,1.087,y))};
    if(b==='Pennant')offset=(p,x,y)=>{const w=S(.68,.845,y)*(1-S(1.01,1.067,y));p.x+=.014*w;p.z-=.032*w+.014*S(.97,1.035,y)};
    if(b==='Prayer slip')offset=(p,x,y)=>{p.x+=.021*S(.86,.97,y)*(1-S(.99,1.079,y));p.z+=.024*(1-S(.91,1.02,y))+.016*S(.98,1.045,y);p.x-=.005*S(.96,1.025,y)};
    if(/^(Game strap|Game strap cord|Pocket game ivory|Pocket game shell|Key|D pad|Screen|Tab)$/.test(b))
     offset=(p,x,y)=>{const w=1-S(.99,1.105,y);p.x+=.014*w;p.z+=.030*w+.016*S(1.01,1.055,y)};
    if(/^(Hip pocket|Pocket binding|Pocket flap|Utility strap|Clip)$/.test(b))offset=(p,x,y,z)=>p.set(x,y,z);
   }
   if(slot==='pack'&&/^(Lantern|Dapple|Holder)$/.test(b))
    offset=(p,x,y)=>{const w=b==='Holder'?1-S(1.12,1.177,y):1;p.z-=.024*w};
  }
  const beforePressure=slot==='bottoms'&&/^(Clasp|Waist sling|Pennant|Knife pleat)$/.test(b);
  if(!offset||beforePressure!==!!pressureTargets)continue;
  if(pressureTargets){
   const entry=pressureTargets.find(t=>t.m===m);
   if(!entry)throw Error('Missing garment pressure target '+n);
   entry.walkOffset=offset;
   continue;
  }
  const src=m.geometry,geo=src.clone(),rest=src.attributes.position.clone();
  items.push({m,src,geo,rest,offset,name:n});
 }
 if(!pressureTargets&&role==='amemori_sumiha')thigh66(view,items);
 const restore=()=>{for(const {m,geo,src} of items)if(m.geometry===geo)m.geometry=src};
 return {restore,dispose(){restore();for(const {geo} of items)geo.dispose()},
  draw(){
   const p=new T.Vector3();
   for(const {m,src,geo,rest,offset} of items){
    if(m.geometry!==src||!m.visible)continue;
    const pos=geo.attributes.position;
    for(let i=0;i<pos.count;i++){
     p.fromBufferAttribute(src.attributes.position,i);
     offset(p,rest.getX(i),rest.getY(i),rest.getZ(i));
     pos.setXYZ(i,p.x,p.y,p.z);
    }
    pos.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
    m.geometry=geo;
   }
  }};
}
