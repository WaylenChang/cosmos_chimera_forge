 // Straight compressed yarns have zero first-order out-of-line force.
 // Let the two adjacent panels bend about their common material axis.
 function buckle243(){
  const turn=grid=>grid.map(side=>side.slice().reverse());
  let before=strain201(0);
  for(const lower of [false,true]){
   const row=lower?40:0;
   const total=widths201[0][row];
   let length=0;
   for(let i=row*W+1;i<(row+1)*W;i++)length+=draw154[0][i].distanceTo(draw154[0][i-1]);
   if(length>=.985*total)continue;
   const [p,q,u,g]=[draw154,rest,dirs172,thickness172].map(grid=>lower?turn(grid):grid);
   for(const depth of [2,1,3,1]){
    copy185(saved206,draw154);copy185(lining206,dirs172);
    if(!crown208(p,q,u,depth,6,.22/Math.sqrt(depth),inward171,g,2))break;
    const next=strain201(0);
    if(next.energy<before.energy&&bounded215(next,before,1e-10)&&
       next.tension.every((t,f)=>t<=before.tension[f]+1e-10)&&
       next.residual<=before.residual+1e-9&&protected238(depth,lower?40-depth:0)&&!resolve196(true)){
     before=next;
    }else{
     copy185(draw154,saved206);copy185(dirs172,lining206);
    }
   }
  }
 }
