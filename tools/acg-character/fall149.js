// Set the hanging cut once. Keep both faces, piping and the embroidered
// front panel on the same fall line. Do not reapply gravity during display.
function fall149(mesh,original){
 const part=mesh.userData.studyPart;
 if(!['Red skirt','Over skirt','Apron'].includes(part)||/^Prayer_slip/.test(mesh.name))return original;
 const geo=original.clone(),p=geo.attributes.position;
 const S=THREE.MathUtils.smoothstep;
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
  const drop=1.071-y;
  if(drop<=0)continue;
  const radius=Math.hypot(x,z);
  if(radius<.045)continue;
  const u=x/radius,v=z/radius;
  // Preserve the front A-line. The profile needs more take-up than the sides.
  // Release gradually below the sash, then keep a nearly straight grain.
  const fall=drop*S(drop,0,.105);
  const dx=.082*u*fall,dz=.171*v*fall;
  // Convert the released flare into vertical length along the material strip.
  // Nominal original radial slopes come from the waist and hem envelopes.
  const length2=drop*drop+(.29*u*drop)**2+(.31*v*drop)**2;
  const down=Math.sqrt(length2-(.29*u*drop-dx)**2-(.31*v*drop-dz)**2);
  p.setXYZ(i,x-dx,1.071-down,z-dz);
 }
 p.needsUpdate=true;
 normals94(geo);
 geo.computeBoundingSphere();
 return geo;
}
