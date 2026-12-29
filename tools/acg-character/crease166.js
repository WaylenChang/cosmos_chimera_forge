 // Separate the two sides of a chord crossing the inside of the elbow.
 // On the outside, keep long chords clear of the joint sphere. Diffuse
 // only the axial component so neighbouring yarns retain their winding.
 const axial166=new V(),up166=new V(),lat166=new V(),inter166=new V(),push166=new V();
 const pull166=draw154.map(face=>face.map(()=>new V())); const corrections166=draw154.map(face=>face.map(()=>new V()));
 function slit166(){
  if(along.dot(fore)>-.4)return;
  axial166.subVectors(fore,along).normalize();
  up166.addVectors(fore,along).normalize();
  const low=Math.sqrt(.5*(1+fore.dot(along)));
  const reach=Math.min(.232,0.0415/low);
  for(let f=0;f<2;f++){
   const face=draw154[f];for(const v of corrections166[f])v.setScalar(0);
   for(let c=0;c<W;c++){
    for(let i=c+W;i<N;i+=W){
     const p=face[i-W],q=face[i];

     const a=lat166.subVectors(p,joints[1].at).dot(across);
     const b=lat166.subVectors(q,joints[1].at).dot(across);
     const mid=inter166.lerpVectors(p,q,.5).sub(joints[1].at);
     if(mid.lengthSq()<0.052**2&&p.distanceToSquared(q)>.0016){
      const len=mid.length();
      push166.copy(axial166).multiplyScalar(-1.15*(0.052-len));
      for(let k=-5;k<=6;k++){
       const j=i+(k-1)*W;
       if(j>=0&&j<N)corrections166[f][j].addScaledVector(push166,1-smooth26(1,6,Math.abs(k-.5)));
      }
     }
     if(a*b>=0||along.dot(fore)>-.66)continue;
     inter166.lerpVectors(p,q,a/(a-b)).sub(joints[1].at);
     const x=inter166.dot(axial166),y=inter166.dot(up166);
     if(x<.06||x>reach||Math.abs(y)>.033)continue;
     push166.copy(axial166).multiplyScalar(reach-x).addScaledVector(up166,.003-y);
     for(let k=-6;k<=7;k++){
      const j=i+(k-1)*W;
      if(j<0||j>=N)continue;
      const delta=0.82*(1-smooth26(1,7,Math.abs(k-.5)));
      corrections166[f][j].addScaledVector(push166,delta);

     }
    }
   }
  }
  for(let f=0;f<2;f++)for(let i=0;i<N-W;i++){
    const a=corrections166[f],c=i%W;
    const diff=pull166[f][i].setScalar(0);
    if(c>0&&c<W-1){
     const face=draw154[f];
     const weight=1-smooth26(10,20,Math.floor(i/W));
     const d0=rest[f][i].distanceTo(rest[f][i-1]),d1=rest[f][i].distanceTo(rest[f][i+1]);
     diff.lerpVectors(face[i-1],face[i+1],d0/(d0+d1)).sub(face[i]);
     const projection=diff.dot(axial166);
     diff.copy(axial166).multiplyScalar(projection);
     const excess=Math.abs(projection);
     diff.multiplyScalar(weight*0.48*smooth26(.002,0.02,excess));
    }
    push166.setScalar(0);let w=0;
    for(let j=Math.max(-5,-c);j<=Math.min(5,W-1-c);j++){
     push166.addScaledVector(a[i+j],6-Math.abs(j));w+=6-Math.abs(j);
    }
    diff.addScaledVector(push166,1/w);
  }
  for(let f=0;f<2;f++)for(let i=0;i<N-W;i++){
    draw154[f][i].add(pull166[f][i]);
    if(i<W)draw154[1-f][i].copy(draw154[f][i]);
  }
 }
