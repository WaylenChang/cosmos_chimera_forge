// Take a bounded series at exact ticks. No use of the diagnostic clock in rate tests.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
module.exports=async({ev,send,save,delay,out})=>{
 const report=await ev("("+function(){
  const menu=armed803.menu, routes=playback96.routes815;
  const stems=[...new Set(Object.values(menu).map(x=>x.stem))];
  const missed=[],buttons=new Set([...document.querySelectorAll('[data-clip]')].filter(x=>!x.disabled).map(n=>n.dataset.clip));
  for(const s of stems){
   for(const type of ['adv','atk']){
    const parts=type==='adv'?['roll_forward','roll','roll_right','roll_backward','jump','jump_right','jump_left','jump_backward','sneak','crouch','idle','run']:
      ['rise','sneak_rise','sweep_l','sweep_r','roll','roll_left','roll_right','roll_backward','jump','jump_left','jump_right','jump_backward'];
    for(const part of parts){
      const k='chr_'+type+'_'+s+'_'+part;
      if(!buttons.has(k)||!menu[k]||type==='atk'&&!routes[k])missed.push(k);
    }
   }
  }
  return {stems,missed,buttons:buttons.size,count:asset.actualClips.size,armed:Object.keys(menu).length,links:Object.keys(routes).length};
 }.toString()+")()");
 save('menu',report);
 assert.equal(report.stems.length,40);
 assert.deepEqual(report.missed,[]);
 await ev("playback96.stop();cancelAnimationFrame(frame);window.at815=performance.now();window.actor815=views[0];true");
 const receipts=[];
 function step(name,end,click){
  if(click){
   const button=document.querySelector('[data-clip="chr_'+name+'"]');
   if(!button||button.disabled)throw Error('Missing button '+name);
   button.click();
  }
  const p=playback96;
  const rows=[];
  for(let i=0;i<end+110;i++){
   at815+=1000/30;p.pump(at815);p.render();updatePlayback();
   const v=views[0],actual=v.clip.name,local=30*v.mixer.existingAction(v.clip).time;
   const pose={};
   for(const bone of ['Hips','LeftHand','RightHand','LeftFoot','RightFoot','Head']){
    pose[bone]=new THREE.Vector3().setFromMatrixPosition(v.bones.get(bone).matrixWorld).toArray();
   }
   const edge=(v.rack806?.active?.temp?.kit613||v.kit613)?.left?.matrix.elements.slice();
   rows.push({actual,local,pose,edge,gear:v.studioProp?.name,body:body103.stats.body,lanes:Object.values(live415).map(x=>x.done),same:v===actor815,tri:renderer.info.render.triangles,blend:!!v.sequenceMix});
   if([ 'chr_'+name,'chr_'+name+'_short'].includes(actual)&&local>=end-.0001)break;
  }
  return {rows,links:p.stats.links815,last:p.stats.last815};
 }
 async function take(name,end,click=true,photo=true){
  const record=await ev('('+step.toString()+')('+JSON.stringify(name)+','+end+','+click+')');
  receipts.push({name,end,...record});save("steps",receipts);
  const last=record.rows.at(-1);
  console.log(name,end,last.actual,last.local,record.links);
  assert(['chr_'+name,'chr_'+name+'_short'].includes(last.actual));
  assert(Math.abs(last.local-end)<.001);
  if(photo){
   const ss=await send('Page.captureScreenshot',{format:'jpeg',quality:91});
   fs.writeFileSync(path.join(out,name+'-'+end+'.jpg'),Buffer.from(ss.data,'base64'),{flag:'wx'});
  }
 }
 await take('adv_sword_2h_crouch',32);
 await take('atk_sword_2h_rise',18);
 await take('atk_sword_2h_rise',35,false);
 await take('atk_sword_2h_rise',45,false);
 await take('adv_sword_2h_sneak',17);
 await take('atk_sword_2h_sneak_rise',35);
 await take('adv_axe_hammer_2h_roll_forward',17);
 await take('atk_axe_hammer_2h_roll',46);
 await take('adv_dual_roll_right',18);
 await take('atk_dual_roll_right',52);
 await take('adv_sword_shield_guard_jump_left',15);
 await take('atk_sword_shield_guard_jump_left',36);
 await take('adv_ranged_line_jump_backward',16);
 await take('atk_ranged_line_jump_backward',36);
 if(/815[ef]/.test(out)){
  await take('adv_sword_2h_run',15);
  await take('atk_sword_2h_dash',36);
  await take('adv_banner_2h_roll_right',14);
  await take('adv_banner_2h_roll_right',15,false);
  await take('adv_banner_2h_roll_right',16,false);
  await take('atk_banner_2h_roll_right',52);
 }
 if(/815f/.test(out)){
  await take('adv_dual_idle',22);
  await take('atk_dual_flurry',2);
  await take('atk_dual_flurry',18,false);
  await take('atk_dual_flurry',69,false);
  const base=receipts.at(-4).rows.at(-1).edge;
  const angles=receipts.slice(-3).flatMap(r=>r.rows).filter(r=>r.actual.startsWith('chr_atk_dual_flurry')).map(r=>{
   assert(r.edge&&base);
   const normal=m=>Math.hypot(m[0],m[1],m[2]);
   const dot=r.edge.slice(0,3).reduce((a,x,i)=>a+x*base[i],0)/normal(r.edge)/normal(base);
   const deg=Math.acos(Math.min(1,Math.max(-1,dot)))*180/Math.PI;
   return [Math.round(r.local),deg];
  });
  save('edge',angles);
  assert(angles.some(([f,a])=>f===2&&a<.001));
  assert(angles.some(([f,a])=>f===18&&a>179.99));
  assert(angles.at(-1)[1]<5);
  assert(angles.every((r,i)=>!i||Math.abs(r[1]-angles[i-1][1])<24));
 }
 const rows=receipts.flatMap(r=>r.rows);
 assert(rows.every((r,i)=>r.same&&r.body===rows[0].body+i&&r.lanes.length===3&&r.lanes.every((n,j)=>n===rows[0].lanes[j]+i)&&r.tri>0));
 assert.equal(receipts.at(-1).links,/815[ef]/.test(out)?8:6);
 save('live-joins',{ticks:rows.length,matched:receipts.at(-1).links});
};
