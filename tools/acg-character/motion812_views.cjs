// Diagnostic route only. Keep the regular mixer, solver and present path on every tick.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
module.exports=async({send,ev,out,delay,save})=>{
 const views=[];
 const capture=async key=>{
  const r=await send('Page.captureScreenshot',{format:'jpeg',quality:92});
  const file=path.join(out,key+'.jpg');
  const dest=fs.existsSync(file)?path.join(out,key+'-'+views.length+'.jpg'):file;
  fs.writeFileSync(dest,Buffer.from(r.data,'base64'),{flag:'wx'});
 };
 await ev("playback96.stop();cancelAnimationFrame(frame);window.owner812=views[0];window.testTime812=performance.now();true");
 const switchTo=async(name,count)=>{
  const guard=process.env.SHOTS812==='guard';
  const data=await ev('('+review.toString()+')('+JSON.stringify(name)+','+count+','+guard+')');
  console.log(name,data.at(-1));views.push({name,data});save('switches',views);
  assert(data.at(-1).clip==='chr_'+name&&data.every(r=>r.same&&r.valid&&r.gear));
  if(guard)assert(Math.abs(data.at(-1).local*30-count)<.001);
  await capture(name);
 };
 const list=process.env.SHOTS812==='guard'?[
  ['def_sword_2h_block',12],['def_spear_2h_block',12],['def_dual_block',11],['def_ranged_line_block',13],['def_bow_line_block',13]
 ]:[
  ['adv_sword_2h_idle',24],['adv_sword_2h_crouch',34],['adv_sword_2h_idle',18],
  ['adv_sword_2h_jump',34],['adv_sword_2h_idle',22],['adv_sword_2h_roll',22],['adv_sword_2h_idle',19],
  ['adv_sword_2h_run',28],['adv_sword_2h_idle',20],['def_sword_2h_block',15]
 ];
 for(const [k,n] of list)await switchTo(k,n);
 function review(name,count,guard){
  const p=playback96;
  const c=document.querySelector('[data-clip="chr_'+name+'"]');
  if(!c||c.disabled)throw Error(name);
  c.click();
  if(guard){
   owner812=views[0];
   testTime812=performance.now();
  }
  const marks=[];
  let played=0;
  for(let i=0;i<count+(guard?12:50);i++){
   testTime812+=1000/30;p.pump(testTime812);p.render();updatePlayback();
   const v=views[0],bones=['Hips','UpperChest','RightHand','LeftHand','RightFoot','LeftFoot'];
   const points=bones.flatMap(k=>new THREE.Vector3().setFromMatrixPosition(v.bones.get(k).matrixWorld).toArray());
   const local=v.mixer.existingAction(v.clip).time;
   marks.push({clip:v.clip.name,clock,local,blend:!!v.sequenceMix,same:v===owner812,valid:points.every(Number.isFinite),points,gear:v.studioProp?.name||!!v.bow446,body:body103.stats.body,lanes:Object.values(live415).map(w=>w.done)});
   if(v.clip.name==='chr_'+name&&(guard?local*30>count-.001:++played===count))break;
  }
  return marks;
 }
};
