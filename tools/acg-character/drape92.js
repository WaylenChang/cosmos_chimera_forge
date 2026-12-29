// Work on the two skinned faces together, before turning the hem lining.
// Row 10 ends the supported cuff. Columns 52..56 form its stiff facing.
function drape92(silk,panels,forge){
 const W=57,V=THREE.Vector3,S=smooth26;
 const [l,h]=panels.map(q=>q.p);
 const a=new V(),b=new V(),d=new V(),outward=new V(),forward=new V();
 const lo=forge?14:32,hi=forge?39:52;
 const cut=Array.from({length:41},(_,r)=>{
  const path=new Float64Array(hi-lo+1);
  for(let c=lo+1;c<=hi;c++){
   const i=r*W+c;
   path[c-lo]=path[c-lo-1];
   for(const q of silk){
    const p=q.source.attributes.position;
    path[c-lo]+=.5*a.fromBufferAttribute(p,i).distanceTo(b.fromBufferAttribute(p,i-1));
   }
  }
  if(!(path[hi-lo]>0))throw Error('Missing sleeve arc');
  return path;
 });
 const sk=silk[0].mesh.skeleton;
 const hip=sk.bones.findIndex(b=>b.name==='Hips');
 const frame=new THREE.Matrix4(),inv=new THREE.Matrix4();
 function hammer(){
  frame.multiplyMatrices(sk.bones[hip].matrixWorld,sk.boneInverses[hip]);
  inv.copy(frame).invert();
  const side=Math.sign(a.copy(l[14]).applyMatrix4(inv).x);
  outward.set(side,0,0).transformDirection(frame);
  forward.set(0,0,1).transformDirection(frame);
  for(let r=0;r<=40;r++){
   const start=r*W;
   // Carry the binding as one strip. Use both faces to measure the
   // approach to the flared skirt in the moving pelvis frame.
   for(let c=56;c>=14;c--){
    const i=start+c,k=start+Math.min(c,52);
    a.copy(l[k]).applyMatrix4(inv);
    b.copy(h[k]).applyMatrix4(inv);
    const y=Math.min(a.y,b.y);
    const front=.162+.05*S(0,.28,1.04-y);
    const load=S(0,.22,1.15-y)*S(14,43,c)*S(-.045,.05,front-Math.min(a.z,b.z));
    d.copy(forward).multiplyScalar(.084*load);
    d.addScaledVector(outward,.014*S(13,29,c)*(1-S(29,43,c)));
    l[i].add(d);h[i].add(d);
   }
   // Fan the compressed elbow fold between its moving supports.
   // Material distance varies sharply across the flare.
   for(let c=lo+1;c<hi;c++){
    const t=cut[r][c-lo]/cut[r][hi-lo];
    const mix=.95*S(0,.32,t)*(1-S(.68,1,t));
    for(const {p} of panels){
     d.lerpVectors(p[start+lo],p[start+hi],t);
     d.addScaledVector(outward,.035*Math.sin(Math.PI*t));
     p[start+c].lerp(d,mix);
    }
   }
  }
 }
 const arc=new Float64Array(hi-lo+1);
 const curve=Array.from(arc,()=>new V());
 function climb(){
  for(let r=5;r<=40;r++){
   const i=r*W;
   let span=0;
   for(const {p} of panels)for(let c=lo+1;c<=hi;c++)
    span+=.5*p[i+c].distanceTo(p[i+c-1]);
   // Transmit only excess cross-grain tension to the free end.
   // Keep vertical drop and the relative opening of both faces.
   const load=S(1.01,1.24,span/cut[r][hi-lo])*S(10,36,r);
   d.subVectors(l[i+52],l[i+22]).add(h[i+52]).sub(h[i+22]);
   d.y=0;
   d.multiplyScalar(-.09*load);
   for(let c=23;c<W;c++){
    const weight=S(22,52,c);
    l[i+c].addScaledVector(d,weight);h[i+c].addScaledVector(d,weight);
   }
   // Distribute the last loaded stitches along the current curved path.
   for(const {p} of panels){
    for(let j=0;j<curve.length;j++){
     curve[j].copy(p[i+lo+j]);
     if(j)arc[j]=arc[j-1]+curve[j].distanceTo(curve[j-1]);
    }
    for(let j=1,k=1;j<hi-lo;j++){
     const goal=cut[r][j]*arc[hi-lo]/cut[r][hi-lo];
     while(k<hi-lo&&goal>arc[k])k++;
     const t=(goal-arc[k-1])/Math.max(1e-10,arc[k]-arc[k-1]);
     const w=S(0,7,j)*S(4,14,r)*(1-S(34,40,r));
     p[i+lo+j].lerp(d.lerpVectors(curve[k-1],curve[k],t),w);
    }
   }
  }
 }
 return forge?hammer:climb;
}
