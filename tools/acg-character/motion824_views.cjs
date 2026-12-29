// Mounted, fixed-step review on the existing room Chrome process.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const tag=process.argv[2];
let source=fs.readFileSync(path.join(__dirname,'motion812_check.cjs'),'utf8')
 .replace('811|812[a-z]?','823f|824[a-z]?')
 .replace("home,'motion812',tag","home,'motion824',tag");
function take(id,targets){
 const p=playback96;
 p.stop();cancelAnimationFrame(frame);
 $('roomTab0').click();
 const btn=document.querySelector('[data-clip="'+id+'"]');
 if(!btn||btn.disabled)throw Error('Unavailable '+id);
 btn.click();
 const v=views[0],rows=[],shots=[];
 let now=performance.now(),start;
 for(let i=0;i<=Math.max(...targets)+145;i++){
   p.pump(now);p.render();updatePlayback();now+=1000/30;
   if(views[0]!==v||!renderer.info.render.triangles)throw Error('Missing actor');
   const tick=Math.round(v.mixer.existingAction(v.clip).time*30);
   const lanes=Object.values(live415);
   start??=lanes.map(w=>w.done);
   if(lanes.some((w,j)=>w.errors||w.done!==start[j]+i))throw Error('Worker step '+i);
   const at=n=>v.bones.get(n).getWorldPosition(new THREE.Vector3());
   rows.push({tick,name:v.clip.name,blend:!!v.sequenceMix,
     arms:['Left','Right'].map(s=>['UpperArm','LowerArm','Hand'].map(n=>v.clone.worldToLocal(at(s+n)).toArray()))});
   if(v.clip.name!==id||v.sequenceMix||v.exchange805?.kind||!targets.includes(tick))continue;
   const target=at('UpperChest');
   target.y-=.11;
   for(const yaw of [0,65]){
     const camera=v.camera.clone(),angle=yaw*Math.PI/180;
     const radius=.61/Math.tan(camera.fov*Math.PI/360)/Math.min(1,camera.aspect);
     camera.position.copy(target).add(new THREE.Vector3(Math.sin(angle)*radius,.12,Math.cos(angle)*radius));
     camera.lookAt(target);camera.updateMatrixWorld(true);
     renderer.clear();renderer.render(v.scene,camera);
     shots.push({tick,yaw,url:renderer.domElement.toDataURL('image/jpeg',.96).split(',')[1]});
   }
   if(tick===Math.max(...targets))break;
 }
 return {rows,shots};
}
async function probe({ev,out,save}){
 const tests={
   chr_atk_axe_hammer_2h_sweep_r:[23,29,35],
   chr_adv_axe_hammer_2h_idle:[48],
   chr_atk_spear_2h_rise:[37,51],
   chr_atk_sword_2h_jump_left:[53],
   chr_atk_axe_1h_sneak_rise:[13],
   chr_atk_sling_whirl_sweep_l:[39],
   chr_atk_bow_line_sweep_l:[12],
   chr_adv_sword_2h_walk:[25]
 };
 if(tag==='824g'){
   tests.chr_adv_spear_2h_roll_right=[31];
   tests.chr_atk_spear_2h_roll_right=[31];
   tests.chr_atk_axe_2h_jump_backward=[24,26,28,36];
 }
 for(const [id,targets] of Object.entries(tests)){
   const {rows,shots}=await ev('('+take.toString()+')('+JSON.stringify(id)+','+JSON.stringify(targets)+')');
   save(id,rows);assert.equal(shots.length,targets.length*2,id);
   console.log(id,shots.length,rows.length,rows.at(-1).name,rows.at(-1).tick);
   for(const s of shots)fs.writeFileSync(path.join(out,id+'-'+s.tick+'-'+s.yaw+'.jpg'),Buffer.from(s.url,'base64'));
 }
}
if(process.argv[3]==='--views'){
 process.argv[3]='';
 source=source.replace('  if(preset)await ev','  return await probe({ev,out,save});\n  if(preset)await ev');
}
new Function('require','__dirname','probe',source)(require,__dirname,probe);
