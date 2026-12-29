 // Spread the seam reaction through adjacent yarns. Both panels rotate
 // about a common line so every warp segment retains its current length.
 function spread238(){
  let before=strain201(0);
  if(before.peak[0]<.004&&before.peak[1]<.004)return;
  for(const depth of [5,4,3,2,1,4,3,2,1]){
   copy185(saved206,draw154);
   copy185(lining206,dirs172);
   if(!crown208(draw154,rest,dirs172,depth,16,.35/Math.sqrt(depth),inward171,thickness172))break;
   const next=strain201(0);
   if(next.energy<before.energy&&bounded215(next,before)&&
      next.tension.every((t,f)=>t<=before.tension[f]+1e-10)&&
      next.residual<=before.residual+1e-9&&protected238(depth)&&!resolve196(true)){
    before=next;
   }else{
    copy185(draw154,saved206);
    copy185(dirs172,lining206);
   }
  }
 }
