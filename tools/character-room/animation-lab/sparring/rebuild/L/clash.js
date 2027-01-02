 // Only the visible pause and spark track the crossing. The original plan
 // still owns every outcome, command window, transition and freeze duration.
 const planCombat=plan;
 function bladeFaces(actor){
  const mesh=actor.root.children.find(o=>o.name.startsWith('Tool54_'));
  if(!mesh?.geometry)return null;
  const {index,attributes}=mesh.geometry,xyz=attributes.position;
  const points=Array.from({length:xyz.count},(_,i)=>new THREE.Vector3().fromBufferAttribute(xyz,i));
  const tris=[];
  for(let i=0;i<(index?.count||xyz.count);i+=3){
   const f=[i,i+1,i+2].map(j=>index?index.getX(j):j);
   if(f.some(j=>points[j].y>.225))tris.push(f);
  }
  return pose=>{
   actor.draw(pose);
   mesh.updateWorldMatrix(true,false);
   const verts=points.map(p=>p.clone().applyMatrix4(mesh.matrixWorld));
   return tris.map(ids=>{
    const v=ids.map(j=>verts[j]);
    return {v,box:new THREE.Box3().setFromPoints(v)};
   });
  };
 }
 function bladeCrossing(a,b){
  const ray=new THREE.Ray(),point=new THREE.Vector3(),dir=new THREE.Vector3();
  function cuts(u,v){
   for(let i=0;i<3;i++){
    const start=u[i];
    dir.subVectors(u[(i+1)%3],start);
    const span=dir.length();
    if(span<1e-8)continue;
    ray.set(start,dir.normalize());
    if(ray.intersectTriangle(...v,false,point)&&start.distanceTo(point)<=span+1e-7)return true;
   }
  }
  for(const u of a)for(const v of b){
   if(u.box.intersectsBox(v.box)&&(cuts(u.v,v.v)||cuts(v.v,u.v)))return point.toArray();
  }
  return null;
 }
 plan=(a,b,...args)=>{
  const sim=planCombat(a,b,...args);
  if(![a,b].every((r,i)=>r.revision===25&&r.stem==='sword_2h'&&state.actors[i]?.row===r))return sim;
  for(const turn of sim.turns){
   if(turn.outcome!=='parry')continue;
   const [left,right]=state.actors.map(bladeFaces);
   if(!left||!right)continue;
   const local=sim.tick(turn.wall).right.t;
   const flag=sim.flags.find(f=>f.t===turn.wall&&f.name===terms.parry);
   const start=Math.ceil(local*240-1e-7);
   // Sample the unstopped action for up to three native frames. Keep the
   // original hold if the blades do not meet, including all misses.
   for(let i=-1;i<6;i++){
    const dt=i<0?0:(start+i)/240-local;
    if(dt<0)continue;
    const pose=sim.tick(turn.wall+(dt?turn.freeze+dt:0));
    if(pose.right.role!=='parry')break;
    const hit=bladeCrossing(left(pose.left),right(pose.right));
    if(!hit)continue;
    turn.decision=turn.time;
    turn.point=hit;
    turn.time+=dt;
    turn.wall+=dt;
    if(flag)flag.t=turn.wall;
    break;
   }
  }
  return sim;
 };
