// Both stock sockets are measured in the moving weapon frame. Interpolate
// the palm around the inclined grip, not along a chord inside the handle.
function stock820(v,mix,first,last,q0,q1,k,held){
 // Follow the forward grip early, then settle under load.
 k+=.8*k*(1-k);
 const pivot=v.clip.name.includes('rocket_launcher_')
  ? new THREE.Vector3(.094,-.0543,.072525).applyAxisAngle(new THREE.Vector3(1,0,0),.2)
  : new THREE.Vector3(.074,-.0598,.0549);
 const axis=new THREE.Vector3(0,Math.cos(.2),Math.sin(.2));
 const start=first.clone().sub(pivot),end=last.clone().sub(pivot);
 const a=start.dot(axis),b=end.dot(axis);
 start.addScaledVector(axis,-a);
 end.addScaledVector(axis,-b);
 const angle=Math.atan2(axis.dot(start.clone().cross(end)),start.dot(end));
 start.applyAxisAngle(axis,angle*k).setLength(THREE.MathUtils.lerp(start.length(),end.length(),k));
 start.addScaledVector(axis,THREE.MathUtils.lerp(a,b,k)).add(pivot);
 mix.socket814.copy(held).multiply(new THREE.Matrix4().compose(start,q0.slerp(q1,k),new THREE.Vector3(1,1,1)));
}
