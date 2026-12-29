 // Balance the two tension directions at a free corner over a material
 // neighbourhood. Rotate the patch about its supports to preserve curvature.
 const hinge163=new V(),force163=new V(),axis163=new V(),local163=new V();
 const span163=rest.map(face=>face.map(p=>p.distanceTo(face[N-1])));
 function turn163(grid,amount){
  const tip=grid[0][N-1];
  hinge163.setScalar(0);
  for(const face of grid){
   hinge163.addScaledVector(face[N-1-W*10],.25);
   hinge163.addScaledVector(face[N-1-24],.25);
  }
  force163.subVectors(tip,hinge163);
  const length=force163.length();
  if(length<.001)return;
  force163.divideScalar(length);
  axis163.crossVectors(force163,gravity154);
  const sine=axis163.length();
  if(sine<1e-6)return;
  const angle=Math.atan2(sine,-force163.y)*amount;
  axis163.divideScalar(sine);
  for(let f=0;f<2;f++)for(let r=17;r<=40;r++)for(let c=25;c<W;c++){
   const i=r*W+c;
   const weight=1-smooth26(.04,.23,span163[f][i]);
   if(weight===0)continue;
   local163.subVectors(grid[f][i],hinge163).applyAxisAngle(axis163,angle*weight);
   grid[f][i].copy(hinge163).add(local163);
  }
 }
