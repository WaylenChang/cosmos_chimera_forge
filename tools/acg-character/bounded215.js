 // Transverse tension is costlier than compression. A small increase is
 // admissible only when both peak error and weighted load fall on that face.
 function bounded215(next,prior,tol=0){
  return next.peak.every((peak,f)=>{
   const before=prior.peak[f],stretch=next.tension[f],old=prior.tension[f];
   if(peak>before+tol)return false;
   if(stretch<=old+tol)return true;
   if(old<=tol)return false;
   return peak<before&&Math.hypot(peak,2*stretch)<Math.hypot(before,2*old);
  });
 }
