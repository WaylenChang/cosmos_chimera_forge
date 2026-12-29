 // A half-turn in material coordinates preserves both winding and the
 // triangulation diagonal. Use the same seam solve on the opposite edge.
 function spread239(){
  let before=strain201(0);
  if(before.shortening<=.04)return;
  const reverse=grid=>grid.map(face=>face.slice().reverse());
  const p=reverse(draw154),q=reverse(rest),u=reverse(dirs172),g=reverse(thickness172);
  for(const depth of [5,4,3,2,1,4,3,2,1]){
   copy185(saved206,draw154);
   copy185(lining206,dirs172);
   if(!crown208(p,q,u,depth,16,.35/Math.sqrt(depth),inward171,g))break;
   const next=strain201(0);
   if(next.energy<before.energy&&bounded215(next,before)&&next.hem<before.hem&&
      next.tension.every((t,f)=>t<=before.tension[f]+1e-10)&&
      next.residual<=before.residual+1e-9&&protected238(depth,40-depth)&&!resolve196(true)){
    before=next;
   }else{
    copy185(draw154,saved206);
    copy185(dirs172,lining206);
   }
  }
 }
