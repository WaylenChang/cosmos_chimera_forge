 // Keep the original pressure-only solution when the hem is already slack
 // within one percent of the cut. Both alternatives start before wrapping.
 let recover206=false;
 const surface206=rest.map(face=>face.map(()=>new V()));
 const saved206=rest.map(face=>face.map(()=>new V()));
 const lining206=rest.map(face=>face.map(()=>new V()));
 function select206(){
  copy185(surface206,draw154);
  const first=contact201();
  if(first.shortening<=.01)return;
  copy185(saved206,draw154);
  copy185(lining206,dirs172);
  copy185(draw154,surface206);
  recover206=true;
  let trial;
  try{trial=contact201()}finally{recover206=false}
  // Check the actual supported surfaces. A seam improvement must not move
  // excessive stretch into a neighbouring row or the other panel.
  const tolerance=.00008;
  if(trial.hits<=first.hits&&trial.residual<=Math.max(.000081,first.residual)
    &&trial.hem<first.hem&&trial.energy<first.energy
    &&trial.peak.every((value,f)=>value<=first.peak[f]+tolerance
      &&trial.tension[f]<=first.tension[f]+tolerance))return;
  copy185(draw154,saved206);
  copy185(dirs172,lining206);
 }
