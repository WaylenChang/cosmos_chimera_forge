// Relative tangential motion on the moving normal-support grid.
// The carrier already integrates body acceleration, gravity and drag.
function slip322(nodes,free,index,rows,red){
 const V=THREE.Vector3;
 const d=new V(),force=new V(),rel=new V(),rail=new V();
 for(const q of nodes)q.slip322={u:new V(),v:new V(),a:new V(),normal:new V(),base:new V(),load:0};
 function begin(reset){
  for(const q of free){
   const s=q.slip322;
   s.load=0;
   if(reset){s.u.setScalar(0);s.v.setScalar(0)}
  }
 }
 function advance(h){
  let active=0,travel=0,friction=0;
  for(const q of free){
   const {r,c,slip322:s}=q;
   const top=nodes[index(0,c)],up=nodes[index(r-1,c)];
   const slack=1-THREE.MathUtils.smoothstep(q.x.distanceTo(top.x)/Math.max(.001,q.rest.distanceTo(top.rest)),.4,.93);
   // A shortened warp unloads along the surface. Neighbouring stations
   // exchange tangential force before the velocities are updated.
   force.copy(s.u).multiplyScalar(-95);
   for(const p of [nodes[index(r,c-1)],nodes[index(r,c+1)],up,r<rows?nodes[index(r+1,c)]:null]){
    if(!p)continue;
    force.addScaledVector(d.subVectors(p.slip322.u,s.u),155);
    const rest=q.rest.distanceTo(p.rest),len=d.subVectors(q.x,p.x).length();
    if(len>1e-7&&len<rest)force.addScaledVector(d,130*(rest-len)/len);
   }
   if(s.load){
    active++;
    rail.subVectors(q.x,top.x).normalize();
    rail.y-=1;
    force.addScaledVector(rail.normalize(),5*slack*r/rows);
    force.addScaledVector(s.normal,-force.dot(s.normal));
   }
   s.a.copy(force);
  }
  for(const q of free){
   const s=q.slip322;
   // Apply the impulse once. The main integrator carries velocity.
   s.v.copy(s.a).multiplyScalar(h);
   if(s.load){
    const n=s.normal;
    s.v.addScaledVector(n,-n.dot(s.v));
    s.u.addScaledVector(n,-n.dot(s.u));
    // Coulomb impulse is bounded by both reaction and relative speed.
    rel.subVectors(q.v,s.base).add(s.v);
    rel.addScaledVector(n,-rel.dot(n));
    const speed=rel.length(),loss=Math.min(speed,(red?.12:.18)*s.load/h);
    if(speed>1e-10)s.v.addScaledVector(rel,-loss/speed);
    friction+=loss;
   }
   q.v.add(s.v);
   // Remember relative travel in the moving material frame.
   rel.subVectors(q.v,s.load?s.base:q.v);
   if(s.load)rel.addScaledVector(s.normal,-s.normal.dot(rel));
   s.u.multiplyScalar(1/(1+6*h)).addScaledVector(rel,h);
   const limit=.025*q.r/rows;
   if(s.u.lengthSq()>limit*limit){
    s.u.setLength(limit);

   }
   travel+=s.u.length();
  }
  if(window.trace318&&window.slipTrace322)window.slipTrace322.push([red,active,travel,friction]);
 }
 return {begin,advance};
}
