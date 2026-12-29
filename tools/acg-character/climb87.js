  // The fitted cuff wraps the wrist. Below it, the material is free
  // to travel along the arm axis as well as across the cuff plane.
  const climbPull=new V(),climbSide=new V(),climbAcross=new V(),climbPoint=new V();
  const span87=new V(),across87=new V(),release87=new V();
  const climbPath=Array.from({length:37},()=>new V());
  let climbing=false;
  function prepareClimb(){
   climbing=view.clip?.name==='chr_climb_idle'||view.clip?.name==='chr_climb_move';
   if(!climbing)return;
   const inverse=s.frame.clone().invert();
   // Choose the unblocked side of the raised forearm in torso space.
   const sk=liner.mesh.skeleton,i=sk.bones.findIndex(b=>b.name==='UpperChest');
   const torso=new T.Matrix4().multiplyMatrices(sk.bones[i].matrixWorld,sk.boneInverses[i]);
   climbSide.set(side,0,.25).transformDirection(torso).transformDirection(inverse);
   span87.set(-side*.84,0,.54).transformDirection(torso).transformDirection(inverse);
   release87.set(.35*side,0,.94).transformDirection(torso).transformDirection(inverse);
   climbSide.x=0;
   if(climbSide.lengthSq()<1e-6)climbSide.set(0,-1,0);
   climbSide.normalize();
   // A raised wrist can roll the opening. Keep the seam above the hanging
   // mass so both faces can reach the common tip without stretching one lip.
   const projected=new V(0,gravity.y,gravity.z);
   if(projected.lengthSq()>.01)climbSide.lerp(projected.normalize(),.44*S(.05,.4,Math.hypot(gravity.y,gravity.z))).normalize();
   climbAcross.set(0,climbSide.z,-climbSide.y);
   // Use the live grid's world-space sag and inertia. Bend progressively
   // away from the arm before releasing the full weight of the hanging edge.
   cloth.drop(climbPull).applyMatrix3(rotation).normalize();
   const tangent=new V();
   for(let j=1;j<climbPath.length;j++){
    const d=(j-.5)*.01;
    tangent.copy(gravity).lerp(climbPull,.48*S(0,.25,d));
    tangent.addScaledVector(climbSide,1.35*Math.exp(-d/.055)+.12);
    tangent.normalize();
    climbPath[j].copy(climbPath[j-1]).addScaledVector(tangent,.0092);
   }
  }
  function climbingEdge(x,y,z,d,out,column){
   const c=column??56-(.405-Math.abs(x))/.0045;
   const blend=S(22,44,c);
   if(!blend)return;
   const q=Math.min(36,Math.max(0,d*100)),j=Math.min(35,Math.floor(q));
   climbPoint.lerpVectors(climbPath[j],climbPath[j+1],q-j);
   climbPoint.x+=side*(.405-.0045*(56-c));
   climbPoint.y+=1.323;
   climbPoint.addScaledVector(climbSide,1.323-y-d);
   const free=S(0,.14,d);
   across87.lerpVectors(climbAcross,span87,free).normalize();
   climbPoint.addScaledVector(across87,z*(1-.35*free));
   climbPoint.addScaledVector(release87,.063*S(31,56,c)*S(0,.245,d));
   out.lerp(climbPoint.applyMatrix4(rel),blend);
  }
