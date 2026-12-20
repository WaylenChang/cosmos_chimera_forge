// A small world-space cloth lattice follows the sleeve seam. The exported
// drop coordinate is shared by the two silk panels, piping and embroidery.
function sleeve33(side,skin){
 const V=THREE.Vector3,M=THREE.Matrix4,S=smooth26;
 const cols=10,rows=18,pitch=.02;
 const column=i=>.208+i*pitch;
 const vec=()=>new V(),array=()=>Array.from({length:cols+1},vec);
 const roots=array(),seam=array(),last=array();
 const grid=Array.from({length:rows+1},array),prev=grid.map(array),local=grid.map(array);
 const hips=skin.bones.findIndex(b=>b.name==='Hips');
 const pelvis=new M(),inverse=new M(),axisMatrix=new THREE.Matrix3();
 const outward=vec(),delta=vec(),velocity=vec(),tmp=vec(),a=vec(),b=vec(),axis=vec(),normal=vec();
 let ready=false,prior=0,down=0;
 function constrain(p,q,length,weight,free){
  delta.subVectors(q,p);
  const correction=weight*(1-length/Math.max(delta.length(),1e-7));
  q.addScaledVector(delta,free?-.5*correction:-correction);
  if(free)p.addScaledVector(delta,.5*correction);
 }
 function step(dt,arm,fore,at){
  axisMatrix.setFromMatrix4(inverse.copy(arm).invert());
  outward.set(side,0,0).applyMatrix3(axisMatrix).normalize();
  pelvis.multiplyMatrices(skin.bones[hips].matrixWorld,skin.boneInverses[hips]);
  inverse.copy(pelvis).invert();
  down=S(.15,.92,-axis.set(side,0,0).transformDirection(fore).y);
  for(let i=0;i<=cols;i++)at(side*column(i),1.255,0,roots[i]).applyMatrix4(arm);
  const reset=!ready||dt<0||roots[cols].distanceTo(last[cols])>.34;
  if(!reset&&!dt)return;
  if(reset){
   prior=0;
   for(let i=0;i<=cols;i++){
    last[i].copy(roots[i]);
    for(let j=0;j<=rows;j++){
     const p=grid[j][i].copy(roots[i]);
     p.y-=pitch*j;
     prev[j][i].copy(p);
    }
   }
  }
  const steps=reset?78:Math.ceil(dt*120),h=reset?1/120:dt/steps;
  for(let k=1;k<=steps;k++){
   for(let i=0;i<=cols;i++){
    seam[i].lerpVectors(last[i],roots[i],k/steps);
    delta.subVectors(seam[i],grid[0][i]);
    grid[0][i].copy(seam[i]);
    for(let j=1;j<=rows;j++){
     const p=grid[j][i],old=prev[j][i],t=j/rows;
     velocity.subVectors(p,old).multiplyScalar((prior?h/prior:1)*Math.exp(-9*h)).clampLength(0,h*2.4);
     p.addScaledVector(delta,.86-.62*t);
     old.copy(p);
     p.add(velocity);p.y-=9.81*h*h;
    }
   }
   prior=h;
   // Dissipate contact impulses before the hem can kick outward.
   // The inner seam gathers behind the wrist as the elbow drops.
   for(let j=1;j<=rows;j++)for(let i=0;i<=cols;i++){
    const p=grid[j][i];
    tmp.copy(p).applyMatrix4(inverse);
    const rest=.218+.032*(i/cols);
    const gather=down*S(0,.12,j*pitch);
    const spring=1-Math.exp(-h*h*390*gather);
    tmp.x+=(side*rest-tmp.x)*spring;
    tmp.z+=(-.138+.125*i/cols-tmp.z)*spring;
    p.copy(tmp).applyMatrix4(pelvis);
   }
   for(let pass=0;pass<5;pass++){
    for(let j=1;j<=rows;j++){
     const row=grid[j];
     for(let i=0;i<=cols;i++){
      const p=row[i];
      if(i){
       const w=grid[0][i].distanceTo(grid[0][i-1]);
       constrain(row[i-1],p,Math.max(.012,w),.53,true);
      }
      if(j>1)constrain(grid[j-2][i],p,2*pitch,.16,j>2);
      constrain(grid[j-1][i],p,pitch,.96,j>1);
      // The skirt and forearm support the cloth only on contact.
      tmp.copy(p).applyMatrix4(inverse);
      const skirt=(.198+.025*(1-S(.85,1.09,tmp.y)))*(1-S(1.09,1.29,tmp.y));
      const reach=1-S(.105,.22,Math.abs(tmp.z));
      const gap=skirt*reach-side*tmp.x;
      if(gap>0){
       tmp.x+=side*gap*S(0,.105,j*pitch)*.45;
       p.copy(tmp).applyMatrix4(pelvis);
      }
     }
    }
   }
  }
  for(let i=0;i<=cols;i++){
   last[i].copy(roots[i]);
   for(let j=0;j<=rows;j++){
    if(reset)prev[j][i].copy(grid[j][i]);
    local[j][i].subVectors(grid[j][i],roots[i]).applyMatrix3(axisMatrix);
   }
  }
  ready=true;
 }

 function sample(x,y,z,d,at,out){
  const u=Math.max(0,Math.min(cols,(Math.abs(x)-.208)/pitch)),i=Math.min(cols-1,Math.floor(u));
  const t=Math.min(rows,d/pitch),j=Math.min(rows-1,Math.floor(t));
  a.lerpVectors(local[j][i],local[j][i+1],u-i);
  b.lerpVectors(local[j+1][i],local[j+1][i+1],u-i);
  delta.lerpVectors(a,b,t-j);
  const gather=S(0,.095,d),pinch=S(.165,.37,d);
  const bend=b.sub(a).normalize();
  // Folds gather below the elbow. Curvature and local slack change with
  // the moving surface; there is no clock-driven oscillation.
  const slack=1-Math.min(1,delta.length()/Math.max(.001,d));
  const phase=u*1.68+d*7+1.1*bend.z+.65*Math.sin(8*d+u*.68);
  const wrinkle=(Math.sin(phase)+.33*Math.sin(2*phase+.5))*(.005+.004*down+.011*slack);
  at(x,y+d,z*(1-gather*down*.32),out);
  out.add(delta);
  normal.set(0,0,1).addScaledVector(bend,-bend.z).normalize();
  out.addScaledVector(normal,gather*(1-.5*pinch)*wrinkle);
  // Under compression the folds turn around the arm. The seam remains
  // common to both faces and the printed panel follows their relief.
  const pleat=Math.sin(u*1.53+7*d+.8*bend.z)+.32*Math.sin(3.06*u-9*d);
  const crease=Math.sin(68*d+u*.72+2*bend.x);
  out.addScaledVector(outward,gather*down*(.013*pleat+.006*crease*(1-pinch)));
 }
 return {step,sample};
}



