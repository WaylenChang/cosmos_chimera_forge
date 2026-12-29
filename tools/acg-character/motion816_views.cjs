// Exercise the normal button path on a single dressed actor. Keep offline
// stepping completely separate from the cold submission recorder.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');

module.exports = async ({ev,send,out,save}) => {
 const control = process.env.CONTROL816 === '1';
 const menu=await ev('('+function(){
   const ids = panel => new Set([...document.querySelectorAll(panel+' [data-clip],'+panel+' [data-combo-clip]')].filter(x=>!x.disabled).map(x=>x.dataset.clip||x.dataset.comboClip));
   const a=ids('#roomPanel0'),b=ids('#roomPanel2');
   playback96.stop(); cancelAnimationFrame(frame); window.now816=performance.now(); window.owner816=views[0];
   return {buttons:a.size,combo:b.size,missing:[...a].filter(k=>!b.has(k)),extra:[...b].filter(k=>!a.has(k)),
     routes:Object.keys(playback96.routes815).length, options:new Set(Object.values(armed803.menu).map(x=>x.stem)).size};
 }.toString()+')()');
 save('menu',menu);assert.equal(menu.options,40);assert.equal(menu.routes,668);
 assert.deepEqual(menu.missing,[]);
 assert(menu.extra.every(k=>!/^chr_(atk|adv|hit|def)_/.test(k)));
 function advance(id,tick,click) {
   if(click){
     const button=document.querySelector('[data-clip="chr_'+id+'"]');
     if(!button||button.disabled)throw Error('Missing '+id);
     button.click();
   }
   const rows=[],p=playback96;
   for(let i=0;i<tick+155;i++){
     now816+=1000/30;p.pump(now816);p.render();updatePlayback();
     const v=views[0],name=v.clip.name,local=v.mixer.existingAction(v.clip).time*30;
     rows.push({name,local,same:v===owner816,body:body103.stats.body,done:Object.values(live415).map(x=>x.done),
      blend:!!v.sequenceMix,tri:renderer.info.render.triangles,links:p.stats.links815||0});
     if([ 'chr_'+id,'chr_'+id+'_short'].includes(name)&&local>=tick-.001)break;
   }
   return rows;
 }
 const steps=[];
 async function take(id,tick,click=true,shot=false) {
   const rows=await ev('('+advance.toString()+')('+JSON.stringify(id)+','+tick+','+click+')');
   const last=rows.at(-1),start=rows.findIndex(x=>x.name===last.name);
   const summary={id,tick,delay:start,first:rows[start].local,last:last.local,links:last.links,blend:rows[start].blend};
   steps.push({summary,rows});save('steps',steps);console.log(summary);
   assert(['chr_'+id,'chr_'+id+'_short'].includes(last.name));
   assert(Math.abs(last.local-tick)<.001);
   if(shot){
     const jpg=await send('Page.captureScreenshot',{format:'jpeg',quality:92});
     fs.writeFileSync(path.join(out,id+'-'+tick+'.jpg'),Buffer.from(jpg.data,'base64'),{flag:'wx'});
   }
   return summary;
 }
 await take('adv_sword_2h_jump_left',18);
 const exact=await take('atk_sword_2h_jump_left',36);
 await take('adv_sword_2h_crouch',13);
 const low=await take('atk_sword_2h_rise',35);
 await take('adv_sword_2h_roll_right',26);
 const late=await take('atk_sword_2h_roll_right',52);
 await take('adv_sword_2h_roll_right',16);
 const early=await take('atk_sword_2h_roll_right',52);
 save('boundary',{exact,low,late,early});
 if(!control){
   assert.equal(exact.delay,0); assert(Math.abs(exact.first-19)<.001&&!exact.blend);
   assert.equal(low.delay,18);assert(Math.abs(low.first)<.001&&!low.blend);
   assert(late.delay>=21&&late.blend);assert.equal(early.delay,0);assert(Math.abs(early.first-17)<.001);
   await take('atk_sword_2h_front',35,true,true);
   await take('atk_sword_2h_front',42,false,true);
   await take('atk_sword_2h_sweep_l',35,true,true);
 }
 if(!control&&process.env.WIDE816!=='1'){
   await take('adv_banner_2h_roll_forward',12,true,true);
   await take('adv_banner_2h_roll_forward',16,false,true);
   await take('adv_banner_2h_roll_forward',22,false,true);
   await take('adv_banner_2h_roll_forward',33,false,true);
   const interrupt=await take('adv_banner_2h_roll_right',14,true,true);
   assert.equal(interrupt.delay,15);
   await take('adv_banner_2h_roll_right',15,false,true);
   await take('adv_banner_2h_roll_right',16,false,true);
   await take('atk_banner_2h_roll_right',52,true,true);
   await take('adv_dual_roll',18);
   await take('atk_dual_roll_left',52,true,true);
   await take('adv_dual_jump',14);
   await take('atk_dual_jump',43,true,true);
   await take('adv_sword_1h_sneak',17);
   await take('atk_sword_1h_sneak_rise',22,true,true);
   await take('adv_unarmed_run',12);
   await take('atk_unarmed_fist_dash',13,true,true);
   await take('adv_axe_hammer_2h_roll_forward',33,true,true);
   await take('adv_axe_hammer_2h_sneak',17);
   await take('atk_axe_hammer_2h_sneak_rise',35,true,true);
   await take('adv_sniper_2h_line_roll_backward',15,true,true);
   await take('atk_sniper_2h_line_roll_backward',52,true,true);
 }
 const all=steps.flatMap(x=>x.rows);
 assert(all.every((r,i)=>r.same&&r.tri>0&&r.body===all[0].body+i&&r.done.length===3&&r.done.every((v,j)=>v===all[0].done[j]+i)));
 save('counts',{ticks:all.length,links:all.at(-1).links});
};
