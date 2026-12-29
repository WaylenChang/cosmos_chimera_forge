// Resolve residual webbing motion on the two-edge fit after clothing contact.
// Both anchors follow the mounted support. Each cross-section moves as a unit.
function webbing232(){
 const V=THREE.Vector3,last=46;
 const nodes=Array.from({length:last+1},(_,j)=>({
  pin:j===0||j===last,start:new V(),end:new V(),x:new V(),last:new V(),v:new V(),
  target:new V(),axis:new V(),from:new V(),normal:new V(),flow:new V(),cut:new V(),
  shift:new V(),reach:.004*Math.sin(Math.PI*j/last)**2
 }));
 const fixed=[nodes[0],nodes[last]],free=nodes.slice(1,last);
 const links=[],delta=new V(),inverse=new THREE.Matrix3(),world=new THREE.Matrix4(),basis=new THREE.Matrix3();
 let ready=false;
 function fit(profile,pattern,frame,dt){
  if(profile.length!==61||pattern.count!==854)throw Error('Unexpected webbing cut');
  world.copy(frame).invert();
  basis.getNormalMatrix(world);inverse.setFromMatrix4(frame);
  let reset=!ready||dt<0||dt>.16;
  for(let j=0;j<=last;j++){
   const q=nodes[j],row=profile[j];
   q.start.copy(q.end);q.from.copy(q.normal);q.end.setScalar(0);
   for(const a of row.ring){
    q.end.add(a.v);
    if(row.rails[0].active)q.end.addScaledVector(a.v.axis,row.rails[0].d*(1-a.mix)+row.rails[1].d*a.mix);
    if(!links.length)q.cut.add(delta.fromBufferAttribute(pattern,a.i));
   }
   q.end.divideScalar(row.ring.length).applyMatrix4(world);
   q.normal.copy(row.n).applyMatrix3(basis).normalize();
   if(!links.length)q.cut.divideScalar(row.ring.length);
   if(q.end.distanceTo(q.start)>.35)reset=true;
  }
  if(!links.length){
   for(let j=1;j<=last;j++)for(const d of [1,2])if(j>=d){
    const a=nodes[j-d],b=nodes[j],len=a.cut.distanceTo(b.cut);
    if(!(len>1e-6))throw Error('Collapsed strap station');
    links.push({a,b,len,gain:(d===1?.45:.045)/(a.pin||b.pin?1:2),compression:.25});
   }
  }
  if(reset)for(const q of nodes){
   q.start.copy(q.end);q.from.copy(q.normal);q.x.copy(q.end);q.v.setScalar(0);
  }
  const {steps,h}=clothStep174(dt,reset?36:0);
  if(!steps)return;
  for(const q of nodes)q.flow.subVectors(q.end,q.start).multiplyScalar(1/(steps*h));
  solveFabric({fixed,free,links,steps,h,reset,drag:3,viscous:59,
   support(t){
    for(const q of free){
     q.target.lerpVectors(q.start,q.end,t);
     q.axis.lerpVectors(q.from,q.normal,t).normalize();
    }
   },
   air:(q,out)=>out.copy(q.flow),
   constrain(pass){
    for(const q of free){
     delta.subVectors(q.x,q.target);
     delta.addScaledVector(q.axis,-delta.dot(q.axis));
     if(pass===5)delta.multiplyScalar(1/(1+53*53*h*h));
     q.x.copy(q.target).add(delta.clampLength(0,q.reach));
    }
   }
  });
  for(const q of nodes)q.shift.subVectors(q.x,q.end).applyMatrix3(inverse);
  ready=true;
 }
 return {nodes,fit};
}
function cloth86(view){
 const V=THREE.Vector3,offset=new V();
 const sides=[-1,1].map(sign=>({sign,side:sign>0?'Left':'Right',strap:webbing232(),load:new V()}));
 let packed;
 const api={sides,enabled:true,elapsed:-1,
  advance(dt){
   const pack=asset.outfit.get('pack');
   api.elapsed=dt;
   api.interval=pack!==packed?-1:dt;
   packed=pack;
   for(const h of sides)h.fitted=false;
  },
  fit(x,profile,pattern,frame){
   const h=sides[x>0?1:0];
   if(h.fitted)throw Error('Duplicate webbing support');
   h.strap.fit(profile,pattern,frame,api.interval);
   h.load.copy(h.strap.nodes[23].shift);h.fitted=true;
  },
  rail(x,j,pad){
   const h=sides[x>0?1:0];
   if(!h.fitted)throw Error('Unfitted webbing');
   return api.enabled?offset.copy(h.strap.nodes[j+(pad?20:0)].shift):offset.setScalar(0);
  },
  skirts:waistPanels()
 };
 return api;
}
