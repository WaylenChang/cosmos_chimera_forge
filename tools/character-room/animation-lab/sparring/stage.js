'use strict';
const $=id=>document.getElementById(id),T=THREE;
const scene=new T.Scene(),lens=new T.PerspectiveCamera(32,1,.025,150),flat=new T.OrthographicCamera(-1,1,1,-1,.01,100);
const renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(Math.min(1.6,devicePixelRatio));
renderer.outputEncoding=T.sRGBEncoding;
$('view').append(renderer.domElement);
const state=window.stage={mode:'duel',ready:false,playing:false,actors:[],banks:{},time:0,total:1,serial:0};
const film=$('film'),v3=(...a)=>new T.Vector3(...a);
const studio=new T.Group();scene.add(studio);
const hemi=new T.HemisphereLight(0xe0f3ff,0xb1bbc9,.78);scene.add(hemi);
for(const [pos,col,power] of [[[3,6,4],0xffefe0,.93],[[-3,3,-3],0x85c7ff,.94],[[0,1,5],0xd9eeff,.24]]){
 const l=new T.DirectionalLight(col,power);l.position.set(...pos);scene.add(l);
}
const grid=new T.GridHelper(34,68,0x516773,0x526676);
grid.material.transparent=true;grid.material.opacity=.28;studio.add(grid);
scene.fog=new T.FogExp2(0x14202b,.064);
const shadow=document.createElement('canvas');shadow.width=shadow.height=128;
const ctx=shadow.getContext('2d'),grad=ctx.createRadialGradient(64,64,0,64,64,64);
grad.addColorStop(0,'rgba(0,4,8,.85)');grad.addColorStop(.5,'rgba(0,5,9,.48)');grad.addColorStop(1,'rgba(0,4,9,0)');
ctx.fillStyle=grad;ctx.fillRect(0,0,128,128);
const shadeMap=new T.CanvasTexture(shadow);
function marker(r,color){
 const m=new T.Mesh(new T.SphereGeometry(r,16,10),new T.MeshBasicMaterial({color}));
 scene.add(m);return m;
}
const bead=marker(.036,0xffde91),hit=marker(.055,0xffac49);
const arcLine=new T.Line(new T.BufferGeometry().setFromPoints(Array.from({length:56},()=>v3())),new T.LineBasicMaterial({color:0x9fffee,transparent:true,opacity:.66}));
arcLine.frustumCulled=false;scene.add(arcLine);
const each=(obj,fn)=>obj.traverse(o=>{if(o.isMesh)fn(o)});
function release(actor){
 scene.remove(actor.root,actor.skeleton,...actor.shadows);
 actor.mixer.stopAllAction();actor.mixer.uncacheRoot(actor.root);
 each(actor.root,o=>{o.geometry.dispose();o.material.dispose();o.skeleton?.dispose?.()});
 for(const o of [actor.skeleton,...actor.shadows]){o.geometry.dispose();o.material.dispose()}
}
async function actor(row,version,side){
 const url='/'+version+'/'+row.stem+'.glb',asset=await new T.GLTFLoader().loadAsync(url);
 const root=asset.scene,mixer=new T.AnimationMixer(root),actions={};
 each(root,o=>{
  o.frustumCulled=false;
  if(!o.geometry.attributes.normal)o.geometry.computeVertexNormals();
  if(o.isSkinnedMesh&&side){
   const col=o.geometry.attributes.color;
   for(let i=0;i<col.count;i++){
    if(col.getY(i)>col.getX(i)+.28)col.setXYZ(i,1,.31,.085);
    else if(col.getX(i)>.5)col.setXYZ(i,.83,.70,.59);
   }
   col.needsUpdate=true;
  }
 });
 for(const clip of asset.animations){
  const ac=mixer.clipAction(clip);
  ac.setLoop(T.LoopOnce,1);ac.clampWhenFinished=true;ac.paused=true;ac.play();ac.enabled=false;
  actions[clip.name]=ac;
 }
 const skeleton=new T.SkeletonHelper(root);
 skeleton.material.depthTest=false;skeleton.renderOrder=8;skeleton.material.transparent=true;
 const shadows=['LeftFoot','RightFoot','Hips'].map((key,i)=>{
  const m=new T.Mesh(new T.PlaneGeometry(i<2?.48:1.2,i<2?.36:.82),new T.MeshBasicMaterial({map:shadeMap,transparent:true,depthWrite:false}));
  m.rotation.x=-Math.PI/2;m.anchor=root.getObjectByName(key);return m;
 });
 function draw(p){
  root.position.x=p.x;
  for(const [key,ac] of Object.entries(actions)){
   const active=key===p.role;
   ac.enabled=active||(key===p.idle&&p.w<1);
   if(!ac.enabled)continue;
   ac.time=active?Math.min(ac.getClip().duration,p.t):0;
   ac.setEffectiveWeight(active?p.w:1-p.w);
  }
  mixer.update(0);root.updateMatrixWorld(true);
  skeleton.visible=$('bones').classList.contains('on');
  shadows.forEach((m,i)=>{
   m.anchor.getWorldPosition(m.position);
   m.material.opacity=i<2?clip01(1.4-4*m.position.y):.6;
   m.position.y=.003;
  });
 }
 return {root,row,actions,skeleton,mixer,shadows,draw,url};
}
function setOptions(id,pairs,selected){
 const s=$(id);s.replaceChildren(...pairs.map(([key,title])=>new Option(title,key)));
 if(pairs.some(x=>x[0]===selected))s.value=selected;
}
function warn(text){$('alert').hidden=!text;$('alert').textContent=text||''}
function fail(err){state.ready=false;play(false);warn(String(err));console.error(err)}
function play(on){
 state.playing=on;$('play').textContent=on?'Ⅱ':'▶';
 if(!on)film.pause();
 else if(state.mode==='video'&&state.ready){film.playbackRate=parseFloat($('rate').value);film.play().catch(()=>{})}
}
let yaw=0,pitch=.16,zoom=1;
function home(){yaw=state.mode==='duel'?-.13:state.mode==='video'?0:.45;pitch=state.mode==='video'?0:.145;zoom=1;render()}
function size(){
 const w=$('view').clientWidth,h=$('view').clientHeight;
 renderer.setSize(w,h);lens.aspect=w/h;lens.updateProjectionMatrix();render();
}
new ResizeObserver(size).observe($('view'));
function camera(x,y,z,span){
 const ar=lens.aspect,ortho=state.mode==='video',cam=ortho?flat:lens;
 const h=ortho?(state.actors[0].row.height*Math.max(1,state.actors[0].row.aspect/ar)||2.08):Math.max(state.mode==='duel'?2.78:2.6,span/ar);
 const dist=ortho?8:h*zoom/(2*Math.tan(16*Math.PI/180));
 if(ortho){
  flat.top=h*zoom/2;flat.bottom=-flat.top;flat.right=flat.top*ar;flat.left=-flat.right;flat.updateProjectionMatrix();
 }
 cam.position.set(x+dist*Math.sin(yaw)*Math.cos(pitch),y+dist*Math.sin(pitch),z+dist*Math.cos(yaw)*Math.cos(pitch));
 cam.lookAt(x,y,z);return cam;
}
function render(){
 if(!state.ready)return;
 const t=state.time,[a,b]=state.actors;
 let cam;
 arcLine.visible=hit.visible=bead.visible=false;
 if(state.mode==='duel'){
  const sim=state.sim,f=sim.tick(t),L=f.left,R=f.right;
  a.draw(L);b.draw(R);
  const d=Math.abs(R.root-L.root),mid=(L.root+R.root)/2;
  cam=camera(mid*.8,1.02,0,Math.max(4.28,d+2.88,sim.distance+2.3));
  $('left').textContent='攻  ·  '+a.row.label+'   /   '+terms[L.role];
  $('right').textContent='守  ·  '+b.row.label+'   /   '+terms[R.role];
  $('meter').textContent=d.toFixed(2)+' m   ·   120 Hz';
  $('outcome').textContent=sim.turns.filter(v=>v.wall<=t).map(v=>terms[v.role]+'  '+terms[v.outcome]).join('    /    ');
  for(const v of sim.turns){
   if(v.point&&f.t>=v.time&&f.t<v.time+.075&&v.outcome!=='evade'){
    hit.visible=true;hit.position.fromArray(v.point);
   }
   const p=v.path(f.t);
   if(!p)continue;
   if(v.shot&&(!v.point||f.t<=v.time)){bead.visible=true;bead.position.fromArray(p[0])}
   if($('trace').classList.contains('on')){
    const attr=arcLine.geometry.attributes.position;
    for(let i=55,q=p;i>=0;i--){
     q=v.path(f.t-(55-i)*.006)||q;attr.setXYZ(i,...q[0]);
    }
    arcLine.visible=true;attr.needsUpdate=true;
   }
  }
 }else{
  const role=$('take').value,c=a.row.clips[role];
  a.draw({role:state.mode==='library'&&$('ver').value==='B'&&c.refined?c.refined:role,t,w:1,x:0});
  const p=a.root.getObjectByName('Hips').getWorldPosition(v3());
  const video=state.mode==='video';
  cam=video?camera(...a.row.center,3):camera(p.x,Math.max(.8,p.y+.09),p.z,3.66);
  $('left').textContent=video?'原片  /  '+a.row.label:c.label;
  $('right').textContent=video?c.label:'';
  $('meter').textContent=c.source+'   ·   '+c.frames+' keys';
  $('outcome').textContent='';
  if(video&&(!state.playing||film.paused)&&film.readyState>=1&&!film.seeking&&Math.abs(film.currentTime-(t+(a.row.start||0)))>.014)film.currentTime=t+(a.row.start||0);
 }
 renderer.render(scene,cam);
 $('clock').textContent=t.toFixed(2)+' / '+state.total.toFixed(2)+' s';
 $('slider').value=t;
}
function seek(t){state.time=Math.min(state.total,Math.max(0,t));render()}
Object.assign(state,{render,seek,play,renderer});
let inputs=[];
function configure(reuse=false){
 if(!reuse)inputs=[];
 const duel=state.mode==='duel',[a,b]=state.actors;
 if(duel){
  const manual=$('policy').value==='manual';
  $('manual').hidden=!manual;$('when').hidden=manual;$('boxing').hidden=a.row.stem!=='unarmed';
  state.sim=plan(a.row,b.row,$('policy').value,+$('gap').value,+$('offset').value,$('punch').value==='cc0',inputs);
  state.total=state.sim.duration;
  $('note').textContent='起始 '+state.sim.distance.toFixed(2)+' m　·　'+(state.sim.turns[0].shot?'彈道估算':'武器工作端取樣')+(manual?'　·　J 格擋　K 彈反　L 閃避':'　·　軀幹膠囊判定');
 }else{
  $('manual').hidden=$('boxing').hidden=true;
  const c=a.row.clips[$('take').value];state.total=c.duration;
  const video=state.mode==='video',support=state.mode==='library'&&$('ver').value==='B'&&c.refined;
  $('note').textContent=video?(a.row.note+'　·　投影誤差 '+c.score.mean.toFixed(2)+'% 身高'):support?c.id+'　·　B 鞋底支撐修正':c.note||a.row.note||c.id;
  if(state.mode==='library')$('revision').hidden=!c.refined;
 }
 $('slider').max=state.total;
 $('ruler').replaceChildren(...(duel?state.sim.flags.map(f=>{
  const el=document.createElement('button');el.textContent=f.name;el.style.left=100*f.t/state.total+'%';
  el.onclick=()=>{play(false);seek(f.t)};return el;
 }):[]));
 state.ready=true;seek(0);
}
async function load(mode=state.mode,reset=false){
 const seq=++state.serial;
 state.ready=false;state.mode=mode;film.pause();
 const duel=mode==='duel',video=mode==='video',combat=duel||mode==='single';
 $('floor').classList.remove('overlay');$('overlay').classList.remove('on');$('overlay').hidden=!video;
 const version=combat?$('ver').value:mode,rows=state.banks[version].rows;
 for(const button of $('modes').children)button.classList.toggle('on',button.dataset.mode===mode);
 for(const id of ['opponent','tactic','swap','space','when','trace'])$(id).hidden=!duel;
 $('revision').hidden=!combat;$('pick').hidden=duel;film.hidden=!video;studio.visible=!video;
 $('who').firstChild.nodeValue=duel?'攻方':video?'影片':combat?'配置':'類別';
 const pairs=rows.map(r=>[r.stem,r.label]);
 setOptions('one',pairs,$('one').value);
 if(duel)setOptions('two',pairs,$('two').value||'sword_shield_guard');
 const row=rows.find(r=>r.stem===$('one').value);
 if(!duel)setOptions('take',Object.entries(row.clips).map(([id,c])=>[id,c.label]),video?(row.best||'A'):$('take').value);
 if(video){film.src='/film/'+row.key+'.mp4';film.onloadeddata=()=>{if(seq===state.serial)render()}}
 const acts=await Promise.all([actor(row,version,0),...(duel?[actor(rows.find(r=>r.stem===$('two').value),version,1)]:[])]);
 if(seq!==state.serial){acts.forEach(release);return}
 state.actors.forEach(release);state.actors=acts;
 acts.forEach((a,i)=>{
  scene.add(a.root,a.skeleton,...a.shadows);
  a.root.rotation.y=duel?(i?-1:1)*Math.PI/2:0;
 });
 $('download').href=acts[0].url;
 if(reset)home();
 size();warn('');configure();if(video&&state.playing)play(true);
}
state.load=load;state.configure=configure;
for(const el of $('modes').children)el.onclick=()=>load(el.dataset.mode,true).catch(fail);
for(const id of ['one','two'])$(id).onchange=()=>load().catch(fail);
$('ver').onchange=async()=>{
 const t=state.time;
 try{if(state.mode==='library')configure();else await load();seek(t)}catch(e){fail(e)}
};
for(const id of ['take','gap','policy','offset','punch'])$(id).onchange=()=>{if(state.ready){const t=state.time;configure();if(state.mode==='video'){film.currentTime=t;seek(t)}}};
$('swap').onclick=()=>{
 const key=$('one').value;$('one').value=$('two').value;$('two').value=key;load().catch(fail);
};
for(const id of ['bones','loop','trace'])$(id).onclick=()=>{$(id).classList.toggle('on');render()};
$('slider').oninput=()=>{play(false);seek(+$('slider').value)};
$('play').onclick=()=>{if(state.time>=state.total)seek(0);play(!state.playing)};
$('next').onclick=()=>{play(false);seek(state.time+1/30)};
$('prev').onclick=()=>{play(false);seek(state.time-1/30)};
$('reset').onclick=()=>{if(state.mode==='video')film.currentTime=0;if(state.mode==='duel')configure();else seek(0)};$('home').onclick=home;
document.addEventListener('keydown',e=>{
 if(e.target.matches('select,input'))return;
 const role={KeyJ:'block',KeyK:'parry',KeyL:'evade'}[e.code];
 if(role&&!e.repeat)defend(role);
 const id={KeyV:'overlay',Space:'play',ArrowLeft:'prev',ArrowRight:'next',Home:'reset',KeyB:'bones'}[e.code];
 if(id){e.preventDefault();$(id).click()}
});
$('overlay').onclick=()=>{
 if(state.mode!=='video')return;
 $('overlay').classList.toggle('on');$('floor').classList.toggle('overlay');home();size();
};
const canvas=renderer.domElement;
canvas.onpointerdown=e=>canvas.setPointerCapture(e.pointerId);
canvas.onpointermove=e=>{if(canvas.hasPointerCapture(e.pointerId)){yaw-=e.movementX*.009;pitch=Math.max(-.12,Math.min(1.45,pitch+e.movementY*.008));render()}};
canvas.ondblclick=home;
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(.38,Math.min(3,zoom*Math.exp(e.deltaY*.001)));render()},{passive:false});
let last=performance.now();
function pump(now){
 const dt=Math.min(.15,(now-last)/1000);last=now;
 if(state.ready&&state.playing){
  if(state.mode==='video'&&film.readyState>1){
   if(film.ended||film.currentTime>=state.total){
    if($('loop').classList.contains('on')){film.currentTime=0;seek(0);play(true)}
    else {play(false);seek(state.total)}
   }else if(!film.paused){seek(film.currentTime)}
   else play(true);
   requestAnimationFrame(pump);return;
  }
  let next=state.time+dt*parseFloat($('rate').value);
  if(next>=state.total){
   if($('loop').classList.contains('on')){next%=state.total;if(! $('manual').hidden)configure()}
   else play(false);
  }
  seek(next);
 }else if(state.mode==='video'&&!film.seeking&&Math.abs(film.currentTime-state.time-(state.actors[0]?.row.start||0))>.025)render();
 requestAnimationFrame(pump);
}
async function start(){
 const list=await Promise.all(['A','B','library','video'].map(async key=>{
  const r=await fetch('/'+key+'/manifest.json');
  if(r.ok){state.banks[key]=await r.json();return key}
 }));
 if(list.includes('B'))setOptions('ver',[['A','A 原型'],['B','B 精修']],'B');
 for(const el of $('modes').children)if(list.includes(el.dataset.mode))el.hidden=false;
 $('report').hidden=!list.includes('video');
 requestAnimationFrame(pump);const mode=location.hash.slice(1);
 await load(list.includes(mode)||mode==='single'?mode:'duel',true);if(mode==='review')$('report').click();else play(true);
}
$('rate').onchange=()=>film.playbackRate=parseFloat($('rate').value);
function defend(role){
 if(!state.ready||state.mode!=='duel'||$('manual').hidden)return;
 const t=state.time,idx=state.sim.turns.findIndex(v=>t<v.wall);
 if(idx<0||inputs[idx])return;
 const now=state.sim.tick(t).t;
 inputs[idx]={role,t:now};configure(true);seek(t);
}
for(const b of $('manual').children)b.onclick=()=>defend(b.dataset.press);
let data;
function showReport(){
 const filter=$('filter').value,q=$('find').value.trim().toLowerCase();
 const rows=data.filter(r=>(r.title+' '+r.key+' '+r.reason).toLowerCase().includes(q)&&
  ({all:true,weak:r.weak,gap:!!r.prompt,use:r.weak&&r.visible[2]-r.visible[1]>=1000})[filter]);
 $('count').textContent=rows.length+' 段符合　／　全部 '+data.length+' 段　·　低於 80% 共 '+data.filter(r=>r.weak).length+' 段';
 $('cards').replaceChildren(...rows.map(r=>{
  const el=document.createElement('details');
  function part(tag,text){
   const n=document.createElement(tag);n.textContent=text;el.append(n);return n;
  }
  const span=v=>v&&v[0]>1?(v[1]/1000).toFixed(2)+'–'+(v[2]/1000).toFixed(2)+' 秒':'無連續區間';
  part('summary',r.title+'　·　'+r.key+'　·　原覆蓋 '+r.coverage+'%');
  part('p',r.reason);
  part('p','2D 清楚區間　'+span(r.visible)+'　／　共 '+r.samples+' 個取樣');
  if(Object.keys(r.runs).length>1)part('p','3D 完整關節最長區間　'+Object.entries(r.runs).map(([name,v])=>name+' '+span(v)).join('　'));
  if(r.prior)part('p',r.prior);
  if(/^https:\/\//.test(r.source)){const a=part('a','參考出處 ↗');a.href=r.source;a.target='_blank';a.rel='noopener noreferrer'}
  if(r.prompt){
   const t=part('textarea',r.prompt);t.readOnly=true;t.setAttribute('aria-label','虛擬動捕演員影片生成提示詞');
   const b=part('button','⧉');b.title='複製提示詞';
   b.onclick=async()=>{t.select();try{await navigator.clipboard.writeText(r.prompt);b.textContent='✓'}catch{b.textContent='Ctrl+C'}};
  }
  return el;
 }));
}
$('report').onclick=async e=>{
 e.preventDefault();play(false);
 data??=await fetch('/review.json').then(r=>r.json());
 showReport();$('results').showModal();
};
$('filter').onchange=showReport;$('find').oninput=showReport;
$('dismiss').onclick=()=>$('results').close();
start().catch(fail);

