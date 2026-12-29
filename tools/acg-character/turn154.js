 // Reconstruct the material between solver stations using a continuous
 // tangent field. Integrate from the arm and reconcile the shared seam.
 const draw154=mining?rest.map(face=>face.map(()=>new V())):null;
 const raw154=mining?rest.map(face=>face.map(()=>new V())):null;
 const gravity154=new V(0,-1,0);
 const line154=Array.from({length:41},()=>new V());
 const delta154=new V(),dir154=new V();
 function surface154(){
  for(let c=0;c<W;c++){
   const ease=smooth26(12,28,c);
   normal.crossVectors(across,fore);
   const roll=Math.atan2(across.y,normal.y)*smooth26(.2,.8,Math.hypot(fore.x,fore.z))*smooth26(36,56,c);
   let amount=.50,prevError=0,prevAmount=0;
   for(let attempt=0;attempt<(c>42?3:1);attempt++){
   let error=0;
   for(const [f,{base}] of panels.entries()){
    const face=draw154[f],cut=rest[f];
    for(let r=0;r<=40;r++){
     const i=r*W+c;
     if(r<=startRow||!c)line154[r].copy(base[i]);
     else{
      sample(sheets[f],(r-startRow)/3,c/4,line154[r]);
      line154[r].lerp(base[i],1-smooth26(0,4,c));
     }
     if(r>startRow&&c&&r<40){
      const residual=detail[f][i];
      delta154.copy(residual).transformDirection(panels[f].refs[i].m).multiplyScalar(residual.length()*smooth26(0,4,c));
      line154[r].add(delta154);
     }
     raw154[f][i].copy(line154[r]);
     face[i].copy(line154[r]);
     if(c>36&&r<22){
      bias.copy(joints[1].at).addScaledVector(fore,(c-36)*.0046);
      line154[r].sub(bias).applyAxisAngle(fore,amount*roll*(1-smooth26(5,22,r))).add(bias);
      face[i].copy(line154[r]);
     }
    }
    if(!ease)continue;
    for(let r=4;r<=40;r++){
     const i=r*W+c;
     const h=3+Math.round(3*(1-smooth26(8,25,r)));
     dir154.subVectors(line154[Math.min(40,r+h)],line154[Math.max(1,r-1-h)]);
     dir154.normalize().lerp(gravity154,.24*smooth26(3,17,r)).setLength(cut[i].distanceTo(cut[i-W]));
     delta154.addVectors(face[i-W],dir154);
     face[i].copy(delta154);
    }
   }
   if(!ease)break;
   const end=40*W+c;
   // A common tip can add length to one face while shortening the other.
   // Balance the two material paths without imposing a fixed bend angle.
   for(let pass=0;pass<5;pass++){
    delta154.subVectors(draw154[1][end],draw154[0][end]).multiplyScalar(.5);
    for(let f=0;f<2;f++){
     const face=draw154[f],cut=rest[f];
     let target=0,actual=0;
     for(let r=1;r<=40;r++){
      const i=r*W+c;
      if(r>=4)face[i].addScaledVector(delta154,(f?-1:1)*smooth26(3,40,r));
      target+=cut[i].distanceTo(cut[i-W]);
      actual+=face[i].distanceTo(face[i-W]);
     }
     if(pass===4){error+=(f?-1:1)*(actual-target);continue;}
     const scale=1+(target-actual)/Math.max(.12,actual-.064);
     for(let r=4;r<=40;r++){
      const i=r*W+c;
      face[i].sub(face[3*W+c]).multiplyScalar(scale).add(face[3*W+c]);
     }
    }
   }
   if(Math.abs(error)<.0003)break;
   const next=attempt===0?amount+.1:amount-error*(amount-prevAmount)/(error-prevError||1);
   prevAmount=amount;prevError=error;
   amount=Math.min(1,Math.max(0,next));
   }
   for(let f=0;f<2;f++)for(let r=4;r<=40;r++){
    const i=r*W+c;
    draw154[f][i].lerp(raw154[f][i],1-ease*smooth26(20,29,c+10*(1-smooth26(14,32,r))));
   }
  }
 }
