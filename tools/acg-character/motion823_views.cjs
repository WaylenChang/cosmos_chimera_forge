// Reuse the 812 recorder and the existing dedicated browser, one disposable tab.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const tag=process.argv[2];
const script=fs.readFileSync(path.join(__dirname,'motion812_check.cjs'),'utf8')
 .replace('811|812[a-z]?','822d|823[a-z]?')
 .replace("home,'motion812',tag",tag==="822d"?"home,'motion822',tag":"home,'motion823',tag")
 .replace('  if(preset)await ev','  return await probe({ev,send,out,save});\n  if(preset)await ev');
function inventory(){
 playback96.stop();cancelAnimationFrame(frame);
 const v=views[0],keys=attr=>[...document.querySelectorAll('[data-'+attr+']:not(:disabled)')].map(e=>e.getAttribute('data-'+attr));
 window.test822={v,now:performance.now(),names:[...v.bones.keys()].filter(n=>/^(?:Root|Hips|Spine|Chest|UpperChest|Head|Neck|(?:Left|Right)(?:UpperLeg|LowerLeg|Foot|Toes|Shoulder|UpperArm|LowerArm|Hand))$/.test(n))};
 const actions=keys('clip'),combos=keys('combo-clip'),presets={};
 $('roomTab2').click();
 for(const b of document.querySelectorAll('[data-preset]')){
   if(b.disabled){presets[b.dataset.preset]=null;continue}
   b.click();presets[b.dataset.preset]=keys('step').map(n=>armed803.menu[n]?armed803.resolve(n):n);
 }
 return {actions,combos,presets,names:test822.names,available:[...asset.actualClips.values()].map(a=>a.name),missing:actions.filter(n=>!combos.includes(n))};
}
function step822(count){
 const {v,names}=test822,p=playback96,records=[];
 for(let i=0;i<count;i++){
  test822.now+=1000/30;p.pump(test822.now);p.render();updatePlayback();
  if(views[0]!==v||!renderer.info.render.triangles)throw Error('Lost dressed actor');
  const bones=names.map(n=>v.bones.get(n).quaternion.toArray());
  const local=v.mixer.existingAction(v.clip).time*30;
  const active=document.querySelector('li[aria-current="step"] [data-step]');
  const slot=active?Array.prototype.indexOf.call(active.parentElement.parentElement.children,active.parentElement):-1;
  records.push({slot,clip:v.clip.name,tick:Math.round(local),phase:v.exchange805?.kind||'play',blend:!!v.sequenceMix,
    done:Object.values(live415).map(w=>w.done),body:body103.stats.body,bones,
    hip:v.bones.get('Hips').position.toArray(),soles:['Left','Right'].map(side=>{
      const foot=v.bones.get(side+'Foot');
      return [-.045,.105].map(z=>v.clone.worldToLocal(foot.localToWorld(foot.position.clone().set(0,.8*.143+.6*z,.6*.143-.8*z))).toArray());
    })});
 }
 return records;
}
async function probe({ev,send,out,save}){
 const menu=await ev('('+inventory.toString()+')()');
 save('menu',menu);console.log(menu.actions.length,menu.combos.length,Object.keys(menu.presets).length,menu.missing);
 assert(!menu.missing.length&&menu.names.length===23);
 if(process.env.MENU822)return;
 if(process.env.ALL822)return await require(path.join(__dirname,"motion823_presets.cjs"))({ev,menu,out,step822,save});
 const rows=[];
 async function advance(n,shot){
   rows.push(...await ev('('+step822.toString()+')('+n+')'));
   if(shot){
    const jpg=await send('Page.captureScreenshot',{format:'jpeg',quality:89});
    fs.writeFileSync(path.join(out,shot+'.jpg'),Buffer.from(jpg.data,'base64'),{flag:'wx'});
   }
 }
 await ev("$('roomTab0').click()");
 await advance(9,'walk');await advance(34,'wrap');
 const run=async (name,n)=>{
   await ev("document.querySelector('[data-clip=\""+name+"\"]').click()");
   await advance(n,name+'-'+rows.length);
 };
 await run('chr_adv_sword_2h_run',5);
 await run('chr_adv_sword_2h_walk',18);
 await run('chr_adv_sword_2h_run',15);
 await advance(65,'run');
 for(const name of ['大劍拖地與起劍','雙持上撈與輪斬']){
   await ev("(()=>{$('roomTab2').click();document.querySelector('[data-preset=\""+name+"\"]').click();$('comboPlay').click();return true})()");
   await advance(120,name+'-a');await advance(120,name+'-b');await advance(162,name+'-c');
   save('motion',rows);
 }
 const first=rows[0];
 const bad=rows.filter((r,i)=>r.done.length!==3||r.done.some((v,j)=>v!==first.done[j]+i)||r.body!==first.body+i);
 const order=rows.filter((r,i)=>r.phase==='play'&&(!i||r.clip!==rows[i-1].clip||rows[i-1].phase!=='play')).map(r=>r.clip);
 save('counters',{order,bad:bad.length,count:rows.length});
 console.log(order,bad.length);
 assert.equal(bad.length,0);
}
process.argv[3]='';
new Function('require','__dirname','probe',script)(require,__dirname,probe);
