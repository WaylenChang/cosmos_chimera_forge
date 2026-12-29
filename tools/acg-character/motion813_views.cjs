// Diagnostic replay only. Keep the original mixer, fitter, transport and renderer.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
module.exports=async({ev,send,save,delay,out})=>{
 const mode=process.env.MODE813;
 const captures=[];
 await ev("playback96.stop();cancelAnimationFrame(frame);window.viewerTime813=performance.now();window.previousActor813=views[0];true");
 function sample(name,target,click){
  const p=playback96;
  if(click){
   const c=document.querySelector('[data-clip="chr_'+name+'"]');
   if(!c||c.disabled)throw Error('Missing control '+name);
   c.click();
   if(views[0]!==previousActor813) viewerTime813=performance.now();
  }
  const owner=views[0], remount=owner!==previousActor813;
  previousActor813=owner;
  const marks=[];
  for(let i=0;i<target+60;i++){
   viewerTime813+=1000/30;
   p.pump(viewerTime813);p.render();updatePlayback();
   const v=views[0], local=v.mixer.existingAction(v.clip).time*30;
   const pts={};
   for(const bone of ['Hips','Neck','LeftFoot','RightFoot','LeftLowerLeg','RightLowerLeg','LeftHand','RightHand']){
    pts[bone]=new THREE.Vector3().setFromMatrixPosition(v.bones.get(bone).matrixWorld).toArray();
   }
   const mix=v.sequenceMix;
   const support=mix?.stop813?.legs?.[1]?.side;
   marks.push({name:v.clip.name,local,clock,pts,support,braking:!!mix?.stop813,blend:!!mix,
    lanes:Object.values(live415).map(s=>s.done),body:body103.stats.body,gear:v.studioProp?.name,
    triangles:renderer.info.render.triangles,same:v===owner});
   const wanted='chr_'+name;
   if((v.clip.name===wanted||v.clip.name===wanted+'_short')&&local>=target-.001)break;
  }
  return {remount,marks};
 }
 async function take(name,target,click=true,photo=true){
  const step=await ev('('+sample.toString()+')('+JSON.stringify(name)+','+target+','+click+')');
  captures.push({name,target,...step});save('poses',captures);
  const last=step.marks.at(-1);
  console.log(name,target,last.name,last.local,step.remount,last.gear,step.marks.length);
  assert([ 'chr_'+name, 'chr_'+name+'_short'].includes(last.name));
  assert(Math.abs(last.local-target)<.001);
  assert(step.marks.every(m=>m.same&&m.triangles>0&&Object.values(m.pts).flat().every(Number.isFinite)));
  if(photo){
   const ss=await send('Page.captureScreenshot',{format:'jpeg',quality:93});
   fs.writeFileSync(path.join(out,name+'-'+target+'-'+captures.length+'.jpg'), Buffer.from(ss.data,'base64'),{flag:'wx'});
  }
 }
 if(mode==='weapons'){
  await take('def_sword_2h_guard',3);
  await take('def_sword_2h_guard',24,false);
  await take('def_sword_2h_block',12);
  await take('def_sword_2h_parry',12);
  await take('atk_banner_2h_dash',32);
  await take('atk_dual_flurry',44);
  await take('atk_dual_flurry',45,false);
  await take('adv_axe_hammer_2h_roll',26);
  await take('adv_axe_hammer_2h_roll',27,false);
  await take('adv_axe_hammer_2h_roll',35,false);
 }else if(mode==='brake'){
  await take('adv_sword_2h_idle',20,true,false);
  for(const [speed,end,phase] of [['run','idle',27],['walk','crouch',18],['run','crouch',19],['walk','idle',25]]){
   await take('adv_sword_2h_'+speed,phase,true,false);
   await take('adv_sword_2h_'+end,4);
   await take('adv_sword_2h_'+end,12,false);
   await take('adv_sword_2h_'+end,22,false);
  }
 }else throw Error('Unknown diagnostic');
};
