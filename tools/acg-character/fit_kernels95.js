// A displacement has no translation. Use only the linear block when both
// coordinate changes are exactly identity. Keep the general path for imports.
function pleats95(t,bones,left,right,depth){
 const {m,geo,source}=t,sk=m.skeleton;
 const {position,skinIndex,skinWeight}=geo.attributes;
 const p=position.array,ids=skinIndex.array,w=skinWeight.array;
 const rest=source.attributes.position.array;
 const smooth=THREE.MathUtils.smoothstep;
 for(let i=0,k=0;i<position.count;i++,k+=3){
  const drop=smooth(1.071-rest[k+1],0,depth);
  if(!drop)continue;
  const mix=smooth(rest[k],-.103,.103);
  const x=((right.x-left.x)*mix+left.x)*drop;
  const y=((right.y-left.y)*mix+left.y)*drop;
  const z=((right.z-left.z)*mix+left.z)*drop;
  let a=0,b=0,c=0,d=0,e=0,f=0,g=0,h=0,l=0;
  for(let j=4*i;j<4*i+4;j++){
   const weight=w[j];if(!weight)continue;
   const id=ids[j];
   const bone=bones[id]??=new THREE.Matrix4().multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]);
   const v=bone.elements;
   a+=weight*v[0];b+=weight*v[1];c+=weight*v[2];
   d+=weight*v[4];e+=weight*v[5];f+=weight*v[6];
   g+=weight*v[8];h+=weight*v[9];l+=weight*v[10];
  }
  // Preserve the determinant guard and Three.js inverse operation order.
  if(Math.abs(a*e*l-a*f*h-b*d*l+b*f*g+c*d*h-c*e*g)<1e-8)throw Error('Singular pleat '+m.name);
  const u=l*e-f*h,v=f*g-l*d,r=h*d-e*g;
  const scale=1/(a*u+b*v+c*r);
  p[k]+=u*scale*x+v*scale*y+r*scale*z;
  p[k+1]+=(c*h-l*b)*scale*x+(l*a-c*g)*scale*y+(b*g-h*a)*scale*z;
  p[k+2]+=(f*b-c*e)*scale*x+(c*d-f*a)*scale*y+(e*a-b*d)*scale*z;
 }
}

// Reuse bone matrices within one solve, never across poses or skeletons.
// Three.js reads the current position buffer even if a caller passes a rest point.
function project95(mesh,cache){
 const sk=mesh.skeleton;
 let bones=cache.get(sk);
 if(!bones){bones=[];cache.set(sk,bones)}
 const {position,skinIndex,skinWeight}=mesh.geometry.attributes;
 const ids=skinIndex.array,w=skinWeight.array;
 const local=new THREE.Vector3(),part=new THREE.Vector3();
 return (i,out)=>{
  local.fromBufferAttribute(position,i).applyMatrix4(mesh.bindMatrix);
  out.set(0,0,0);
  for(let j=i*4;j<i*4+4;j++){
   const weight=w[j];if(!weight)continue;
   const id=ids[j],bone=bones[id]??=new THREE.Matrix4().multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]);
   out.addScaledVector(part.copy(local).applyMatrix4(bone),weight);
  }
  return out.applyMatrix4(mesh.bindMatrixInverse);
 };
}
