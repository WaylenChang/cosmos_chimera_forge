 // Exact tick boundaries can straddle an integer after subtracting
 // consecutive clip timestamps. Preserve real fractional endpoints.
 function clothStep174(dt,settle){
  if(settle)return {steps:settle,h:1/120};
  if(!Number.isFinite(dt)||dt<0)throw Error('Invalid fabric interval');
  const raw=dt*120,nearest=Math.round(raw);
  if(nearest>0&&Math.abs(raw-nearest)<1e-10)return {steps:nearest,h:1/120};
  const steps=Math.ceil(raw);
  return {steps,h:steps?dt/steps:0};
 }
