// Read the pinned 828C animation channels in the mounted C150 lab, before clothing and FX.
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const withTab=require('./cdp.cjs');
const base='http://127.0.0.1:19829/', out=path.resolve('.local/sparring-0101');
const url=base+'character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_sword_2h_sweep_r';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const write=(name,data)=>fs.writeFileSync(path.join(out,name),data);
function setup(){
 const p=window.playback96,original=views[0],T=THREE,clips=new Map([...asset.actualClips.values()].map(c=>[c.name,c]));
 p.stop();cancelAnimationFrame(frame);
 const names=['Root','Hips','Spine','Chest','UpperChest','Neck','Head'];
 for(const side of ['Left','Right']){
  for(const bone of ['UpperLeg','LowerLeg','Foot','Toes','Shoulder','UpperArm','LowerArm','Hand'])names.push(side+bone);
  for(const digit of ['Thumb','Index','Middle','Ring','Little'])for(const joint of ['Proximal','Intermediate','Distal'])names.push(side+digit+joint);
 }
 const menu=armed803.menu;
 const stems=Object.keys(menu).filter(id=>id.startsWith('chr_adv_')&&id.endsWith('_idle')).map(id=>menu[id].stem);
 const actors=stems.map(stem=>{
  const named=x=>'chr_'+x;
  const attacks=Object.entries(menu).filter(([id,m])=>m.stem===stem&&id.startsWith('chr_atk_')&&!m.baseClip);
  const choose=(...ids)=>ids.map(k=>named('atk_'+k)).find(k=>attacks.some(([a])=>a===k));
  const attack=choose(stem,stem+'_sweep_r',stem+'_front',stem+'_sweep','dual_cross','unarmed_fist_front');
  const follow=choose(stem+'_dash','dash','dash_r','unarmed_fist_dash');
  const ids={idle:named('adv_'+stem+'_idle'),attack,follow,guard:named('def_'+stem+'_guard'),block:named('def_'+stem+'_block'),parry:named('def_'+stem+'_parry'),evade:named('adv_'+stem+'_roll_backward'),hit:named('hit_'+stem+'_front'),run:named('adv_'+stem+'_run')};
  for(const [role,id] of Object.entries(ids))if(!clips.has(id)||menu[id]?.stem!==stem)throw Error(stem+' '+role+' '+id+' '+attacks.map(x=>x[0]));
  return {stem,label:menu[ids.idle].label.split('・')[0],ids};
 });
 const skin=[...original.skeletons.values()][0];
 const parents=names.map(n=>{
  let o=original.bones.get(n).parent;while(o&&!names.includes(o.name))o=o.parent;
  return o?names.indexOf(o.name):-1;
 });
 const geos={};
 const vec=new T.Vector3(),rot=new T.Quaternion(),scale=new T.Vector3();
 function b64(view){
  const u=new Uint8Array(view.buffer,view.byteOffset,view.byteLength);let s='';
  for(let i=0;i<u.length;i+=16384)s+=String.fromCharCode(...u.subarray(i,i+16384));
  return btoa(s);
 }
 const geo=o=>{
  const g=o.geometry,attr=g.getAttribute('position');
  const key=o.name+'-'+attr.count+'-'+(g.index?.count||0)+'-'+attr.getX(0).toFixed(4);
  if(!geos[key])geos[key]={vertices:b64(attr.array),color:g.attributes.color?b64(g.attributes.color.array):null,index:g.index?b64(Uint32Array.from(g.index.array)):null,line:!!o.isLine};
  return key;
 };
 function take(id){
  const clip=clips.get(id),plan=p.plan828(clip);
  const clone=new T.Group(),map=new Map([[original.clone,clone]]),bones=new Map();
  function copy(o){
   if(map.has(o))return map.get(o);
   const n=o.isBone?new T.Bone():new T.Group();
   n.name=o.name;n.position.copy(o.position);n.quaternion.copy(o.quaternion);n.scale.copy(o.scale);
   map.set(o,n);copy(o.parent).add(n);return n;
  }
  for(const [key,o] of original.bones)bones.set(key,copy(o));
  const mixer=new T.AnimationMixer(clone),action=mixer.clipAction(clip).setLoop(T.LoopOnce,1).play();
  action.clampWhenFinished=true;
  const skeletons=new Map([[0,{bones:skin.bones.map(o=>map.get(o)),boneInverses:skin.boneInverses}]]);
  const v={scene:new T.Scene(),clip,clone,bones,mixer,skeletons,meshes:[]};
  v.scene.add(clone);window.armPair814(v,action);
  const joints=names.map(k=>bones.get(k)),frames=plan.ticks+1,poses=[],props=[];
  let items;
  for(let i=0;i<frames;i++){
   const time=Math.min(i/30,clip.duration-1e-6);
   action.enabled=true;action.paused=false;mixer.setTime(time);clone.updateMatrixWorld(true);
   armed803.place828(v,time);v.scene.updateMatrixWorld(true);
   if(!items){
    items=[];
    v.scene.traverse(o=>{if(o.geometry&&(o.userData.prop431||o===v.studioProp||o.parent===clone||o.parent.isBone)&&o.geometry.attributes.position)items.push(o)});
    for(const m of items)props.push({key:geo(m),name:m.name,main:m===v.studioProp});
   }
   for(const o of [...joints,...items]){
    o.matrixWorld.decompose(vec,rot,scale);
    poses.push(vec.x,vec.y,vec.z,rot.x,rot.y,rot.z,rot.w);
    if(!o.isBone)poses.push(o.visible?scale.x:0);
   }
  }
  if(!poses.every(Number.isFinite))throw Error('Non-finite '+id);
  for(const o of items){o.geometry.dispose();o.material.dispose()}
  return {id,label:menu[id]?.label??id,frames,props,poses:b64(Float32Array.from(poses))};
 }
 window.bank={take,menu,has:id=>clips.has(id),get:(i)=>Object.fromEntries(Object.entries(actors[i].ids).map(([role,id])=>[role,take(id)])),geos};
 return {names,parents,actors,hz:30,source:{player:document.title,clips:clips.size,bones:original.bones.size,role:asset.model.userData.rainProfile}};
}
async function run(){
 const pins={};
 for(const [route,filename] of [['studio.js','.local/ag03lab/studio.js'],['room.js','Art/_incoming/astraArt18/fitting/lab-c150-ag03/room.js'],['amemori_sumiha-astra_fit.glb','.local/ag03lab/actor.glb']]){
  const response=await fetch(base+route);assert.equal(response.status,200);
  const h=crypto.createHash('sha256');for await(const chunk of response.body)h.update(chunk);
  pins[route]=h.digest('hex');let data=fs.readFileSync(filename);
  if(route==='room.js')data=data.toString().replaceAll('\r\n','\n').replaceAll('motion39','motion40b').replaceAll('第 39 輪','第 40b 輪').replace('references(k)},39)','references(k)},"40b")');
  assert.equal(pins[route],sha(data));
  console.log(route,pins[route]);
 }
 assert.equal(pins['amemori_sumiha-astra_fit.glb'],'58babec63b3e23bfd2985bbb4a5b350e76da81fdae2fab02da1fcc7650cd687a');
 await withTab(url,async({ev,wait})=>{
  await wait("['ready','paused'].includes(window.boot810?.phase)&&views[0]?.bones.size===276&&!!views[0].bendBands");
  const info=await ev('('+setup.toString()+')()');
  info.pins=pins;
  assert.equal(new Set(info.actors.map(a=>a.stem)).size,40);
  console.log('Source',info.source);
  for(const [i,a] of info.actors.entries()){
   if(process.argv.includes('--sample')&&![0,8,15,26,39].includes(i))continue;
   const group=await ev('bank.get('+i+')');
   const rows=Object.values(group);
   for(const x of rows){
    const stride=info.names.length*7+x.props.length*8;
    assert.equal(Buffer.from(x.poses,'base64').length,x.frames*stride*4,x.id);
   }
   const b=zlib.gzipSync(JSON.stringify(group));a.digest=sha(b);
   write(a.stem+'.json.gz',b);
   console.log(i+1,'/40',a.stem,rows.map(x=>x.props.length).join(''),group.attack.props.map(p=>p.name).join(','),b.length);
  }
  const props=await ev('bank.geos');write('props.json.gz',zlib.gzipSync(JSON.stringify(props)));
  write('index.json',JSON.stringify(info,null,1));console.log('Done',Object.keys(props).length,'geometries');
 });
}
if(require.main===module)run().catch(e=>{console.error(e);process.exitCode=1});
module.exports={setup,url,base};


