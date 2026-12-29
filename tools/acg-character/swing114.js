// Turn the free span toward the existing simulated load. Use the same
// rotation on both faces and the lining. Keep the facing together.
function swing114(panels){
 const V=THREE.Vector3,W=57,N=41*W;
 const axis=new V(),pull=new V(),span=new V(),root=new V(),point=new V(),d=new V();
 const rot=new THREE.Quaternion();
 return cloth=>{
  const [a,b]=panels.map(p=>p.base);
  const pivot=c=>root.lerpVectors(a[570+c],b[570+c],.5);
  cloth.drop(pull).normalize();
  span.lerpVectors(a[2280+52],b[2280+52],.5).sub(pivot(52)).normalize();
  axis.crossVectors(span,pull);
  const sine=axis.length();
  if(sine<1e-7)return;
  axis.normalize();
  const angle=.31*sine*smooth26(.12,.72,1-span.dot(pull));
  if(!angle)return;
  for(let r=11;r<=40;r++)for(let c=15;c<W;c++){
   const i=W*r+c;
   pivot(Math.min(c,52));
   rot.setFromAxisAngle(axis,angle*smooth26(14,50,c)*smooth26(10,26,r));
   for(const {refs,position} of panels)for(const j of [i,i+N]){
    point.fromBufferAttribute(position,j).applyMatrix4(refs[j].m);
    d.subVectors(point,root).applyQuaternion(rot).add(root).sub(point).applyMatrix3(refs[j].inv);
    position.setXYZ(j,position.getX(j)+d.x,position.getY(j)+d.y,position.getZ(j)+d.z);
   }
  }
 };
}
