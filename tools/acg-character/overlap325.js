// Signed overlap along the bisector of two panel widths. A folded-back
// pair has no reliable shared tangent, so keep the original constraint.
function lap325(a,b,i,j,w,axis){
 axis.subVectors(a[i],a[i-w+1]);
 const u=b[j+w-1],v=b[j];
 axis.x+=u.x-v.x;axis.y+=u.y-v.y;axis.z+=u.z-v.z;
 if(axis.lengthSq()<1e-10){axis.setScalar(0);return 0}
 axis.normalize();
 return (a[i].x-v.x)*axis.x+(a[i].y-v.y)*axis.y+(a[i].z-v.z)*axis.z;
}
function slide325(s,i,error,axis){
 if(!s.ease325||!s.ease325[i])return;
 const w=s.width,j=i+1-w;
 const lap=lap325(s.world,s.next.world,i,j,w,axis);
 if(!axis.lengthSq())return;
 const allowance=s.ease325[i];
 // error points from the right edge toward its next neighbour,
 // minus the original target. Preserve normal and vertical separation.
 const free=Math.min(allowance,Math.max(-allowance,error.dot(axis)));
 if(lap<s.floor325[i]){
  error.addScaledVector(axis,Math.max(0,s.floor325[i]-lap-error.dot(axis)));
 }else error.addScaledVector(axis,-free);
}
