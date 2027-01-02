const studyF=process.argv.includes('--study-f');
// Exercise every solo wrap with the mounted single-actor player, including stance returns.
const reach=true,refined=process.argv[2]==='C';
const revision=studyF?18:reach?16:refined?13:12,version=studyF?'PF':reach?'PE':refined?'PC':'PB',layout=studyF?'linkF':reach?'linkE':refined?'polish':'chain';
const withTab=require('../cdp.cjs'),assert=require('node:assert/strict'),fs=require('node:fs');
const dir='.local/rebuild40/poles/',list=reach?['spear_2h','banner_2h','staff_2h','scythe']:Object.keys(JSON.parse(fs.readFileSync(dir+'play-A.json')));
async function run(){
 const result={};
 await withTab('http://127.0.0.1:19831/?weapon='+list[0]+'&version='+version+'#single',async({ev,wait})=>{
  await wait('window.stage?.versions&&stage.ready&&stage.mode==="single"',40000);
  await ev('stage.play(false);true');
  for(const stem of list){
   await ev('$("one").value='+JSON.stringify(stem)+';load("single").then(()=>true)');
   const stats=await ev(`(()=>{
    const a=stage.actors[0],root=a.root;
    if(a.row.revision!==${revision})throw Error('wrong bank');
    const nodes=['Hips','LeftFoot','RightFoot','LeftHand','RightHand'].map(k=>root.getObjectByName(k));
    nodes.push(root.children.find(c=>c.name.startsWith('Tool54_')));
    let peak=0,count=0,at='';
    for(const [role,c] of Object.entries(a.row.clips)){
     const sample=t=>{a.draw({role,t,x:0,w:1});return nodes.map(o=>o.matrixWorld.elements.slice())};
     const start=sample(0);sample(c.duration*.5);
     const end=sample(c.duration);
     for(let i=0;i<start.length;i++){
      const d=Math.max(...start[i].map((v,j)=>Math.abs(v+(j>=12&&j<=14?c.delta[j-12]:0)-end[i][j])));
      if(!Number.isFinite(d))throw Error('invalid wrap');
      if(d>peak){peak=d;at=role}
     }
     count++;
    }
    return {peak,count,at};
   })()`);
   console.log(stem,stats);
   assert(stats.peak<1e-5);result[stem]=stats;
  }
 });
 fs.writeFileSync(dir+(studyF?'F/':reach?'E/':refined?'C/':'')+'solo.json',JSON.stringify(result,null,2));
}
run().catch(e=>{console.error(e);process.exitCode=1});
