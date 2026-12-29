 // Track circular cuts by material index. Opposite vertices form seven
 // diameter constraints per ring. A length multiplier on each generator
 // lets bending redistribute strain without changing total yarn length.
 function round164({t,p,refs,n,cut,width,world,move,length}){
  if(width!==14||n!==350)throw Error('Unexpected waist cord topology');
  const center=new V(),cutCenter=new V(),dx=new V(),dy=new V(),dz=new V();
  const ax=new V(),ay=new V(),az=new V(),local=new V(),dir=new V();
  const edge=vectors(n),diameter=new Float64Array(n);
  function basis(read,x,y,z){
   x.copy(read(0)).sub(read(7)).normalize();
   y.copy(read(3)).sub(read(10));
   z.crossVectors(x,y).normalize();y.crossVectors(z,x);
  }
  const rest=vectors(n);
  for(let i=0;i<n;i++){
   rest[i].fromBufferAttribute(cut,i);
   move[i].fromBufferAttribute(p,i).applyMatrix4(refs[i].f);
  }
  for(let i=0;i<n;i+=width){
   center.setScalar(0);cutCenter.setScalar(0);
   for(let j=i;j<i+width;j++){
    center.addScaledVector(move[j],1/width);cutCenter.addScaledVector(rest[j],1/width);
   }
   basis(k=>rest[i+k],dx,dy,dz);basis(k=>move[i+k],ax,ay,az);
   for(let j=i;j<i+width;j++){
    local.subVectors(rest[j],cutCenter);
    world[j].copy(center).addScaledVector(ax,local.dot(dx)).addScaledVector(ay,local.dot(dy)).addScaledVector(az,local.dot(dz));
    if(j<i+7)diameter[j]=rest[j].distanceTo(rest[j+7]);
   }
  }
  for(let pass=0;pass<32;pass++){
   let peak=0;
   for(let c=0;c<width;c++){
    let error=0,norm=0;
    for(let i=width+c;i<n;i+=width){
     const e=edge[i].subVectors(world[i],world[i-width]);
     error+=length[i]-e.length();
     e.normalize();
    }
    peak=Math.max(peak,Math.abs(error));
    for(let i=width+c;i<n;i+=width){
     if(i+width<n)edge[i].sub(edge[i+width]);
     norm+=edge[i].lengthSq();
    }
    const gain=Math.max(-.003,Math.min(.003,error/Math.max(norm,.01)));
    for(let i=width+c;i<n;i+=width)world[i].addScaledVector(edge[i],gain);
   }
   for(let i=width;i<n;i+=width)for(let j=i;j<i+7;j++){
    dir.subVectors(world[j+7],world[j]);
    dir.multiplyScalar(.5*(1-diameter[j]/Math.max(1e-9,dir.length())));
    world[j].add(dir);world[j+7].sub(dir);
   }
   if(peak<.000015)break;
  }
  for(let i=0;i<n;i++)shift(p,i,refs[i],local.subVectors(world[i],move[i]));
  t.dirty=true;p.needsUpdate=true;normals94(t.geo);
 }
