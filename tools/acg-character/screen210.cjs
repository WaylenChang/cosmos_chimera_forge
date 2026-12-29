const stats=[];
for(const sample of results){
 const arms=new Map(sample.body.map(([id,...xyz])=>[id,new V(...xyz)]));
 const {inspect:test,root}=inspect(THREE,V,arms,tri);
 for(let j=0;j<4;j+=2){
  const pair=sample.panels.slice(j,j+2);
  const rest=sample.source.slice(j,j+2).map(a=>Array.from({length:2337},(_,i)=>new V().fromArray(a,3*i)));
  const pts=pair.map(s=>s.points.map(p=>new V(...p)));
  for(const depth of [.2,.35,.5,.7,1.4]){
   const grid=pts.map(face=>face.slice(0,2337).map(p=>p.clone()));
   const field=pts.map(face=>face.slice(2337,4674).map((p,i)=>p.clone().sub(face[i])));
   const gauge=field.map(line=>line.map(v=>v.length()));
   for(const line of field)for(const v of line)v.normalize();
   const sign=j===0?[-1,1]:[1,-1];
   shell210(grid,field,gauge,sign,2,4,depth,field.map(row=>row.map(x=>x.clone())));
   for(let f=0;f<2;f++)field[f].forEach((v,i)=>v.multiplyScalar(gauge[f][i]));
   for(let f=0;f<2;f++){
    const idx=j+f,p=grid[f],q={geo:{index:{array:meshIds[idx][0]}},binding:{index:{array:meshIds[idx][1]}}};
    const points=[...p,...field[f].map((v,i)=>v.clone().add(p[i]))];
    q.mesh={geometry:{attributes:{position:{count:points.length,array:[],itemSize:3,getX:()=>0,getY:()=>0,getZ:()=>0}}},matrixWorld:new THREE.Matrix4(),boneTransform:(i,v)=>v.copy(points[i])};
    q.source={attributes:{position:new THREE.BufferAttribute(Float64Array.from(sample.source[idx]),3)}};
    measureWalls(q,points);
    let rows=[],energy=0;
    for(let r=0;r<41;r++){
     let error=0;
     for(let i=r*57+1;i<(r+1)*57;i++){
      const dl=p[i].distanceTo(p[i-1])-rest[f][i].distanceTo(rest[f][i-1]);
      energy+=dl*dl;error+=1000*dl;
     }
     rows.push(error);
    }
    stats.push({name:sample.motion,idx,depth,hits:test(root,q).length,energy,upper:rows[0],peak:Math.max(...rows.map(Math.abs)),stretch:Math.max(...rows),...wallStats.get(q)});
   }
  }
 }
}
console.log(JSON.stringify(stats));
