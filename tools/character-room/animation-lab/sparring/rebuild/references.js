'use strict';
// Only the comparison room owns this state. Do not migrate marks across origins.
function comparisonSources(host){
 const {el,three:T,room,stop,redraw,clock,view,seek}=host;
 const film=el('refVideo'),canvas=el('refSkeleton'),panel=el('refPanel'),mode=el('refMode'),pick=el('refSelect');
 const state={catalog:null,token:0,mode:'movie',entry:null,action:null,clip:null,ready:false,rig:null};
 const storage='cosmos.comparison.reference.v1/';
 const read=k=>{try{return JSON.parse(localStorage.getItem(storage+k))}catch{return null}};
 const write=(k,v)=>{try{localStorage.setItem(storage+k,JSON.stringify(v))}catch{}};
 function status(s){el('refWait').textContent=s;el('refWait').hidden=!s}
 const clamp=(v,lo=0,hi=1)=>Math.max(lo,Math.min(v,hi));
 function display(t){return t.toFixed(2)}
 const primary={
  great:['refn58 m56_0 nio38','refn59 nio37 m56_12','m56_2','m56_2','m56_10','m58_1'],
  hammer:['m60_8 m60_5','m60_7 m60_4','','','','zk5'],
  axe:['nio23 nio39','m65_10'],spear:['m63_8 nio17','refn53 m63_9','m63_0','m63_0','m63_10'],
  staff:['takeSweep takeFrost soloFan','refn118 soloStaff','takeGuard','takeGuard'],
  banner:['e31','e34'],scythe:['refn65 e36','e36'],chain:['refn72 nio25 nio26','refn72 nio25'],
  dual:['refn44 m59_9','nio7 m59_3','','','','m59_4'],
  shield:['m58_13 m58_10','m58_7 e27','e28','e28','m58_3 zb1','m58_1'],
  hatchet:['m65_5','m65_10','e28','e28','zb1','m58_1'],
  sword:['m58_10 nio33','refn39','e28','e28','m58_3','m58_1'],
  knife:['e0','m58_4'],pistol:['soloSide refn141','soloSide'],revolver:['soloHip','soloHip'],
  pistols:['soloSide refn141','m69_7 soloSide'],boom:['takeBoom takeCatch','takeBoom takeCatch'],
  lmg:['m70_1','m69_9'],smg:['soloSmg refn144','m69_9 soloSmg'],
  shotgun:['soloBlast takeTrap takePort','takeTrap takePort'],
  scatter:['takeTrap takePort soloShot','takeTrap takePort'],fist:['e23','e23 nio30'],
  sniper:['m70_10'],marksman:['m70_10'],rifle:['m69_7'],rocket:['m64_7 m70_11'],
  mortar:['m70_11'],grenade:['m70_11'],burst:['m69_12'],
  sling:['e30 e12'],blow:[],harpoon:['e22 e11']
 };
 const roleIndex=['attack','follow','guard','block','parry','evade'];
 const used=new Set(['refn72','takeBoom','takeCatch','takeTrap','soloArc']);
 function candidates(row,role){
  const id=row.clips[role].id,f=row.family,slot=roleIndex.indexOf(role),films=state.catalog.films;
  const weapon=({dual:'雙持近戰',scythe:'大鐮',chain:'鎖鐮（右鐮、左鏈）',boom:'回力鏢',blow:'吹箭',sling:'投石索',harpoon:'魚叉',rocket:'火箭筒'})[f]||row.label;
  const defaults=motionReferences({id,weapon});
  const opts=new Map();
  function add(keys,type){
   for(const key of (keys||'').split(' ')){
    const rec=films[key];
    if(!rec||opts.has(key))continue;
    opts.set(key,used.has(key)&&slot<2&&(['chain','boom','shotgun','scatter'].includes(f)||row.stem==='bow_arc')?'精修參考':
        rec.action===id?'動作對應':rec.action===id.replace(/_[lr]$/,'')?'同招參考':type);
   }
  }
  const preferred=f==='bow'?({bow_line:['soloBow refn135','m68_11 soloBow'],bow_cone:['dd11 m68_4','m68_11 dd11'],bow_arc:['soloArc refn136','soloArc m68_7']})[row.stem]:primary[f];
  add(row.clips[role].videoCue?.[0],'動作節奏');
  add(preferred?.[slot],'相近動作');
  for(const [key,r] of Object.entries(films))if(r.action===id)add(key,'動作對應');
  if(slot===1)add(preferred?.[0],'出手參考');
  if(slot>=2)add(['','','e28 m63_0 m56_2','m56_2 e28 m63_0','zb1 night1 e37','m58_1 m59_4 e39'][slot],'通用參考');
  for(const [key,desc] of defaults.refs)add(key,'相近動作');
  for(const {code,title} of defaults.extra){
   const key=Object.keys(films).find(k=>films[k].code===code);
   if(key){films[key].title=title;add(key,'延伸素材')}
  }
  return opts;
 }
 const memo=new Map();
 function choices(){
  const row=room.views[1].row,id=state.action=row.clips[room.role].id;
  const opts=state.opts=candidates(row,room.role),all=state.catalog.films;
  const preferred=read('choice/'+id);
  pick.replaceChildren();
  function group(label,entries){
   const section=document.createElement('optgroup');section.label=label;
   for(const k of entries)section.append(new Option(all[k].title+' · '+k,k));
   pick.append(section);
  }
  group('這個動作的參考',opts.keys());
  group('其餘館藏 · 手動比較',Object.keys(all).filter(k=>!opts.has(k)));
  const requested=new URLSearchParams(location.search);
  const requestedKey=requested.get('film');
  const initial=state.firstId??=id;
  const key=(id===initial&&all[requestedKey]&&!memo.has(id)?requestedKey:memo.get(id)||preferred);
  if(all[key])pick.value=key;
  memo.set(id,pick.value);
 }
 function cancel(){
  state.token++;state.ready=false;state.detached=false;
  clearTimeout(state.defer);film.onloadedmetadata=film.oncanplay=film.onseeked=film.onerror=null;
  film.pause();
  if(film.hasAttribute('src')){film.removeAttribute('src');film.load()}
  film.hidden=canvas.hidden=true;
  el('refTimer').textContent='—';el('refOrigin').removeAttribute('href');
  el('refScrub').disabled=true;
 }
 function source(){
  cancel();
  state.mode=mode.value;
  const none=state.mode==='none',raw=state.mode==='rig';
  panel.hidden=el('divider').hidden=none;
  if(none)return;
  panel.toggleAttribute('data-raw',raw);
  el('refKind').textContent=raw?(room.projectRevision&&room.role==='attack'?'R2 素材骨架':'原始骨架'):'參考影片';
  el('refTiming').hidden=raw;el('refTiming').textContent='';
  el('refCut').hidden=raw;
  const input=room.views[1]?.c?.motion;
  if(raw&&input){
   state.rig={input};state.ready=true;canvas.hidden=false;
   el('refKind').textContent='裝備解算前 · 動作輸入';
   const pike=input.tracks.find(a=>a.pack==='0 A.D.');
   el('refOrigin').href=pike?.url||'https://github.com/Mesh2Motion/mesh2motion-app';
   el('refType').textContent=pike?'0 A.D. ＋ Mesh2Motion':room.views[1].c.phases?'分段合成':'Mesh2Motion';
   el('refInfo').textContent=input.tracks.map(a=>a.name||a.entry).join(' + ');
   el('refDetails').title=(pike?pike.credit+' · ':'')+'來源已轉至目標骨架，尚未解算握持。青色與金色分別代表左側及右側。';
   status('');return;
  }
  if(!state.catalog){status('素材清單未載入，仍可比較三版動作');return}
  choices();status('載入素材…');
  const id=state.token;
  if(raw){loadRig(id).catch(()=>{if(id===state.token)status('原始動作檔無法載入')});return}
  const k=state.clip=pick.value,r=state.entry=state.catalog.films[k];
  if(!r){status('無本機片段');return}
  pick.title=r.title+' · '+k;
  el('refType').textContent=state.opts.get(k)||'手動對照';
  const desc=[r.game,r.note].filter(Boolean).join(' · ')||'依進度對照，非動捕輸入';
  el('refInfo').textContent=(input?(input.video?.clip===k?'肘腕估算 · 取樣區間外停格，切換進度可看全段。':'對照片 · 未用此片轉骨架。'):'')+desc;
  el('refDetails').title=desc+(input?(k===input.video?.clip?'。只使用可辨認的肘腕片段。':'。節奏對照，未用此片轉骨架。'):room.poles?'。影片只供節奏與姿勢比較。動作基於 828C。':'。影片僅供動作比對。新 A 取自 KayKit 骨架。');
  if(/^https:\/\//.test(r.url))el('refOrigin').href=r.url;
  el('refRange').textContent='—';el('refScale').querySelector('i').hidden=true;
  el('refScrub').value=0;
  // Switching several selectors in one turn must not queue a chain of abandoned downloads.
  state.defer=setTimeout(()=>attach(id,k,r),55);
 }
 function attach(id,k,r){
  const path='/reference/'+encodeURIComponent(k)+'.mp4';
  const current=()=>state.token===id&&film.currentSrc.endsWith(path);
  film.onerror=()=>{
   if(state.token!==id)return;
   state.ready=false;
   status('這段影片無法播放，請切換片段或開啟出處 ↗');
  };
  state.blocked=false;
  film.onloadedmetadata=()=>{
   if(!current()||!Number.isFinite(film.duration))return;
   const saved=read(state.action+'/'+k);
   const cue=room.views[1].c.videoCue;
   const match=cue?.[0]===k;
   const input=room.views[1].c.motion?.video;
   state.measured=(!saved&&!room.flow&&input?.clip===k)?input:null;
   state.default=match?[cue[1],cue[3]]:r.cut||[0,film.duration];
   state.defaultAnchor=match?cue[2]:null;
   cut(saved?.span||state.default,saved?saved.anchor:state.defaultAnchor,false);
   el('refScrub').max=film.duration;el('refScrub').disabled=false;
   state.ready=true;state.detached=false;
   redraw();
  };
  film.oncanplay=film.onseeked=()=>{if(current()&&state.ready)status('')};
  film.hidden=false;film.muted=true;film.playsInline=true;film.src=path;film.load();
 }
 function cut(span,anchor,persist=true){
  const d=film.duration;
  let [a,b]=span;
  a=clamp(a,0,d);b=clamp(b,0,d);
  if(!Number.isFinite(a+b)||b-a<.04){a=0;b=d}
  state.span=[a,b];state.anchor=anchor>a&&anchor<b?anchor:null;
  const line=el('refScale'),bar=line.querySelector('span'),pin=line.querySelector('i');
  bar.style.left=(100*a/d)+'%';bar.style.right=(100*(d-b)/d)+'%';
  pin.hidden=!state.anchor;pin.style.left=(100*state.anchor/d)+'%';
  el('refRange').textContent=display(a)+'–'+display(b)+' s';
  el('refAnchor').classList.toggle('on',!!state.anchor);
  const strike=!!room.views[1].c.event.at;
  el('refAnchor').disabled=!strike;
  el('refAnchor').title=!strike?'這段動作沒有命中或釋放點':state.anchor?'移除對齊幀':'將目前影片畫面對齊命中或釋放';
  if(persist)state.measured=null;
  if(persist)write(state.action+'/'+state.clip,{span:state.span,anchor:state.anchor});
 }
 function position(){
  const [a,b]=state.span,c=room.views[1].c,u=room.cursor,d=b-a;
  const seconds=el('sync').value==='seconds';
  const mapped=z=>{
   if(seconds)return Math.min(b,a+z*room.duration);
   if(el('sync').value==='event'&&state.measured){
    const track=state.measured.clock;
    const frame=clamp(clock(c,z)/c.duration)*(track.length-1);
    const i=Math.min(track.length-2,Math.floor(frame));
    return track[i]+(frame-i)*(track[i+1]-track[i]);
   }
   if(el('sync').value==='event'&&state.anchor){
    return z<=.54?a+(state.anchor-a)*z/.54:state.anchor+(b-state.anchor)*(z-.54)/.46;
   }
   return a+d*clock(c,z)/c.duration;
  };
  const t=mapped(u);
  const rate=(mapped(clamp(u+.001))-t)*1000/room.duration*parseFloat(el('rate').value);
  return {t,rate};
 }
 function showTime(t,d){
  el('refTimer').textContent=display(t)+' / '+display(d)+' s';
 }
 function draw(){
  if(!state.ready||!room.ready||state.mode==='none')return;
  if(state.mode==='rig')return drawRig();
  const mode=el('sync').value;
  const tag=state.detached&&!room.playing?'單獨定位':mode==='seconds'?'原始秒數':mode==='event'&&state.measured?'依肘腕取樣時間':mode==='event'&&state.anchor?'已對齊':'按進度';
  if(el('refTiming').textContent!==tag)el('refTiming').textContent=tag;
  if(state.detached&&!room.playing)return;
  state.detached=false;
  const {t,rate}=position();state.target=t;
  const delta=Math.abs(film.currentTime-t);
  const run=room.playing&&rate>=.25&&rate<=4&&!state.blocked&&t<state.span[1]-.005;
  if(run){
   if(Math.abs(film.playbackRate-rate)>.003)film.playbackRate=rate;
   if(delta>.064&&!film.seeking)film.currentTime=t;
   if(film.paused&&film.readyState>=2){
    const token=state.token;
    film.play().catch(e=>{if(state.token===token&&e.name!=='AbortError')state.blocked=true});
   }
  }else{
   if(!film.paused)film.pause();
   if(delta>.0005&&(!room.playing||!film.seeking))film.currentTime=t;
  }
  el('refScrub').value=t;
  showTime(t,film.duration);
 }
 const scrub=el('refScrub');
 scrub.oninput=()=>{
  if(!state.ready)return;
  state.detached=true;stop();film.pause();
  film.currentTime=+scrub.value;showTime(film.currentTime,film.duration);
 };
 for(const k of ['In','Out','Anchor','All','Reset'])el('ref'+k).onclick=()=>{
  if(state.mode!=='movie'||!state.ready)return;
  const t=+scrub.value,[a,b]=state.span;stop();
  if(k==='In'&&film.duration-t<.04||k==='Out'&&t<.04)return;
  const next=k==='In'?[t,t<b-.04?b:film.duration]:k==='Out'?[t>a+.04?a:0,t]:k==='All'?[0,film.duration]:k==='Reset'?state.default:state.span;
  const anchor=k==='Anchor'?(state.anchor?null:t):k==='Reset'?state.defaultAnchor:k==='All'?null:state.anchor;
  cut(next,anchor);state.detached=false;
  if(state.anchor&&k==='Anchor'){el('sync').value='event';el('sync').onchange()}
  seek(k==='Anchor'&&state.anchor ? .54:k==='Out'?1:0);
 };
 film.onclick=()=>el('play').click();
 mode.onchange=()=>{source();redraw()};
 pick.onchange=()=>{memo.set(state.action,pick.value);write('choice/'+state.action,pick.value);source();redraw()};
 const divider=el('divider');
 const width=x=>el('compareDeck').style.setProperty('--ref-size',clamp(x,22,55)+'%');
 divider.onpointerdown=e=>divider.setPointerCapture(e.pointerId);
 divider.onpointermove=e=>{if(divider.hasPointerCapture(e.pointerId))width(100*e.clientX/innerWidth)};
 divider.ondblclick=()=>width(30);
 divider.onkeydown=e=>{
  if(!['ArrowLeft','ArrowRight'].includes(e.key))return;
  e.stopPropagation();e.preventDefault();width(100*panel.clientWidth/innerWidth+(e.key==='ArrowLeft'?-3:3));
 };
 const assets=new Map();
 function group(name){
  if(!assets.has(name)){
   const p=new T.GLTFLoader().loadAsync('/donor/'+name+'.glb').then(g=>{
    const nodes={};g.scene.traverse(o=>nodes[o.name]=o);
    return {g,nodes,mixer:new T.AnimationMixer(g.scene)};
   });
   p.catch(()=>assets.delete(name));assets.set(name,p);
  }
  return assets.get(name);
 }
 async function loadRig(id){
  const entry=state.catalog.inputs[state.action];
  const tracks=await Promise.all(entry.clips.map(async c=>{
   const a=await group(c.group),clip=T.AnimationClip.findByName(a.g.animations,c.name);
   if(!clip)throw Error(c.name);
   return {...a,clip};
  }));
  if(id!==state.token)return;
  state.rig={tracks,entry,index:-1};state.ready=true;canvas.hidden=false;
  el('refOrigin').href='https://kaylousberg.com/game-assets/character-animations';
  el('refDetails').title=room.projectRevision&&room.role==='attack'?'KayKit 是 R2 的參考骨架。R3 與 R4 的動作取自 828C。':'KayKit 原始骨架，未套用新假人、武器或 IK。雙欄依 B 版、三欄依 A 版的進度顯示。';
  status('');redraw();
 }
 function drawInput(input){
  const clip=room.views[1].c,t=clock(clip,room.cursor),f=t*120;
  const {keys,joints,xyz}=input.rig;
  let i=0;while(i<keys.length-2&&keys[i+1]<f)i++;
  const mix=clamp((f-keys[i])/(keys[i+1]-keys[i]));
  const scale=Math.min(2,devicePixelRatio),w=Math.round(canvas.clientWidth*scale),h=Math.round(canvas.clientHeight*scale);
  if(!(w*h))return;
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
  const ctx=canvas.getContext('2d'),{yaw,pitch,zoom}=view();
  ctx.clearRect(0,0,w,h);
  const rot=new T.Quaternion().setFromEuler(new T.Euler(-pitch,yaw,0,'YXZ')).invert();
  const px=Math.min(w/1.91,h/2.12)/Math.max(.86,zoom);
  const P={};
  joints.forEach((j,id)=>{
   const p=new T.Vector3().fromArray(xyz[i][id]).lerp(new T.Vector3().fromArray(xyz[i+1][id]),mix).applyQuaternion(rot);
   P[j]=[w*.5+p.x*px,h*.46-p.y*px];
  });
  ctx.lineCap='round';
  for(const [ids,col] of [[[1,2,4,6],'#d7edf9'],[[4,12,13,14],'#41dbc5'],[[4,35,36,37],'#ffbb6c'],[[1,7,8,9,10],'#41dbc5'],[[1,30,31,32,33],'#ffbb6c']]){
   ctx.strokeStyle=col;ctx.fillStyle=col;ctx.lineWidth=.021*px;
   ctx.beginPath();ids.forEach(j=>ctx.lineTo(...P[j]));ctx.stroke();
   for(const j of ids){ctx.beginPath();ctx.arc(...P[j],(j===6?.082:.026)*px,0,Math.PI*2);ctx.fill()}
  }
  showTime(t,clip.duration);
  const j=Math.min(clip.frames-1,Math.round(f)),v=input.video;
  const label=input.tracks.filter(a=>a.weight==='base'||a.weight[j]>.05).map(a=>(a.name||a.entry)+(a.clock?'  '+display(a.clock[j])+' s':''));
  if(v&&v.weight[j]>.05)label.push(v.clip+'  '+display(v.clock[j])+' s · 肘腕估算');
  ctx.font=(12*scale)+'px sans-serif';ctx.fillStyle='#b3cedc';
  label.reverse().forEach((s,i)=>ctx.fillText(s,14*scale,h-(16+i*19)*scale));
 }
 function drawRig(){
  if(state.rig?.input)return drawInput(state.rig.input);
  const {tracks,entry}=state.rig;
  const c=room.views[1].c,u=clock(c,room.cursor)/c.duration;
  let i=0,x=u;
  if(c.sourceFrame){
   const ts=c.event.times,frames=c.sourceFrame,z=u*c.duration;
   let low=0;while(low<ts.length-2&&ts[low+1]<z)low++;
   const f=clamp((z-ts[low])/(ts[low+1]-ts[low]));
   x=(frames[low]*(1-f)+frames[low+1]*f)/frames.at(-1);
  }
  if(room.role==='follow'){
   if(u<.30)x=u/.38;
   else{i=1;x=(u-.30)/.7}
  }else if(room.role==='evade')x=clamp((u-.08)/.72);
  else if(room.role==='block'||room.role==='parry')x=u<.36?u*.42/.36:u<.54?.42+(u-.36)*.23/.18:.65+(u-.54)*.35/.46;
  if(tracks[i].clip.name.includes('Bow_Draw')){
   if(x>=.57){i++;x=(x-.57)/.43}else x/=.57;
  }
  const {clip,mixer,g,nodes}=tracks[i];
  if(state.rig.index!==i){
   mixer.stopAllAction();
   const a=mixer.clipAction(clip);
   a.reset().setLoop(T.LoopOnce,1);a.clampWhenFinished=true;a.play();a.paused=true;
   state.rig.action=a;state.rig.index=i;
   el('refType').textContent='KayKit · '+(i+1)+'/'+tracks.length+(entry.mirror||c.sourceFrame?' · 重製時鏡像':'');
   el('refInfo').textContent=clip.name;
  }
  const t=clamp(x)*clip.duration;
  state.rig.action.time=t;mixer.update(0);g.scene.updateMatrixWorld(true);
  showTime(t,clip.duration);
  const ratio=Math.min(2,devicePixelRatio),w=Math.round(canvas.clientWidth*ratio),h=Math.round(canvas.clientHeight*ratio);
  if(!w||!h)return;
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
  const ctx=canvas.getContext('2d'),{yaw,pitch,zoom}=view();
  const origin=nodes.hips.getWorldPosition(new T.Vector3());origin.y=.74;
  const rotation=new T.Quaternion().setFromEuler(new T.Euler(-pitch,yaw,0,'YXZ')).invert();
  const scale=Math.min(w/2.07,h/2.14)/zoom;
  function project(v){
   const p=v.sub(origin).applyQuaternion(rotation);
   return [w*.5+scale*p.x,h*.5-scale*p.y,p.z];
  }
  const commands=[];
  function line(a,b,r,color){
   commands.push([(a[2]+b[2])/2,()=>{
    if(a===b){
     ctx.beginPath();ctx.arc(a[0],a[1],r*scale/2,0,Math.PI*2);
     ctx.fillStyle=color;ctx.fill();return;
    }
    ctx.beginPath();ctx.moveTo(...a.slice(0,2));ctx.lineTo(...b.slice(0,2));
    ctx.strokeStyle=color;ctx.lineWidth=Math.max(1,r*scale);ctx.lineCap='round';ctx.stroke();
   }]);
  }
  ctx.clearRect(0,0,w,h);
  const points={};
  for(const [k,v] of Object.entries(nodes))points[k]=project(v.getWorldPosition(new T.Vector3()));
  for(const s of ['l','r']){
   const color=s==='l'?'#f4bb75':'#68dcd2';
   for(const [a,b,rad] of [['chest','upperarm',.047],['upperarm','lowerarm',.055],['lowerarm','wrist',.043],['wrist','hand',.055],['hand','handslot',.028],['hips','upperleg',.067],['upperleg','lowerleg',.075],['lowerleg','foot',.06],['foot','toes',.054]]){
    line(points[a+s]||points[a],points[b+s],rad,color);
    line(points[b+s],points[b+s],rad+.026,'#d6ecff');
   }
  }
  for(const [a,b] of [['hips','spine'],['spine','chest'],['chest','head']])line(points[a],points[b],.072,'#94b4ce');
  line(points.head,points.head,.23,'#e6f4ff');
  line(points.head,project(nodes.head.localToWorld(new T.Vector3(0,0,.15))),.047,'#829db9');
  commands.sort((a,b)=>a[0]-b[0]).forEach(o=>o[1]());
 }
 state.setup=async()=>{
  const r=await fetch('/reference.json');
  if(r.ok)state.catalog=await r.json();
 };
 state.source=source;state.draw=draw;
 state.resync=()=>{state.detached=false};
 return state;
}


const reachStems=new Set(['spear_2h','banner_2h','staff_2h','scythe']);
// A deterministic, local-space pass shared by solo, queued and duel playback.
// The cut is anchored to the GLB working edge. Scrubbing uses no particle history.
function poleElements(T,root,row){
 if(![14,15,16,17,18,19,20].includes(row.revision)||!['staff_2h','scythe'].includes(row.stem))return null;
 const staff=row.stem==='staff_2h',geometry=new T.BufferGeometry();
 const pos=new T.BufferAttribute(new Float32Array(4608*3),3);
 const color=new T.BufferAttribute(new Float32Array(4608*4),4);
 geometry.setAttribute('position',pos);geometry.setAttribute('color',color);
 const mat=new T.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false,
  side:T.DoubleSide,blending:T.AdditiveBlending,toneMapped:false});
 mat.forceSinglePass=true;
 const mesh=new T.Mesh(geometry,mat);
 mesh.visible=false;mesh.name='ElementArc';mesh.frustumCulled=false;mesh.renderOrder=4;root.add(mesh);
 const V=T.Vector3,clamp=v=>Math.max(0,Math.min(1,v));
 const ease=v=>clamp(v)**2*(3-2*clamp(v));
 const palette=(staff?[0x19b9f2,0x92fff3,0xffbf54,0xfff3b0]:[0x9924ff,0xff3566,0xff8057,0xffdae9]).map(v=>new T.Color(v));
 let cursor,alpha;
 const shift=new V(),tool=root.children.find(n=>n.name.startsWith("Tool54_"));
 const right=root.getObjectByName("RightHand");
 function vertex(v,c,k){
  const tint=palette[c];
  pos.setXYZ(cursor,v.x+shift.x,v.y+shift.y,v.z+shift.z);
  color.setXYZW(cursor++,tint.r,tint.g,tint.b,alpha*k);
 }
 function strip(a,b,c,d,i,x,y){
  vertex(a,i,x);vertex(b,i,x);vertex(c,i,y);
  vertex(c,i,y);vertex(d,i,y);vertex(b,i,x);
 }
 function sample(path,t){
  const k=Math.max(0,Math.min(t,path.length-1)),i=Math.floor(k);
  return new V().fromArray(path[i]).lerp(new V().fromArray(path[Math.ceil(k)]),k-i);
 }
 function draw(e,frame,strength,clip,joining=false){
  const beat=clip.beats?.reduce((a,b)=>Math.abs(b-frame)<Math.abs(a-frame)?b:a,e.tick)??e.tick;
  const u=frame-beat;
  alpha=strength*ease((u+35)/22)*ease((46-u)/28)*ease(frame/10)*ease((e.times.length-1-frame)/12);
  if(alpha<.001)return;
  shift.set(0,0,0);
  const point=sample(e.trajectory,frame),origin=sample(e.arcRoot,frame);
  if(joining){
   // On a queued entry the incoming clip has a different root offset.
   // Follow the live edge until its first uncancelled sample.
   const local=staff?new V(0,1.224,0):new V(0,1.08,.504);
   shift.copy(local).applyQuaternion(tool.quaternion).add(tool.position).sub(point);
  }
  const axis=point.clone().sub(origin).normalize();
  const side=new V().crossVectors(axis,new V(0,1,0));
  if(side.lengthSq()<.0001)side.set(1,0,0);
  side.normalize();
  const up=new V().crossVectors(axis,side);
  const familyPass=row.revision>=17;
  const duration=familyPass?(staff?16:23):(staff?21:30);
  let prior;
  for(let j=0;j<=32;j++){
   const age=j/32,f=frame-age*duration;
   const tip=sample(e.trajectory,f),base=sample(e.arcRoot,f);
   const line=base.clone().sub(tip);
   const width=(staff?.95:.88)*(1-age*.89);
   const at=d=>tip.clone().addScaledVector(line,d*width);
   const ripple=(staff?.065:.093)*Math.sin(age*14-u*.24);
   const ribbon=[at(0),at(.067),at(.27),at(.95),at(.57+ripple),at(.598+ripple)];
   if(j){
    const k=(1-age)**1.35;
    strip(prior[0],prior[3],ribbon[0],ribbon[3],0,k*.41,k*.27);
    strip(prior[0],prior[2],ribbon[0],ribbon[2],1,k*.55,k*.43);
    strip(prior[0],prior[1],ribbon[0],ribbon[1],3,k*.93,k*.78);
    strip(prior[4],prior[5],ribbon[4],ribbon[5],2,k*.8,k*.71);
   }
   prior=ribbon;
  }
  // Broken circles and eight kite-shaped leaves pulse out from the open palm.
  if(staff){
   const palm=clip.method==='seal'&&(!clip.beats||Math.abs(frame-e.tick)<25),spread=palm?sampleScalar(clip.guideOpen,frame):.75;
   const hand=joining?root.worldToLocal(right.getWorldPosition(new V())).sub(shift):sample(e.palm,frame);
   const center=palm?hand.add(new V(0,.056,.114)):point;
   const a=palm?new V(.785,.1,-.61).normalize():side;
   const b=palm?new V(0,1,0):up;
   const scale=(palm?.183:.112)*spread*(.64+.53*ease((u+14)/24));
   const polar=(r,t)=>center.clone().addScaledVector(a,Math.cos(t)*r*scale).addScaledVector(b,Math.sin(t)*r*scale);
   for(let i=0;i<8;i++){
    const phi=i*Math.PI/4+u*.023;
    for(let j=0;j<7;j++){
     const t=phi+j*.098,h=t+.098;
     strip(polar(1,t),polar(.959,t),polar(1,h),polar(.959,h),2,.96,.88);
     strip(polar(.62,t),polar(.58,t),polar(.62,h),polar(.58,h),1,.85,.8);
    }
    strip(polar(.70,phi),polar(.91,phi-.092),polar(.91,phi+.092),polar(1.23,phi),3,.87,.55);
    strip(polar(.48,phi),polar(.43,phi),polar(.48,phi+Math.PI/2),polar(.43,phi+Math.PI/2),0,.69,.6);
   }
  }
  if(familyPass&&staff&&clip.method==='seal'&&e.palmAxis){
   // The crest travels with the moving palm, then breaks out through the seal.
   const travel=ease((u+6)/29),power=sampleScalar(clip.guideOpen,frame);
   const hand=joining&&row.revision>=19?root.worldToLocal(right.getWorldPosition(new V())).sub(shift):sample(e.palm,frame),normal=sample(e.palmAxis,frame).normalize();
   const x=new V().crossVectors(normal,new V(0,1,0)).normalize();
   const y=new V().crossVectors(normal,x);
   const center=hand.clone().addScaledVector(normal,.105+.36*travel);
   const at=(t,r)=>center.clone().addScaledVector(x,Math.cos(t)*r).addScaledVector(y,Math.sin(t)*r);
   for(let i=0;i<40;i++){
    const t=i*Math.PI/20+u*.013,d=t+Math.PI/20;
    const r=(.041+.225*travel+.011*Math.sin(t*4-u*.27))*power;
    strip(at(t,r),at(t,r*.88),at(d,r),at(d,r*.88),i%5===1?3:1,(1-travel)*power,.58*power);
   }
  }
  if(familyPass&&!staff){
   // Run the fire back along the cutting edge as the hook closes.
   const pull=ease((u+2)/31);
   for(let i=0;i<19;i++){
    const s=(i/19+pull*.72)%1;
    const base=point.clone().lerp(origin,s);
    const h=.034+.088*Math.sin(Math.PI*s)**2*(.62+.38*Math.cos(i*9+u*.42));
    const end=base.clone().add(new V(0,h,0)).addScaledVector(axis,-.048*pull);
    strip(base.clone().addScaledVector(axis,-.018),base.clone().addScaledVector(axis,.018),
          end,end.clone().addScaledVector(axis,.002),i%3===0?3:2,.88,.02);
   }
  }
  // A small soft halo at the working edge reads even during a thrust.
  for(let j=0;j<3;j++){
   const a=[axis,side,up][j],b=[side,up,axis][j];
   const center=staff?point.clone().lerp(origin,.44):point;
   for(let i=0;i<24;i++){
    const end=t=>center.clone().addScaledVector(a,.157*Math.cos(t)).addScaledVector(b,.157*Math.sin(t));
    vertex(center,1,.54);vertex(end(i*Math.PI/12),1,0);vertex(end((i+1)*Math.PI/12),1,0);
   }
  }
  // Use fixed birth phases so reverse steps and wraps produce the same sparks.
  for(let i=0;i<30;i++){
   const drift=(i*.618034+frame/32)%1,angle=i*2.4;
   const p=sample(e.trajectory,frame-18*drift);
   const radial=side.clone().multiplyScalar(Math.cos(angle)).addScaledVector(up,Math.sin(angle));
   p.addScaledVector(radial,.04+drift*.19);p.y+=drift**2*(staff?.078:.23);
   const size=(1-drift)*(.009+.011*(i%5)/4);
   const at=(x,y)=>p.clone().addScaledVector(radial,size*x).addScaledVector(axis,size*y);
   strip(at(-1,0),at(0,-2.6),at(0,2.8),at(1,0),i%3===1?1:2,1-drift,1-drift);
  }
 }
 function sampleScalar(path,t){
  const k=Math.min(Math.max(0,t),path.length-1),i=Math.floor(k);
  return path[i]+(path[Math.ceil(k)]-path[i])*(k-i);
 }
 function update(id,time,enabled=true){
  mesh.visible=false;
  const clip=row.clips[id];
  if(!enabled||!clip)return;
  cursor=0;
  const frame=time*120;
  if(clip.event?.element)draw(clip.event,frame,1,clip);
  if(clip.combo){
   // Decay the outgoing ribbon at departure. Do not render a cancelled recovery.
   const previous=row.clips[clip.attack];
   if(previous.event?.element)draw(previous.event,clip.depart,1-ease(frame/15),previous);
   const next=row.clips[clip.target],remaining=clip.frames-1-frame;
   if(next.event?.element&&remaining<17)draw(next.event,Math.max(0,clip.resume-remaining),1-ease(remaining/17),next,true);
  }
  if(!cursor)return;
  geometry.setDrawRange(0,cursor);pos.needsUpdate=color.needsUpdate=true;mesh.visible=true;
 }
 return {mesh,update};
}
