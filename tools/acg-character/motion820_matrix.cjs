const fs=require("fs"),path=require("path"),assert=require('node:assert/strict');
const tag=process.argv[2],mode=process.argv[3];
const script=fs.readFileSync(path.join(__dirname,"motion812_check.cjs"),"utf8")
 .replace('811|812[a-z]?','819d|820[a-z]?').replace("home,'motion812',tag","home,'motion820',tag")
 .replace('  if(preset)await ev','  return await probe({ev,send,out,save});\n  if(preset)await ev');
function advance(ids,full){
 const rows=[],v=views[0],p=playback96,point=o=>o.getWorldPosition(o.position.clone());
 let last;
 for(const [name,tick,resume] of ids){
  const before=last;
  if(!resume&&last!==name){
   const el=document.querySelector('[data-clip="'+name+'"]');
   if(!el||el.disabled)throw Error('Missing '+name);
   el.click();
  }
  last=name;
  for(let i=0;i<180;i++){
   now820+=1000/30;p.pump(now820);p.render();updatePlayback();
   const key=v.clip.name,local=Math.round(v.mixer.existingAction(v.clip).time*30);
   const pending=before&&(key===before||key===before+'_short');
   if((key!==name&&key!==name+'_short'&&!pending)||v.exchange805)continue;
   const obj=v.studioProp,mix=v.sequenceMix;
   const r={name:key,local,delay:i,span:mix?.span,from:mix?.old.getClip().name,prop:obj?.name,
    body:body103.stats.body,done:Object.values(live415).map(x=>x.done),hip:v.bones.get('Hips').position.toArray(),
    origin:obj?.position.toArray(),rot:obj?.quaternion.toArray()};
   if(v!==views[0]||!renderer.info.render.triangles)throw Error('Lost actor');
   r.arm=Object.fromEntries([...v.bones].filter(([k])=>/(Arm|Hand|Shoulder|Foot|Leg|Chest|Spine|Neck|Head|Proximal|Distal|Intermediate)$/.test(k)).map(([k,b])=>[k,b.quaternion.toArray()]));
   if(full)r.bones=Object.fromEntries([...v.bones].map(([k,b])=>[k,b.quaternion.toArray()]));
   for(const side of ['Left','Right']){
    const [a,b,c]=['UpperArm','LowerArm','Hand'].map(k=>v.bones.get(side+k));
    const A=point(a),E=point(b),H=point(c),D=H.clone().sub(E),q=c.getWorldQuaternion(c.quaternion.clone());
    r[side]={wrist:D.angleTo(H.clone().set(0,1,0).applyQuaternion(q))*180/Math.PI,
     elbow:D.angleTo(E.clone().sub(A))*180/Math.PI,h:H.toArray(),e:E.toArray(),a:A.toArray(),
     q:q.toArray(),g:obj?.worldToLocal(H.clone()).toArray(),local:c.quaternion.toArray()};
   }
   rows.push(r);if(!pending&&local>=tick)break;
  }
  if(!rows.length||![name,name+'_short'].includes(rows.at(-1).name)||rows.at(-1).local!==tick)throw Error('Failed '+name+' at '+v.clip.name+' '+rows.at(-1)?.local);
 }
 return rows;
}
async function probe({ev,send,out,save}){
 const stems=await ev("(()=>{playback96.stop();cancelAnimationFrame(frame);window.now820=performance.now();return [...new Set(Object.values(armed803.menu).filter(x=>x.mode==='block').map(r=>r.stem))]})()");
 assert.equal(stems.length,40);
 const menu=await ev("(()=>{const keys=id=>[...document.querySelectorAll(id+' [data-clip],'+id+' [data-combo-clip]')].filter(b=>!b.disabled).map(b=>b.dataset.clip||b.dataset.comboClip);const a=keys('#roomPanel0'),b=keys('#roomPanel2');return {stems:"+JSON.stringify(stems)+",actions:a.length,combos:b.length,missing:a.filter(n=>!b.includes(n)),routes:Object.keys(playback96.routes815).length}})()");
 save('menu',menu);assert(!menu.missing.length&&menu.routes===668);
 const metrics={};
 for(const stem of process.env.STEMS820?.split(',')||stems){
  const seq=mode==='interrupt'?[['walk',15],['guard',4],['run',5],['block',5],['walk',15]]:
   mode==='grid'?['walk','run','sneak'].flatMap(m=>[[m,15],['guard',16],[m,15],['block',16],[m,15],['parry',15],[m,15]]):
   ['quick','shots'].includes(mode)?[['walk',15],['block',16],['run',15]]:
   [['walk',15],['guard',16],['walk',14],['run',17],['block',16],['run',14],['sneak',15],['parry',15],['sneak',14]];
  const ids=seq.map(([k,t])=>[(['guard','block','parry'].includes(k)?'chr_def_':'chr_adv_')+stem+'_'+k,t]);
  const step=plan=>ev('('+advance.toString()+')('+JSON.stringify(plan)+','+(mode==='full'||mode==='grid'||stem==='sword_2h')+')');
  const rows=[];
  if(mode==='shots'){
   for(const [idx,[id,last]] of ids.entries()){
    for(const tick of idx?[4,7,10,last]:[last]){
     rows.push(...await step([[id,tick,idx>0&&tick>4]]));
     const jpg=await send('Page.captureScreenshot',{format:'jpeg',quality:92});
     fs.writeFileSync(path.join(out,id+'-'+tick+'.jpg'),Buffer.from(jpg.data,'base64'),{flag:'wx'});
    }
   }
  }else rows.push(...await step(ids));
  if(mode==="grid")assert(rows.length>=20*16+1);
  save(stem,rows);
  for(const [i,r] of rows.entries())assert(r.done.length===3&&r.done.every((n,j)=>n-rows[0].done[j]===i)&&r.body===rows[0].body+i);
  metrics[stem]=['Left','Right'].map(d=>Math.max(...rows.slice(rows.findIndex(r=>r.local===15)).map(r=>r[d].wrist)));
  save('metrics',metrics);console.log(stem,rows.length,metrics[stem].map(Math.round));
 }
}
process.argv[3]='';
new Function('require','__dirname','probe',script)(require,__dirname,probe);
