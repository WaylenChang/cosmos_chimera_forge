 // Select triangles once in material space. Skin the same barycentric
 // coordinates on every tick, including a discontinuous animation wrap.
 const source423=view.meshes.find(e=>e.mesh===cap).source.attributes.position;
 const triangles423=cap.geometry.index.array;
 const stitches=rest.map(face=>{
  return Array.from({length:16},(_,r)=>{
   const target=face[r*W];
   let best=Infinity,binding;
   const tri=new THREE.Triangle();
   for(let i=0;i<triangles423.length;i+=3){
    const a=triangles423[i],b=triangles423[i+1],c=triangles423[i+2];
    tri.a.fromBufferAttribute(source423,a);
    tri.b.fromBufferAttribute(source423,b);
    tri.c.fromBufferAttribute(source423,c);
    tri.closestPointToPoint(target,point);
    const d=point.distanceToSquared(target);
    if(d<best){
     const w=tri.getBarycoord(point,new V());
     if(w&&w.x>=-1e-6&&w.y>=-1e-6&&w.z>=-1e-6){
      best=d;binding=[[a,w.x],[b,w.y],[c,w.z]];
     }
    }
   }
   if(!binding)throw Error('Missing shoulder triangle');
   return binding;
  });
 });
 const centres=stitches.map(face=>face.map(()=>new V()));
 function locate(){
  for(let f=0;f<2;f++)for(let r=0;r<16;r++){
   const x=centres[f][r].setScalar(0);
   for(const [k,w] of stitches[f][r])x.addScaledVector(cap.boneTransform(k,point.fromBufferAttribute(cover,k)).applyMatrix4(cap.matrixWorld),w);
  }
 }
 function attach(p,f){
  for(let r=0;r<21;r++){
   offset.subVectors(centres[f][Math.min(r,15)],p.base[r*W]);
   for(let c=0;c<9;c++)p.base[r*W+c].addScaledVector(offset,(1-smooth26(0,9,c))*(1-smooth26(15,20,r)));
  }
 }
