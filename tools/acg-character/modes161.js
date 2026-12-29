 // Project the length constraint in a smooth displacement basis. A
 // per-vertex gradient amplifies high frequencies when taking up slack.
 const modes=Array.from({length:7},(_,k)=>{
  const weight=Array.from({length:41},(_,r)=>Math.sin((k+1)*Math.PI*r/40));
  return {weight,force:[new V(),new V()],inv:1/(20*(1+.2*k*k))};
 });
 const unit=Array.from({length:41},(_,r)=>smooth26(0,40,r));
 const direction=[new V(),new V()];
 function lengthStep(c){
  for(let f=0;f<2;f++){
   const face=faces[f],dir=edges[f];
   let sum=0;
   for(let r=1,i=W+c;r<=40;r++,i+=W){
    const len=dir[r].subVectors(face[i],face[i-W]).length();
    dir[r].divideScalar(Math.max(1e-10,len));sum+=len;
   }
   error[f]=lengths[f][c]-sum;
   const g=direction[f].setScalar(0);
   for(let r=1;r<=40;r++)g.addScaledVector(dir[r],unit[r]-unit[r-1]);
   norm[f]=g.lengthSq()*.04+.0004;
   for(const m of modes){
    const v=m.force[f].setScalar(0);
    for(let r=1;r<=40;r++)v.addScaledVector(dir[r],m.weight[r]-m.weight[r-1]);
    norm[f]+=v.lengthSq()*m.inv;
   }
  }
  if(Math.max(Math.abs(error[0]),Math.abs(error[1]))<.00012)return false;
  const cross=.04*direction[0].dot(direction[1]);
  const det=norm[0]*norm[1]-cross*cross;
  const multipliers=[(norm[1]*error[0]-cross*error[1])/det,(norm[0]*error[1]-cross*error[0])/det];
  tip.setScalar(0);
  for(let f=0;f<2;f++){
   multipliers[f]=Math.max(-.12,Math.min(.12,multipliers[f]));
   tip.addScaledVector(direction[f],.04*multipliers[f]);
  }
  for(let f=0;f<2;f++){
   for(let r=1,i=W+c;r<=40;r++,i+=W){
    const pt=faces[f][i];
    pt.addScaledVector(tip,unit[r]);
    for(const m of modes)pt.addScaledVector(m.force[f],m.weight[r]*multipliers[f]*m.inv);
    clear(pt,f,i,.0045);
   }
  }
  faces[1][40*W+c].copy(faces[0][40*W+c]);
  return true;
 }
