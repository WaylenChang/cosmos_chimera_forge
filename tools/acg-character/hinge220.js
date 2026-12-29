 // A hinge resists the change in angle between adjacent material segments.
 // Its gradients annihilate rigid translation, spin and axial strain.
 const u220=new V(),v220=new V(),normal220=new V();
 const ga220=new V(),gb220=new V(),gd220=new V();
 function hinge220(a,b,d,gain,velocity){
  u220.subVectors(b.x,a.x);v220.subVectors(d.x,b.x);
  const l=u220.length(),r=v220.length();
  if(Math.min(l,r)<1e-8)return;
  u220.multiplyScalar(1/l);v220.multiplyScalar(1/r);
  normal220.crossVectors(u220,v220);
  const sine=normal220.length(),cosine=u220.dot(v220);
  if(sine<1e-8){
   if(!velocity||cosine<0)return;
   // At zero bend the two transverse directions are equivalent.
   gb220.subVectors(d.v,b.v).multiplyScalar(1/r);
   ga220.subVectors(b.v,a.v).multiplyScalar(1/l);
   normal220.crossVectors(u220,gb220.sub(ga220));
   if(normal220.lengthSq()<1e-20)return;
  }
  normal220.normalize();
  ga220.crossVectors(normal220,u220).multiplyScalar(1/l);
  gd220.crossVectors(normal220,v220).multiplyScalar(1/r);
  gb220.addVectors(ga220,gd220).negate();
  const weight=(a.pin?0:ga220.lengthSq())+(b.pin?0:gb220.lengthSq())+(d.pin?0:gd220.lengthSq());
  if(weight<1e-10)return;
  const residual=velocity?ga220.dot(a.v)+gb220.dot(b.v)+gd220.dot(d.v):Math.atan2(sine,cosine);
  let lambda=-gain*residual/weight;
  // Bound the linearization near folded-back hinges with fixed ends.
  if(!velocity)lambda=Math.max(lambda,-.1*Math.min(l,r)/Math.sqrt(weight));
  const field=velocity?'v':'x';
  if(!a.pin)a[field].addScaledVector(ga220,lambda);
  if(!b.pin)b[field].addScaledVector(gb220,lambda);
  if(!d.pin)d[field].addScaledVector(gd220,lambda);
 }
 function damp214(h,rate){
  const gain=1-Math.exp(-h*rate);
  for(const {a,b,d} of bends)hinge220(a,b,d,gain,true);
 }
 function bend152(){
  for(const {a,b,d,gain} of bends)hinge220(a,b,d,gain,false);
 }
