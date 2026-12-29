 // Dissipate a change of curvature relative to the instantaneous chord.
 // A common translational velocity cancels before any impulse is applied.
 function damp214(h,rate){
  const alpha=1-Math.exp(-h*rate);
  for(const {a,b,d,t} of bends){
   const l=1-t;
   const w=1+(a.pin?0:l*l)+(d.pin?0:t*t);
   delta152.lerpVectors(a.v,d.v,t).sub(b.v).multiplyScalar(alpha/w);
   b.v.add(delta152);
   if(!a.pin)a.v.addScaledVector(delta152,-l);
   if(!d.pin)d.v.addScaledVector(delta152,-t);
  }
 }
