 // Compress the supporting fabric against the inner face of the posed band.
 // Always evaluate the uncompressed garment first, including after remount.
 const cloth=refs.filter(o=>!o.cover);
 for(const o of cloth){
  const {m}=o,src=m.geometry,g=src.clone();
  m.geometry=g;o.p=g.attributes.position;o.base=src.attributes.position;o.baseNormal=src.attributes.normal;
  cleanup.push(()=>{if(m.geometry===g)m.geometry=src;g.dispose()});
 }
 function resetSeat(){
  for(const o of cloth)if(o.changed){
   o.p.copyArray(o.base.array);o.p.needsUpdate=true;
   o.m.geometry.attributes.normal.copyArray(o.baseNormal.array);
   o.m.geometry.attributes.normal.needsUpdate=true;o.changed=false;
  }
 }

 const point=new V(),diff=new V(),move=new V(),local=new V(),skin=new T.Matrix4(),bone=new T.Matrix4();
 function press(){
  const strips=[],width=navy?20:12;
  for(const {m,p,strap} of objects){
   if(!strap||!m.visible)continue;
   let last;
   for(let i=0;i<p.count;i+=width){
    const c=new V(),ring=[];
    for(let j=i;j<i+width;j++){
     const v=m.boneTransform(j,new V().fromBufferAttribute(p,j)).applyMatrix4(m.matrixWorld).applyMatrix4(inverse);
     c.add(v);ring.push(v);
    }
    c.divideScalar(width);
    if(last){
     const t=c.clone().sub(last.c),len=t.length();t.normalize();
     const mid=c.clone().lerp(last.c,.5);
     const w=S(1.16,1.29,mid.y);
     const n=new V(mid.x*(1-w),w*(mid.y-1.25),mid.z);
     n.addScaledVector(t,-n.dot(t)).normalize();
     const u=new V().crossVectors(t,n);
     let half=0,depth=0;
     const profile=[];
     for(const row of [last,{c,ring}])for(const v of row.ring){
      diff.subVectors(v,row.c);
      profile.push(diff.dot(u),-diff.dot(n));
      half=Math.max(half,Math.abs(diff.dot(u)));depth=Math.max(depth,-diff.dot(n));
     }
     strips.push({mid,t,n,u,len,half,depth,profile});
    }
    last={c,ring};
   }
  }
  // Reject distant stations once per spatial cell.
  const cells=new Map();
  for(const o of cloth){
   const {m,p,base}=o;if(!m.visible||!m.parent.visible)continue;
   const {skinIndex:si,skinWeight:sw}=m.geometry.attributes;
   for(let i=0;i<p.count;i++){
    if(base.getY(i)<.99||Math.abs(base.getX(i))>.28)continue;
    m.boneTransform(i,point.fromBufferAttribute(base,i)).applyMatrix4(m.matrixWorld).applyMatrix4(inverse);
    let best=0;
    const x0=Math.floor(point.x*20),y0=Math.floor(point.y*20),z0=Math.floor(point.z*20);
    const key=x0+100*y0+10000*z0;
    let nearby=cells.get(key);
    if(!nearby){
     diff.set((x0+.5)/20,(y0+.5)/20,(z0+.5)/20);
     nearby=strips.filter(s=>s.mid.distanceToSquared(diff)<.018);
     cells.set(key,nearby);
    }
    for(const {mid,t,n,u,len,half,depth,profile} of nearby){
     diff.subVectors(point,mid);
     if(diff.lengthSq()>.008)continue;
     const along=Math.abs(diff.dot(t))-len*.5,across=Math.abs(diff.dot(u))-half;
     if(along>.018||across>.016)continue;
     const shoulder=S(1.17,1.28,mid.y);
     let inset=depth;
     if(shoulder){
      const x=diff.dot(u);
      // Interpolate the two ring profiles at the closest longitudinal station.
      const blend=Math.min(1,Math.max(0,.5+diff.dot(t)/len));
      const stride=2*width;
      inset=-.04;
      for(let j=0;j<stride;j+=2){
       const pos=profile[j]+blend*(profile[j+stride]-profile[j]);
       const h=profile[j+1]+blend*(profile[j+stride+1]-profile[j+1]);
       if(navy)inset=Math.max(inset,h-.32*Math.abs(x-pos));
       else for(let k=j;k<profile.length;k+=stride)
        inset=Math.max(inset,profile[k+1]-.55*Math.abs(x-profile[k]));
      }
     }
     const d=diff.dot(n)+depth+(.0015+shoulder*(inset-depth-(navy ? .00125:.0011)));
     if(d<=0||d>.034)continue;
     const a=Math.min(.017-(navy ? .012:.0135)*shoulder,d)*(1-S(.016,.034,d))*(1-S(0,.018-(navy ? .014:.011)*shoulder,along))*(1-S(0,.016-(navy ? .006:0)*shoulder,across));
     if(a>best){best=a;move.copy(n).multiplyScalar(-a)}
    }
    if(!best)continue;
    // Invert this vertex's blended skin transform, without altering the rig.
    skin.elements.fill(0);
    for(let j=0;j<4;j++){
     const k=si.array[i*4+j],weight=sw.array[i*4+j];if(!weight)continue;
     bone.multiplyMatrices(m.skeleton.bones[k].matrixWorld,m.skeleton.boneInverses[k]);
     for(let h=0;h<16;h++)skin.elements[h]+=weight*bone.elements[h];
    }
    skin.multiply(m.bindMatrix).premultiply(m.bindMatrixInverse).premultiply(m.matrixWorld).premultiply(inverse);
    if(Math.abs(skin.determinant())<1e-7)continue;
    local.copy(point).add(move).applyMatrix4(skin.invert());
    p.setXYZ(i,local.x,local.y,local.z);o.changed=true;
   }
   if(o.changed){p.needsUpdate=true;m.geometry.computeVertexNormals()}
  }
 }
