 // Winding stays attached to the pattern even when the garment turns over.
 const du171=new V(),dv171=new V(),offset171=new V();
 const inward171=rest.map((cut,f)=>{
  const i=25*W+36;
  du171.subVectors(cut[i+1],cut[i-1]);
  dv171.subVectors(cut[i+W],cut[i-W]);
  offset171.fromBufferAttribute(silk[f].source.attributes.position,i+N).sub(cut[i]);
  const sign=Math.sign(du171.cross(dv171).dot(offset171));
  if(!sign)throw Error('Missing sleeve winding');
  return sign;
 });
 if(inward171[0]!==-inward171[1])throw Error('Inconsistent sleeve winding');
 function lining171(f,r,c,i){
  const face=draw154[f],other=draw154[1-f];
  du171.subVectors(face[c===W-1?i:i+1],face[c===0?i:i-1]);
  // Differentiate across both panels at a sewn edge.
  if(r===0)dv171.subVectors(face[i+W],other[i+W]);
  else if(r===40)dv171.subVectors(other[i-W],face[i-W]);
  else dv171.subVectors(face[i+W],face[i-W]);
  offset171.crossVectors(du171,dv171);
  if(offset171.lengthSq()>1e-20)u.copy(offset171).multiplyScalar(inward171[f]);
 }
