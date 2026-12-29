 // Each sewn section has winding number one around its support. Build
 // two continuous paths to the simulated lower seam rather than blending
 // a wrapped wall through the arm when it changes sides.
 const down161=new V(),side161=new V(),load161=new V(),mid161=new V();
 const tangent161=new V(),base161=new V(),point161=new V(),forward161=new V();
 function wrap161(){
  const sign=side==='Left'?1:-1;
  const bend=Math.acos(Math.max(-1,Math.min(1,along.dot(fore))));
  const L=joints[0].at.distanceTo(joints[1].at);
  const field=[];
  for(let c=0;c<W;c++){
   const k=N-W+c;
   const s=Math.max(.006-L,(c-36)*.0046);
   field.push(new V().lerpVectors(draw154[0][k],draw154[1][k],.5).sub(joints[1].at).addScaledVector(s<0?along:fore,-s));
  }
  for(let c=0;c<W;c++){
   const end=N-W+c;
   const station=Math.max(.006-L,(c-36)*.0046);
   const t=smooth26(26,46,c);
   forward161.copy(along).applyAxisAngle(across,t*bend);
   base161.copy(joints[1].at).addScaledVector(station<0?along:fore,station);
   const radius=.051+.014*(1-smooth26(0,.55,(station+L)/L));
   const length=.5*(cut160[0][end]+cut160[1][end]);
   load161.setScalar(0);
   let weight=0;
   for(let j=0;j<W;j++){
    const w=(1+3*j/W)/(1+((c-j)/10)**2);
    load161.addScaledVector(field[j],w);weight+=w;
   }
   load161.divideScalar(weight);
   const axial=load161.dot(forward161);
   down161.copy(load161).addScaledVector(forward161,-axial);
   const span=down161.length();
   const extra=length-radius*Math.PI;
   const z=extra*axial/Math.max(.001,load161.length());
   // Resolve low radial tension using the orientation of the fitted cuff.
   tangent161.crossVectors(forward161,across);
   const turn=Math.atan2(down161.dot(across),down161.dot(tangent161));
   const avoid=smooth26(.35,1.76,bend)*(1-smooth26(.015,.16,Math.abs(station)));
   const x=down161.dot(tangent161),y=down161.dot(across);
   const common=field[W-1].dot(across);
   const phi=Math.atan2(y+.24*common/Math.max(.01,span),x);
   const safe=phi+(Math.max(-1.22,Math.min(1.22,phi))-phi)*smooth26(.26,1.6,bend);
   down161.copy(tangent161).multiplyScalar(Math.cos(safe)).addScaledVector(across,Math.sin(safe));
   side161.crossVectors(down161,forward161).normalize();
   let lo=0,hi=1.53;
   for(let i=0;i<16;i++){
    const m=(lo+hi)*.5;
    if(radius*(Math.PI-m)+Math.hypot(radius*Math.tan(m),z)<length)lo=m;else hi=m;
   }
   const angle=Math.PI-lo;
   const circular=angle*radius;
   const distance=radius/Math.cos(lo);
   const tip=tip160.copy(base161).addScaledVector(down161,distance).addScaledVector(forward161,z);
   for(let f=0;f<2;f++){
    const face=draw154[f];
    const orientation=sign*Math.sign(rest[f][20*W+c].z);
    for(let r=0,i=c;r<=40;r++,i+=W){
     const s=cut160[f][i]*length/cut160[f][end];
     const theta=Math.min(angle,s/radius);
     point161.copy(base161).addScaledVector(down161,-radius*Math.cos(theta)).addScaledVector(side161,orientation*radius*Math.sin(theta));
     if(s>circular)point161.lerp(tip,(s-circular)/(length-circular));
     // Join the two cylindrical supports in their bisector plane.
     // The inside of a bent tube must clear both limbs at once.
     mid161.subVectors(point161,base161);
     const distanceIn=mid161.dot(tangent161)*-1;
     if(distanceIn>0){
      const sArm=station+mid161.dot(forward161);
      const inset=distanceIn*Math.tan(.5*Math.min(bend,2.42));
      const axis=sArm<0?along:fore;
      high160.crossVectors(across,axis);
      root160.copy(joints[1].at).addScaledVector(axis,sArm+(sArm<0?-1:1)*inset)
        .addScaledVector(high160,distanceIn).addScaledVector(across,mid161.dot(across));
      point161.lerp(root160,(1-smooth26(.055,.195,Math.abs(sArm)))*(1-smooth26(.055,.095,distanceIn)));
     }
     // Beyond the turned shoulder the free grid supplies the trajectory.
     const released=smooth26(.03,.185,s-circular)*smooth26(.215,.315,length);
     face[i].lerp(point161,1-released);
    }
   }
  }
 }
