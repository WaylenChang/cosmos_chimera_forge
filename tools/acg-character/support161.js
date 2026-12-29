 // Preserve the winding of the supported tube as it opens into a free
 // panel. Use distance to the mounted limb in its common bend plane.
 function support161(){
  const sideSign=side==='Left'?1:-1;
  for(let f=0;f<2;f++){
   const face=draw154[f];
   const sign=sideSign*Math.sign(rest[f][20*W+24].z);
   for(let r=1;r<36;r++)for(let c=12;c<=47;c++){
    const i=r*W+c,pt=face[i];
    const ease=smooth26(11,17,c)*(1-smooth26(35,48,c))*smooth26(0,7,r)*(1-smooth26(22,36,r));
    let shift=0;
    for(const seg of segments){
     const {origin,axis,inv}=seg;
     normal.subVectors(pt,origin);
     const t=Math.max(0,Math.min(1,normal.dot(axis)*inv));
     normal.addScaledVector(axis,-t);
     const signed=sign*normal.dot(across);
     const distance=Math.sqrt(Math.max(0,normal.lengthSq()-signed*signed));
     const radius=seg.i?.051-.005*t:.055+.009*(1-smooth26(0,.38,t));
     const active=(1-smooth26(radius,radius+.052,distance))*(1-smooth26(.025,.06,Math.abs(signed)));
     const span=Math.sqrt(Math.max(0,radius*radius-distance*distance));
     shift=Math.max(shift,active*(Math.max(.008,span)-signed));
    }
    pt.addScaledVector(across,sign*ease*shift*.78);
   }
  }
 }
