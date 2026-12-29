  // Spread a deep turn over successive links. Continue along the
  // incoming tangent when projection would fold a path back on itself.
  const weight=gain*THREE.MathUtils.smoothstep(t,.012,.064);
  const d=dot+weight*Math.min((radius-signed)*.52,.92*pitch-dot);
  if(i>=2*s.width){
   const prev=origin.clone().sub(s.world[i-2*s.width]);
   prev.addScaledVector(normal,-prev.dot(normal));
   const scale=prev.length()*dir.length();
   if(scale>1e-12){
    const alignment=prev.dot(dir)/scale;
    const blend=weight*.72*(1-THREE.MathUtils.smoothstep(alignment,-.6,.95));
    const smooth=prev.setLength(dir.length()).lerp(dir,1-blend);
    if(smooth.lengthSq()>1e-15)dir.copy(smooth);
   }
  }
