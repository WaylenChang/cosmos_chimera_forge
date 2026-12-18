"use strict";
(()=>{
 const hero=$('hero'), lod=$('lod'), rack=$('rack'), lab=$('lab');
 const roles=Array.from(hero.options,o=>o.value);
 const drawer=document.createElement('div'), gear=document.createElement('div');
 drawer.id='details39';gear.id='gear39';
 for(const node of [...rack.children])gear.append(node);
 rack.append(gear,drawer);
 const fail=e=>{$('info').textContent=e.message;console.error(e)};
 let sourcesReady;
 const loadSources=()=>sourcesReady??=initializeSources().catch(fail);
 const inspect=()=>{drawer.hidden=false;gear.hidden=false;loadSources()};
 const section=(title,...ids)=>{
  const h=document.createElement('h3');h.textContent=title;drawer.append(h,...ids.map($));
 };
 lab.insertBefore($('sourceTools'),$('rev'));
 $('hero').hidden=true;lod.hidden=true;
 $('strip').append($('parts'));
 section('分層與換裝','layers','wardrobeTools');
 section('基礎動作','motions');
 section('鏡頭','cameraTools');
 const clipPanel=document.createElement('div');clipPanel.id='clipButtons39';
 drawer.append(clipPanel);
 $('clipTools').hidden=true;
 $('groups').hidden=true;$('choices').hidden=true;
 const groupForRow=(row)=>{
  const [name,id,,right,left]=row;
  if(right&&left) return left.includes('Shield')?'單手武器＋盾':'雙持單手武器';
  if(['Greatsword','Spear','MagicStaff','Scythe'].includes(right))return '雙手武器';
  if(/^(mine|craft|cook|gather|fish)/.test(id)||/撫摸/.test(name))return '生活技能';
  if(right||/summon|command/.test(id))return '道具動作';
  return '戰鬥動作';
 };
 const groupForClip=name=>{
  const n=name.toLowerCase();
  if(/mine|craft|cook|gather|fish|forage|forge|pet_/.test(n))return '生活技能';
  if(/2h|two.hand|spear|scythe|staff/.test(n))return '雙手武器';
  if(/shield/.test(n))return '單手武器＋盾';
  if(/dual|melee_.*_[rl]/.test(n))return '雙持單手武器';
  if(/atk|attack|block|combat|dodge|roll|jump/.test(n))return '戰鬥動作';
  return '道具動作';
 };
 const categories=['生活技能','雙手武器','單手武器＋盾','雙持單手武器','戰鬥動作','道具動作'];
 const groups=new Map();
 for(const title of categories){
  const box=document.createElement('section'),h=document.createElement('h3'),items=document.createElement('div');
  h.textContent=title;items.className='group';items.id='clipGroup39-'+groups.size;
  box.append(h,items);clipPanel.append(box);groups.set(title,{box,items});
 }
 const rowIcon=row=>/fish/.test(row[1])?'hands':/walk/.test(row[1])?'walk':/run/.test(row[1])?'run':/summon|command/.test(row[1])?'orbit':'jump';
 let clipKeys=[];
 const renderClips=()=>{
  for(const {items} of groups.values())items.replaceChildren();
  for(const [i,row] of window.tryRows.entries()){
   const group=groups.get(groupForRow(row));
   iconButton(group.items.id,'gear39-'+i,row[0]+' · '+row[2],rowIcon(row),()=>{
    if(!window.inFitting){$('info').textContent='請先選擇支援試裝的角色版本';return}
    window.tryMotion(i).catch(fail);
   },false);
  }
  clipKeys=[...$('clipSelect').options].filter(o=>o.value).map(o=>o.value);
  for(const [i,key] of clipKeys.entries()){
   const option=[...$('clipSelect').options].find(o=>o.value===key);
   const group=groups.get(groupForClip(option.textContent+' '+key));
   iconButton(group.items.id,'clip39-'+i,option.textContent,'run',()=>selectMotion(key),false);
  }
  for(const {box,items} of groups.values())box.hidden=!items.children.length;
  syncClipButtons();
 };
 const syncClipButtons=()=>{
  for(const [i,key] of clipKeys.entries())buttons['clip39-'+i]?.setAttribute('aria-pressed',String(!window.trial&&state.motion===key));
  for(const [i] of window.tryRows.entries())buttons['gear39-'+i]?.setAttribute('aria-pressed',String(window.trial?.i===i));
 };
 const originalControls=updateControls;
 updateControls=()=>{originalControls();syncClipButtons()};
 new MutationObserver(renderClips).observe($('clipSelect'),{childList:true,subtree:true});
 renderClips();
 const splitBtn=document.createElement('button');
 splitBtn.id='compare39';splitBtn.textContent='2D 對照';splitBtn.title='顯示或收合參考圖';
 lab.insertBefore(splitBtn,lab.querySelector('a'));
 const hair=document.createElement('label');
 hair.innerHTML='<input type="checkbox" id="hair39" checked> 髮束動態';
 drawer.append(hair);
 const savedSplit=updateSplit;
 updateSplit=()=>{savedSplit();splitBtn.setAttribute('aria-pressed',String(focus!=='model'))};
 splitBtn.onclick=()=>{focus=focus==='model'?'':'model';updateSplit()};
 const references=k=>{
  const name='chr_protagonist_'+k;
  const views=k==='yeh_chengxi'?['front_02_tpose','turnaround_03_4views']:['01_portrait_front','turnaround_01_portrait_legacy'];
  return views.map(tag=>({path:'characters/'+name+'/'+name+'_'+tag+'.png',origin:'drive'}));
 };
 const items=()=>roles.flatMap(role=>['','_LOD1'].map(s=>({subject:'chr_protagonist_'+role,version:'motion39'+s.toLowerCase(),path:role+s+'.glb',roomRole:role,lod:s,references:references(role)})));
 window.roomSources=candidates=>[...items(),...candidates];
 localSources=items();
 const id=(k,s)=>'local:chr_protagonist_'+k+':motion39'+s.toLowerCase();
 window.enterRoom=k=>{
  window.inFitting=true;currentKey=id(k,lod.value);
  restoreView(currentKey);state.motion='idle';state.orbit=false;
  if(state.layer!=='dressed'){state.layer='dressed';state.part='full'}
  selectedSubject='chr_protagonist_'+k;updateVersions();
  baseReferences=localReferences({references:references(k)},39);const revision=++fileRevision;useLocalImages([]);
  storedFiles('references:'+currentKey).then(x=>{if(x&&revision===fileRevision)useLocalImages(x)});
  sourceNote('第 39 輪 · 本機候選');
  document.body.classList.remove('external39');
 };
 window.roomSource=(key,force)=>{
  const item=options.get(key);
  if(!item)return false;
  if(item.roomRole){
   if(key!==currentKey||force||!window.inFitting){
    hero.value=item.roomRole;lod.value=item.lod;window.openRoom().catch(fail);
   }
   return true;
  }
  window.leaveGear();window.inFitting=false;inspect(true);
  document.body.classList.add('external39');
  $('info').textContent='展示台 · '+item.label;
  return false;
 };
 const previous=window.leaveGear;
 window.leaveGear=()=>{
  if(window.trial)gear.dataset.row=window.trial.i;
  previous();
  $('measure').textContent='';$('contact').textContent='';$('warnings').textContent='';
  $('info').textContent='展示台';
 };
 const fit=window.fitFrame;
 window.fitFrame=(v,t)=>{
  if(window.trial?.v===v)return fit(v,t);
  if(v===views[0]&&v.clip)$('seekTime').value=Math.round(1000*((t%(v.clip.duration||1))/(v.clip.duration||1)));
 };
 const seek=$('seekTime').oninput;
 for(const key of ['hand','leftHand','hide']){
  const btn=$(key),click=btn.onclick;
  btn.onclick=()=>{if(window.trial)return click();if(key!=='hide')selectPart('hands')};
 }

 $('seekTime').oninput=e=>{
  if(window.trial)return seek(e);
  window.freeze=true;$('pause').textContent='播放';
  clock=Number(e.target.value)/1000*(views[0]?.clip?.duration||0);previousFrame=0;
 };
 for(const [key,label] of Object.entries({pause:'暫停／播放',again:'重播',hand:'觀察右手',leftHand:'觀察左手',side:'側面',face:'正面',hide:'顯示／隱藏道具'})){
  const button=$(key);button.title=label;button.setAttribute('aria-label',label);
 }
 const syncPause=()=>{$('pause').dataset.playing=String(!window.freeze);$('pause').setAttribute('aria-pressed',String(Boolean(window.freeze)))};
 new MutationObserver(syncPause).observe($('pause'),{childList:true,characterData:true,subtree:true});syncPause();
 const tray=document.createElement('div');tray.id='timeline39';tray.append(gear.querySelector('.timebar'));
 rack.prepend(tray);
 const syncNames=updateVersions;
 updateVersions=()=>{
  syncNames();
  for(const o of character.options){
   const role=roles.indexOf(o.value.replace('chr_protagonist_',''));
   if(role>=0)o.textContent=hero.options[role].textContent;
  }
  for(const o of version.options){
   const v=options.get(o.value);
   if(v?.roomRole)o.textContent='第 39 輪 · '+(v.lod?'LOD1':'主版');
  }
 };
 const start=window.openRoom;
 window.openRoom=async()=>{await start();updateVersions();syncClipButtons()};
 const chooseGear=window.tryMotion;
 window.tryMotion=async i=>{await chooseGear(i);syncClipButtons()};
 inspect();focus='model';updateSplit();
 const explicit=embedded||requestedSubject||requestedVersion;
 if(explicit){focus='';updateSplit()}
 else window.openRoom().catch(fail);
 if(explicit)loadSources();
})();
