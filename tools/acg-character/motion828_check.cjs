// Reuse the 812 live recorder and its existing Chrome process.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const tag=process.argv[2]||'828c',mode=process.argv[3]||'--live';
const source=fs.readFileSync(path.join(__dirname,'motion812_check.cjs'),'utf8')
 .replace('811|812[a-z]?','828[a-f]')
 .replace("home,'motion812',tag","home,'motion828',tag")
 .replace("'adv_sword_2h_walk'","'atk_sword_2h_sweep_r'")
 .replace('rows.push({...q,','rows.push({...q,stage:views[0].phase828?.phase,returning:views[0].repeat828?.w,')
 .replace('  if(preset)await ev',mode==='--live'?'  if(preset)await ev':'  return await probe({ev,save,out,send});\n  if(preset)await ev');
process.argv[3]=process.env.PRESET828||'';
function inventory(){
 const p=playback96;
 const clips=[...asset.actualClips.values()];
 const all=clips.filter(c=>p.plan828(c));
 const names=new Set(all.map(c=>c.name));
 const missing=Object.keys(armed803.menu).filter(k=>!names.has(k));
 const buttons=kind=>[...document.querySelectorAll('[data-'+kind+']:enabled')].map(b=>b.getAttribute('data-'+kind)).filter(n=>names.has(n)).sort();
 $('roomTab2').click();
 const combo=buttons('combo-clip');
 $('roomTab0').click();
 return {missing,combo,actions:buttons('clip').concat(document.querySelector('[data-action="motion-roll"]:enabled')?[asset.clips.roll.name]:[]).sort(),plans:Object.fromEntries(all.map(c=>[c.name,p.plan828(c)])),clip:views[0].clip.name,
  track:views[0].clip.tracks.slice(0,3).map(o=>o.name),state:views[0].phase828};
}
function check(id,queue=false){
 const p=playback96;
 p.stop();cancelAnimationFrame(frame);
 if(queue){
  $('roomTab2').click();$('comboClear').click();
  const append=document.querySelector('[data-combo-clip="'+id+'"]');
  if(!append||append.disabled)throw Error('Missing combo '+id);
  append.click();append.click();$('comboPlay').click();
 }else{
  $('roomTab0').click();
  const b=document.querySelector('[data-clip="'+id+'"]');
  if(!b||b.disabled)throw Error('Missing '+id);
  b.click();
 }
 id=armed803.resolve(id);
 const v=views[0],rows=[],images=[],workers=Object.values(live415);
 const local=o=>v.clone.worldToLocal(o.getWorldPosition(new THREE.Vector3())).toArray();
 let now=performance.now(),done,prev=-1,wrap=0;
 for(let i=0;i<490;i++){
  p.pump(now);p.render();updatePlayback();now+=1000/30;
  if(views[0]!==v||!renderer.info.render.triangles)throw Error('Lost view');
  done??=workers.map(w=>w.done);
  if(workers.some((w,j)=>w.errors||w.done!==done[j]+i))throw Error('Worker step '+i);
  if(v.clip.name!==id||v.sequenceMix||v.exchange805||!v.phase828||v.phase828.clip!==v.clip)continue;
  const phase=Math.round(v.phase828.phase);
  if(phase<prev)wrap++;
  prev=phase;
  const {ticks,tail}=p.plan828(v.clip),prop=v.studioProp;
  const bones=['Hips','RightHand','LeftHand','RightFoot','LeftFoot'].map(n=>local(v.bones.get(n)));
  rows.push({i,name:id,phase,wrap,t:clock,w:v.repeat828?.w,body:bones,prop:prop&&local(prop),
    rot:prop&&v.clone.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(prop.getWorldQuaternion(new THREE.Quaternion())).toArray(),channels:v.repeat828?.pair.channels.length});
  if(!queue&&((!wrap&&[ticks-1,ticks+Math.floor(tail/2),ticks+tail-1].includes(phase))||(wrap===1&&phase===0))){
   images.push([phase,renderer.domElement.toDataURL('image/jpeg',.87).split(',')[1]]);
  }
  if(wrap===2&&phase===2)return {rows,images};
 }
 throw Error('Wrap failed '+id+' '+v.clip.name+' '+prev+' '+clock+' '+wrap);
}
function transport(){
 const p=playback96,v=views[0];
 p.stop();cancelAnimationFrame(frame);
 let now=performance.now();
 function step(n=1){
  for(let i=0;i<n;i++){p.pump(now);p.render();updatePlayback();now+=1000/30}
  return Math.round(v.phase828.phase);
 }
 $('again').click();step();
 const seek=$('seekTime');
 seek.value=900;seek.oninput();
 const middle=step(),weight=v.repeat828?.w;
 $('nextFrame').click();const next=step();
 $('previousFrame').click();const back=step();
 $('again').click();const replay=step();
 $('loop').click();const held=step(90),paused=window.freeze;
 $('loop').click();$('again').click();step();
 $('faster').click();const faster=$('playRate').value;
 $('slower').click();const rate=$('playRate').value;
 return {middle,weight,next,back,replay,held,paused,faster,rate,wrap:step(83)};
}
async function probe({ev,save,out}){
 const catalog=await ev('('+inventory.toString()+')()');
 save('catalog',catalog);
 console.log('Coverage',Object.keys(catalog.plans).length,catalog.missing,catalog.actions.length,catalog.combo.length,catalog.track,catalog.state?.phase);
 assert.equal(catalog.missing.length,0);
 assert.deepEqual(catalog.actions,catalog.combo);
 if(mode==='--seams')return require('./motion828_seams.cjs')({ev,save,tag});
 if(mode==='--transport'){
  const t=await ev('('+transport.toString()+')()');
  save('transport',t);console.log(t);
  assert(t.paused&&t.held>=63&&t.held<=64&&t.weight>0&&t.next===t.middle+1&&t.back===t.middle&&t.replay<=1&&t.wrap<=4&&t.rate==='1');
  return;
 }
 const ids=process.argv.slice(4);
 for(const id of ids){
  const queue=mode==='--combo';
  const {rows,images}=await ev('('+check.toString()+')("'+id+'",'+queue+')');
  save(id,rows);
  const {ticks,tail}=catalog.plans[rows[0].name];
  const at=rows.filter(r=>!r.phase);
  console.log(id,rows.length,ticks,tail,at.map(r=>r.i),rows.find(r=>r.channels)?.channels);
  for(const [phase,data] of images)fs.writeFileSync(path.join(out,id+'-'+phase+'.jpg'),Buffer.from(data,'base64'));
  assert.equal(at.at(-1).i-at.at(-2).i,ticks+tail);
  assert(rows.every(r=>r.body.flat().every(Number.isFinite)));
  assert(rows.every((r,i)=>!i||r.phase===(rows[i-1].phase+1)%(ticks+tail)));
 }
}
new Function('require','__dirname','probe',source)(require,__dirname,probe);
