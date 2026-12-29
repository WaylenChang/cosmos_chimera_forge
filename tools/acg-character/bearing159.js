 // Transport the crown along the bent limb. Resolve the fabric's bearing
 // from the mounted shoulder and gravity, independent of the elbow plane.
 const crown159=new V(),through159=new V(),axis159=new V(),up159=new V();
 function bridge(x,f,i){
  const c=i%W,pt=rest[f][i],sign=side==='Left'?1:-1;
  const bend=Math.acos(Math.max(-1,Math.min(1,along.dot(fore))));
  const t=smooth26(26,46,c);
  axis159.copy(along).applyAxisAngle(across,bend*t);
  crown159.set(0,1,0).transformDirection(joints[0].bone.matrixWorld);
  crown159.addScaledVector(along,-crown159.dot(along)).normalize();
  crown159.applyAxisAngle(across,bend*t);
  up159.set(0,1,0).addScaledVector(axis159,-axis159.y);
  const horizontal=up159.length();
  if(horizontal>1e-6){
   up159.divideScalar(horizontal);
   const angle=Math.atan2(through159.crossVectors(crown159,up159).dot(axis159),crown159.dot(up159));
   crown159.applyAxisAngle(axis159,angle*.88*smooth26(.06,.48,horizontal));
  }
  through159.crossVectors(axis159,crown159).normalize();
  const z=pt.z*sign;
  const theta=Math.atan2(Math.abs(z),pt.y-1.32);
  const radius=.053+.009*(1-smooth26(0,15,c));
  const y=radius*Math.cos(theta);
  const station=(c-36)*.0046;
  const inner=Math.max(0,crown159.dot(inside.crossVectors(across,axis159))*y+through159.dot(inside)*Math.sign(z)*radius*Math.sin(theta));
  const inset=Math.min(.11,inner*Math.tan(.5*bend));
  const axis=station<0?along:fore;
  centre.copy(joints[1].at).addScaledVector(axis,station+Math.sign(station)*inset*(1-Math.min(1,Math.abs(station)/.17)));
  const release=smooth26(16,48,c)*smooth26(4,7,Math.floor(i/W));
  centre.addScaledVector(crown159,y).addScaledVector(through159,Math.sign(z)*radius*(Math.sin(theta)*(1-release)+release));
