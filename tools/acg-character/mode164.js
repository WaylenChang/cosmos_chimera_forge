 // The lowest bending mode uses the same substeps, gravity and drag as the
 // sheets. Its moving pivot is a material average on both free boundaries.
 const bend164={x:new V(),last:new V(),v:new V(),r:R,c:C};
 const particles164=free.concat(bend164),pivot164=new V(),axis164=new V();
 const tip164=rest[0][N-1];
 const reach164=tip164.distanceTo(new V().lerpVectors(rest[0][index(R-3,C)],rest[0][index(R,C-6)],.5));
 function support164(){
  return pivot164.copy(sheets[0][R][C-6].x).multiplyScalar(.5)
   .addScaledVector(sheets[0][R-3][C].x,.25).addScaledVector(sheets[1][R-3][C].x,.25);
 }
 // The sheet already carries the rigid part of the motion. Integrate the
 // first bending mode in a partially co-moving frame. Shift its previous
 // position with the frame so translation does not enter velocity twice.
 const carry164=.30;
 const previous164=new V(),origin164=new V(),shift164=new V();
 function bendMode164(reset,pass,h){
  if(!pass)previous164.copy(axis164);
  origin164.copy(pivot164);
  support164();
  if(!reset){
   shift164.subVectors(pivot164,origin164).multiplyScalar(carry164);
   bend164.x.add(shift164);
   bend164.last.add(shift164);
  }
  axis164.subVectors(bend164.x,pivot164);
  if(reset||axis164.lengthSq()<1e-10)axis164.copy(gravity154);
  axis164.normalize();
  // Oppose angular motion relative to the moving support once per substep.
  if(!reset&&pass===5)axis164.lerp(previous164,1-Math.exp(-6*h)).normalize();
  bend164.x.copy(pivot164).addScaledVector(axis164,reach164);
 }
