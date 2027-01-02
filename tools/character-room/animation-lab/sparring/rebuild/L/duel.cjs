// Run the original counter strategy against the two actual moving blade meshes.
const tab=require('../../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const dir='.local/rebuild40/poles/L/';
function measureBlades(){
 const [a,b]=stage.actors,T=THREE;
 const mesh=actor=>actor.root.children.find(o=>o.name.startsWith('Tool54_'));
 const tools=[mesh(a),mesh(b)];
 function blade(o){
  const g=o.geometry,p=g.attributes.position,idx=g.index;
  const vec=i=>new T.Vector3().fromBufferAttribute(p,idx?idx.getX(i):i);
  const tris=[];
  for(let i=0;i<(idx?.count||p.count);i+=3){
   const t=new T.Triangle(vec(i),vec(i+1),vec(i+2));
   if(Math.max(t.a.y,t.b.y,t.c.y)>.225)tris.push(t);
  }
  return tris;
 }
 const faces=tools.map(blade);
 function posed(i){
  const m=tools[i].matrixWorld;
  return faces[i].map(t=>{
   const verts=[t.a,t.b,t.c].map(p=>p.clone().applyMatrix4(m));
   return {verts,box:new T.Box3().setFromPoints(verts)};
  });
 }
 const ray=new T.Ray(),dir=new T.Vector3(),pt=new T.Vector3();
 function intersect(v,t){
  for(let i=0;i<3;i++){
   const p=v[i];dir.subVectors(v[(i+1)%3],p);const length=dir.length();
   if(length<1e-9)continue;
   ray.set(p,dir.normalize());
   if(ray.intersectTriangle(...t,false,pt)&&p.distanceTo(pt)<=length+1e-7)return true;
  }
  return false;
 }
 function overlap(){
  const l=posed(0),r=posed(1);
  for(const u of l)for(const v of r){
    if(!u.box.intersectsBox(v.box))continue;
    if(intersect(u.verts,v.verts)||intersect(v.verts,u.verts))return pt.toArray();
  }
  return null;
 }
 const rows=[];
 for(const gap of [0,-.25,.45,1.2])for(const offset of [0,-.22,.42,.8]){
   const sim=plan(a.row,b.row,'counter',gap,offset),turn=sim.turns[0];
   const response=sim.moves[1].find(v=>v.role==='parry');
   const freeze=turn.freeze,when=turn.time;
   const sample=t=>{
     const frame=sim.tick(t+(t>when?freeze:0));
     a.draw(frame.left);b.draw(frame.right);
     for(const actor of [a,b])actor.root.updateMatrixWorld(true);
     return {hit:overlap(),def:frame.right.role,local:frame.right.t*120};
   };
   const at=sample(when),hits=[];
   if(response){
    for(let h=0;h<=168;h++){
      const t=response.start+h/240;
      if(Math.abs(t-turn.at)>.5)continue;
      const x=sample(t);
      if(x.hit&&x.def==='parry')hits.push({frame:h/2,pos:x.hit});
    }
   }
   const decision=turn.decision??turn.time;
   const start=sim.tick(turn.wall),mid=sim.tick(turn.wall+freeze*.5),end=sim.tick(turn.wall+freeze);
   const stopped=Math.max(...[mid,end].flatMap(v=>['left','right'].map(role=>Math.abs(v[role].t-start[role].t))));
   if(stopped>1e-6)throw Error('movement during hold');
   rows.push({gap,offset,outcome:turn.outcome,second:sim.turns[1].outcome,decision,wall:turn.wall,at,freeze,stopped,hits});
 }
 return {revision:b.row.revision,faces:faces.map(f=>f.length),rows};
}
(async()=>{
 for(const stage of process.argv.length>2?process.argv.slice(2):['K','L']){
  const url='http://127.0.0.1:19831/?weapon=sword_2h&opponent=sword_2h&version=P'+stage+'&policy=counter&at=contact';
  await tab(url,async({wait,ev,send})=>{
    await wait('window.stage?.versions',30000);
    const policy=await ev("stage.play(false);$('policy').value");
    assert.equal(policy,'counter');
    const check=await ev("({mode:stage.mode,t:stage.time,wall:stage.sim.turns[0].wall,out:stage.sim.turns[0].outcome})");
    assert.equal(check.mode,'duel');assert.equal(check.out,'parry');assert(Math.abs(check.t-check.wall)<1e-5);
    for(const [moment,dt] of [['prep',-.08],['decision',0],['touch',.112]]){
       await ev("stage.seek(stage.sim.turns[0].wall+("+dt+"));true");
       const img=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
       fs.writeFileSync(dir+'duel-'+stage+'-'+moment+'.jpg',Buffer.from(img.data,'base64'));
    }
    const data=await ev('('+measureBlades.toString()+')()');
    if(stage==='L')for(const r of data.rows){
      if(!r.offset&&r.gap<=0)assert(r.at.hit&&r.outcome==='parry'&&r.freeze===.1);
      if(r.outcome!=='parry')assert.equal(r.wall,r.decision);
    }
    assert.equal(data.revision,stage==='K'?24:25);
    assert(Math.min(...data.faces)>0);
    console.log(stage,policy,data.faces);
    for(const r of data.rows)if(!r.offset||r.hits.length)console.log(r.gap,r.offset,r.outcome,r.at.def,r.at.local.toFixed(1),r.hits.length,r.hits[0]?.frame,r.hits.at(-1)?.frame,!!r.at.hit);
    fs.writeFileSync(dir+'blades-'+stage+'.json',JSON.stringify({...data,url,policy},null,1));
  });
 }
})().catch(e=>{console.error(e);process.exitCode=1});
