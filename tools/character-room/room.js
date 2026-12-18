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
 // Catalog metadata is authoritative; shared attacks can appear under each supported grip.
 const actions=new Map((window.COSMI_CATALOG?.ACTIONS?.character||[]).map(a=>[a.id,a]));
 const gripNames={two_handed:'雙手武器',one_hand_shield:'單手武器＋盾',dual_wield:'雙持單手武器'};
 const categories=['生活技能 · 採集製造','生活技能 · 探險','雙手武器','單手武器＋盾','雙持單手武器','招式 · 近距離','招式 · 遠距離','戰鬥動作','道具動作'];
 const groups=new Map();
 for(const title of categories){
  const box=document.createElement('section'),h=document.createElement('h3'),items=document.createElement('div');
  h.textContent=title;items.className='group';items.id='clipGroup39-'+groups.size;
  box.append(h,items);clipPanel.append(box);groups.set(title,{box,items});
 }
 const classify=(id,right='',left='')=>{
  id=id.toLowerCase().replace(/^chr_/,'');
  if(/^(mine|craft|cook|gather|fish|trap_place)/.test(id))return [categories[0]];
  if(/^(field_deploy|backpack_open|handbook_open)/.test(id))return [categories[1],'道具動作'];
  if(/^(interact|pet_|talk_|revive|climb_|dive_|fly_|glide|mount_|sneak_|swim_|crouch_move)/.test(id))return [categories[1]];
  if(/^(item_|throw_)/.test(id))return ['道具動作'];
  if(/^(summon|recall|command)/.test(id))return ['戰鬥動作'];
  const action=actions.get(id), result=[];
  if(right){
   if(left)result.push(left.includes('Shield')?'單手武器＋盾':'雙持單手武器');
   else if(['Greatsword','Spear','MagicStaff','Scythe'].includes(right))result.push('雙手武器');
   else if(/^atk_/.test(id))result.push('單手武器＋盾');
  }else for(const grip of action?.grips||[])if(gripNames[grip])result.push(gripNames[grip]);
  if(action?.dist==='melee')result.push('招式 · 近距離');
  if(action?.dist==='ranged')result.push('招式 · 遠距離');
  return result.length?[...new Set(result)]:['戰鬥動作'];
 };
 // Each action has a recognizable subject and a directional/phase badge.
 Object.assign(icons,{
  weapon:'M5 19l10-10 M14 4l6 6 M16 2l6 6-5 5-6-6z M3 17l4 4',
  shieldAction:'M12 2l8 3v6c0 5-3 8-8 11-5-3-8-6-8-11V5z M12 6v11 M8 11h8',
  dualAction:'M4 4l16 16 M20 4L4 20 M3 7l4-4 M17 3l4 4',
  gatherAction:'M12 21V10 M12 15C5 15 4 9 4 7c5 0 8 3 8 8 M12 12c0-5 3-8 8-8 0 5-3 8-8 8',
  craftAction:'M4 20l11-11 M13 4l3-2 6 6-3 3z M3 17l4 4',
  fishAction:'M4 21l4-16 M8 5c6-4 12-2 12 5v4 M20 14v3a2 2 0 0 1-4 0',
  exploreAction:'M12 2l3 7 7 3-7 3-3 7-3-7-7-3 7-3z M12 9v6',
  itemAction:'M5 8h14v13H5z M8 8V5a4 4 0 0 1 8 0v3 M9 14h6',
  castAction:'M4 19l7-7 M8 16l-2-2 M15 3v4 M13 5h4 M19 10v4 M17 12h4',
  strikeAction:'M3 19l9-9 M10 6l8 8 M15 3l6 6 M4 13l-2 2 M18 18l3-3',
  guardAction:'M12 3l7 3v5c0 4-3 7-7 10-4-3-7-6-7-10V6z',
  swordAction:'M4 20l11-11 M13 4l7-2-2 7-3 3-5-5z M4 15l5 5',
  axeAction:'M5 21L17 3 M12 4c4-2 7-1 9 2-1 3-4 5-8 5',
  spearAction:'M4 21L18 5 M16 3l5-1-1 5-3 2-3-3z',
  scytheAction:'M5 22L16 5 M16 5c4-3 6-2 7-1-3 0-4 3-7 5',
  bowAction:'M6 3c10 2 10 16 0 18 M6 3l5 9-5 9 M10 12h11 M18 9l3 3-3 3',
  daggerAction:'M5 20l8-8 M11 8l9-6-3 10-4 3-5-5z M4 15l5 5',
  staffAction:'M5 21L16 8 M14 4l3-3 4 4-3 3z M18 11l3 1',
  fistAction:'M5 13V8a2 2 0 0 1 3-1 2 2 0 0 1 3-1 2 2 0 0 1 3 0 2 2 0 0 1 3 1l2 3v5l-4 5H8l-3-4z',
  potAction:'M4 11h16l-2 8H6z M3 11h18 M8 7c-2-2 2-2 0-4 M15 7c-2-2 2-2 0-4',
  bagAction:'M6 8h12l2 13H4z M9 8V6a3 3 0 0 1 6 0v2 M7 13h10',
  bookAction:'M3 5c4-2 7-1 9 1 2-2 5-3 9-1v14c-4-2-7-1-9 1-2-2-5-3-9-1z M12 6v14',
  potionAction:'M9 2h6v4l3 4v10H6V10l3-4z M9 2h6 M8 14h8 M12 11v6',
  cardAction:'M5 4l11-2 3 17-11 2z M9 10l3-3 3 3-3 3z',
  petAction:'M7 11a2 2 0 1 0 0-4 2 2 0 0 0 0 4 M17 11a2 2 0 1 0 0-4 2 2 0 0 0 0 4 M12 13c-4 0-7 4-5 6 2 2 4 0 5 0s3 2 5 0c2-2-1-6-5-6',
  talkAction:'M3 4h18v12H9l-5 4v-4H3z M7 9h10 M7 12h6',
  summonAction:'M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z M4 20h16',
  interactAction:'M5 12h8 M10 8l4 4-4 4 M17 5v14 M19 7h2v10h-2',
  pickupAction:'M5 19l3-6 3 1 2-5 2 1-1 5 4-1 2 3-4 3H9z M5 6l3-3 3 3-3 3z',
  downAction:'M3 18h18 M5 14l4-3 5 2 4-2 M18 7a2 2 0 1 0 .01 0',
  victoryAction:'M7 3h10v5c0 4-2 6-5 6s-5-2-5-6z M7 5H4v2c0 3 2 4 4 4 M17 5h3v2c0 3-2 4-4 4 M12 14v5 M8 21h8',
  targetAction:'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18 M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10 M12 10v4 M10 12h4',
  hammerAction:'M5 21l11-11 M11 4l3-3 8 6-3 4z',
  netAction:'M4 21l7-8 M11 13c-4-5 1-11 6-9 6 2 3 9-2 10z M10 8l7 4 M13 5l4 8',
  basketAction:'M4 11h16l-2 9H6z M8 11c0-7 8-7 8 0 M5 15h14',
  climbAction:'M3 21l7-18 M7 17h7 M9 12h7 M11 7h7 M14 21l7-18',
  swimAction:'M14 5a2 2 0 1 0 .01 0 M3 16l4-3 4 2 4-4 5 2 M3 20q3-2 6 0t6 0 6 0',
  flyAction:'M12 7l-3 4-7-3 4 6 5 1 1 5 1-5 5-1 4-6-7 3z',
  mountAction:'M3 18l2-7 4-3 5 1 3-5 3 1-1 5-3 2 2 6 M7 18l1 3 M16 18l1 3',
  cubeAction:'M12 2l8 4v12l-8 4-8-4V6z M4 6l8 4 8-4 M12 10v12',
  beadAction:'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18 M8 7l2 2 M15 14l2 2',
  pickAction:'M5 21L17 4 M9 6c5-4 11-3 13 1-4-2-7-1-10 1',
  trapAction:'M4 19h16 M6 19l2-7 4 4 4-4 2 7 M12 16V5 M9 5h6',
  diveAction:'M14 4a2 2 0 1 0 .01 0 M3 9l4-3 4 2 4-2 5 2 M4 13q3-2 6 0t6 0 5 0 M12 15v6 M9 18l3 3 3-3',
  tentAction:'M3 20l9-16 9 16z M12 4v16 M8 20l4-7 4 7',
  reviveAction:'M12 21S3 16 3 10a5 5 0 0 1 9-3 5 5 0 0 1 9 3c0 6-9 11-9 11 M12 9v6 M9 12h6',
  cannonAction:'M4 10h13l3-2v8l-3-2H4z M6 14l-2 5 M13 14l2 5 M20 9l2-2 M20 15l2 2',
  blowgunAction:'M3 16L18 7 M4 18l-1-2 2-2 M19 4l1 3 3 1-3 1-1 3-1-3-3-1 3-1z',
  slingAction:'M12 4c6 0 8 3 7 6-1 4-6 5-10 3 M9 13l-6 7 M9 13l2 8 M12 4l2 3-3 2-2-3z',
  bannerAction:'M5 21V3 M5 4h13l-3 4 3 4H5',
  getupAction:'M3 20h18 M7 17l4-4 4 2 2-5 M14 5a2 2 0 1 0 .01 0 M3 9l3-3 3 3 M6 6v7',
  switchAction:'M4 8h14 M15 5l3 3-3 3 M20 16H6 M9 13l-3 3 3 3',
  drawAction:'M4 20l9-9 M10 8l4 4 M13 8l7-6-2 8 M4 13l3 3',
  staggerAction:'M12 4l1 4-3 4 4 2-1 5 M5 6l2 2 M19 6l-2 2 M4 15l3-1 M20 15l-3-1',
  hitAction:'M12 3l2 5 5-2-2 5 4 2-5 1 1 5-5-2-3 4-1-5-5-1 4-3-2-5 5 1z',
  emptyAction:'M4 20h16 M12 3a2 2 0 1 0 .01 0 M12 8v8 M8 12l4-4 4 4 M12 16l-3 4 M12 16l3 4',
  panAction:'M3 10h13c0 5-2 8-6 8s-7-3-7-8z M16 11l6-3 M5 7h9',
  knifeAction:'M3 19l6-6 M9 13l10-10 2 2-6 10-4 1z M3 15l4 4',
  tongsAction:'M4 3l7 13 M20 3l-7 13 M11 16l1 5 1-5 M3 3l3-1 M18 2l3 1',
 });
 const decorateAction=(button,id,left='')=>{
  const n=id.toLowerCase().replace(/^chr_/,'').replace(/[\s.·-]+/g,'_');
  const size=/pet_(xs|s|m|l|xl)$/.exec(n)?.[1];
  const hand=/_(r|l)$/.exec(n)?.[1];
  const words=n.split('_');
  const phase=['perfect','break','hit','forward','backward','left','right','front','sweep','dash','line','cone','arc','self','other','gesture','point','attack','overload','recall','long','forced','draw','sheathe','miss','throw','catch','cast','wait','reel','move','block','guard','idle','ranged','jump','run','shot','whirl'].find(word=>words.includes(word));
  const phaseMarks={perfect:'✪',front:'↑',forward:'⇧',backward:'↓',sweep:'↔',dash:'➜',line:'→',cone:'⋰',arc:'⌒',ranged:'→',throw:'↗',catch:'↙',cast:'↗',wait:'Ⅱ',reel:'↶',idle:'·',move:'→',block:'■',guard:'■',left:'←',right:'→',self:'●',other:'◉',gesture:'✦',point:'☞',attack:'⚔',overload:'✧',recall:'↶',long:'◷',forced:'!',draw:'↗',sheathe:'↙',hit:'✦',break:'⚡',miss:'◇',jump:'↑',run:'»',shot:'→',whirl:'↻'};
  const main=size?{xs:'¹',s:'²',m:'³',l:'⁴',xl:'⁵'}[size]:phaseMarks[phase];
  const secondary=hand?hand.toUpperCase():left?(left.includes('Shield')?'⬟':'Ⅱ'):/_1h(?:_|$)/.test(n)?'¹':/_2h(?:_|$)/.test(n)?'²':/crouch/.test(n)?'▂':/defeated/.test(n)?'×':/roll_to_standing/.test(n)?'↑':/run_to_jump/.test(n)?'↑':/run_to_standing/.test(n)?'Ⅱ':/roen.*idle/.test(n)?'◦':null;
  for(const [mark,position] of [[main,'action-phase'],[secondary,'action-detail']])if(mark){
   const badge=document.createElement('span');badge.className=position;badge.setAttribute('aria-hidden','true');badge.textContent=mark;button.append(badge);
  }
 };
 const iconFor=(id,group,equipment='')=>{
  const n=(equipment+' '+id).toLowerCase();
  if(/fishingnet/.test(n))return 'netAction';
  if(/basket/.test(n))return 'basketAction';
  if(/fish/.test(n))return 'fishAction';
  if(/woodaxe/.test(n))return 'axeAction';
  if(/forgetongs/.test(n))return 'tongsAction';
  if(/fryingpan/.test(n))return 'panAction';
  if(/chefknife/.test(n))return 'knifeAction';
  if(/cook|ladle|frying|chef/.test(n))return 'potAction';
  if(/mine|pickaxe/.test(n))return 'pickAction';
  if(/craft|forge|hammer/.test(n))return 'hammerAction';
  if(/trap/.test(n))return 'trapAction';
  if(/gather|forage/.test(n))return 'gatherAction';
  if(/field_deploy/.test(n))return 'tentAction';
  if(/revive/.test(n))return 'reviveAction';
  if(/handbook/.test(n))return 'bookAction';
  if(/backpack/.test(n))return 'bagAction';
  if(/pet_/.test(n))return 'petAction';
  if(/talk|command/.test(n))return 'talkAction';
  if(/summon|recall/.test(n))return 'summonAction';
  if(/pickup/.test(n))return 'pickupAction';
  if(/interact/.test(n))return 'interactAction';
  if(/item_use/.test(n))return 'potionAction';
  if(/throw_card/.test(n))return 'cardAction';
  if(/throw_bead/.test(n))return 'beadAction';
  if(/throw_cube/.test(n))return 'cubeAction';
  if(/climb/.test(n))return 'climbAction';
  if(/dive/.test(n))return 'diveAction';
  if(/swim/.test(n))return 'swimAction';
  if(/fly|glide/.test(n))return 'flyAction';
  if(/mount/.test(n))return 'mountAction';
  if(/victory/.test(n))return 'victoryAction';
  if(/hit_react/.test(n))return 'hitAction';
  if(/knockdown|defeated/.test(n))return 'downAction';
  if(/getup/.test(n))return 'getupAction';
  if(/moveset/.test(n))return 'switchAction';
  if(/weapon_draw|weapon_sheathe/.test(n))return 'drawAction';
  if(/stagger/.test(n))return 'staggerAction';
  if(/war_banner/.test(n))return 'bannerAction';
  if(/walk/.test(n))return 'walk';if(/run/.test(n))return 'run';
  if(/jump/.test(n))return 'jump';if(/roll|dodge/.test(n))return 'roll';
  if(/squat|crouch/.test(n))return 'squat';
  if(/block|guard/.test(n) && !/wpn_|atk_/.test(n))return 'guardAction';
  if(/boomerang/.test(n))return 'orbit';
  if(/scythe|sickle/.test(n))return 'scytheAction';
  if(/spear|harpoon/.test(n))return 'spearAction';
  if(/dagger/.test(n))return 'daggerAction';
  if(/axe|woodaxe/.test(n))return 'axeAction';
  if(/sword/.test(n))return 'swordAction';
  if(/cannon/.test(n))return 'cannonAction';
  if(/blowgun/.test(n))return 'blowgunAction';
  if(/sling/.test(n))return 'slingAction';
  if(/bow/.test(n))return 'bowAction';
  if(/staff|wand/.test(n))return 'staffAction';
  if(/unarmed|fist/.test(n))return 'fistAction';
  if(/target/.test(n))return 'targetAction';
  if(/idle_art|roen.*idle/.test(n))return 'emptyAction';
  if(/ranged|cast|sup_/.test(n))return 'castAction';
  if(group.includes('探險'))return 'exploreAction';
  if(group==='道具動作')return 'itemAction';
  if(group==='雙持單手武器')return 'dualAction';
  if(group==='單手武器＋盾')return 'shieldAction';
  if(/atk|wpn/.test(n))return 'strikeAction';
  return 'idle';
 };
 let clipKeys=[], sharedAction=null, sharedControls=null;
 const originalSelectMotion=selectMotion;
 selectMotion=id=>{
  if(!window.choosingGear){
   const name=id.startsWith('clip:')?id.slice(id.indexOf(':',5)+1):id;
   sharedAction={type:id.startsWith('clip:')?'clip':'motion',value:name};
  }
  return originalSelectMotion(id);
 };
 const renderClips=()=>{
  for(const {items} of groups.values())items.replaceChildren();
  for(const [i,row] of window.tryRows.entries())for(const groupName of classify(row[1],row[3],row[4])){
   const group=groups.get(groupName),buttonId='gear39-'+i+'-'+groups.get(groupName).items.id;
   iconButton(group.items.id,buttonId,row[0]+' · '+row[2],iconFor(row[1],groupName,row[3]||''),()=>{
    if(!window.inFitting){$('info').textContent='請先選擇支援試裝的角色版本';return}
    sharedAction={type:'row',value:i};window.tryMotion(i).catch(fail);
   },false);
   decorateAction(buttons[buttonId],row[1],row[4]||'');
  }
  clipKeys=[...$('clipSelect').options].filter(o=>o.value).map(o=>o.value);
  for(const [i,key] of clipKeys.entries()){
   const option=[...$('clipSelect').options].find(o=>o.value===key);
   const id=key.slice(key.indexOf(':',5)+1);
   for(const groupName of classify(id)){
    const group=groups.get(groupName),buttonId='clip39-'+i+'-'+group.items.id;
    iconButton(group.items.id,buttonId,option.textContent,iconFor(id,groupName),()=>{sharedAction={type:'clip',value:id};selectMotion(key)},false);
    decorateAction(buttons[buttonId],id);
   }
  }
  for(const {box,items} of groups.values())box.hidden=!items.children.length;
  syncClipButtons();
 };
 const syncClipButtons=()=>{
  for(const button of clipPanel.querySelectorAll('button')){
   const match=/^(clip|gear)39-(\d+)-/.exec(button.dataset.action);
   if(match)button.setAttribute('aria-pressed',String(match[1]==='clip'?(!window.trial&&state.motion===clipKeys[Number(match[2])]):window.trial?.i===Number(match[2])));
  }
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
  restoreView(currentKey);state.motion='idle';
  if(sharedControls)Object.assign(state,sharedControls);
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
 const attachTip=button=>{
  const label=button.title||button.getAttribute('aria-label');
  if(!label||button.dataset.action)return;
  button.removeAttribute('title');button.setAttribute('aria-label',label);
  const show=()=>{tooltip.textContent=label;tooltip.hidden=false;const r=button.getBoundingClientRect();tooltip.style.left=Math.max(4,Math.min(r.left,innerWidth-tooltip.offsetWidth-4))+'px';tooltip.style.top=(r.bottom+tooltip.offsetHeight+8<innerHeight?r.bottom+5:r.top-tooltip.offsetHeight-5)+'px'};
  for(const event of ['pointerenter','focus'])button.addEventListener(event,show);
  for(const event of ['pointerleave','blur','click'])button.addEventListener(event,()=>{tooltip.hidden=true});
 };
 for(const button of document.querySelectorAll('#strip button,#lab button'))attachTip(button);
 const footer=gear.querySelector('footer');
 if(footer){const help=document.createElement('button');help.type='button';help.textContent='?';help.title=footer.textContent;footer.replaceWith(help);attachTip(help)}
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
 window.openRoom=async()=>{
  const selection=sharedAction;
  if(asset)sharedControls={part:state.part,layer:state.layer,orbit:state.orbit};
  await start();
  if(selection?.type==='row')await window.tryMotion(selection.value);
  else if(selection?.type==='motion')selectMotion(selection.value);
  else if(selection?.type==='clip'){
   const key=[...asset.actualClips.keys()].find(k=>k.slice(k.indexOf(':',5)+1)===selection.value);
   if(key)selectMotion(key);
   else $('info').textContent='此角色沒有先前選取的動作';
  }
  sharedAction=selection;updateVersions();syncClipButtons();
 };
 const chooseGear=window.tryMotion;
 window.tryMotion=async i=>{await chooseGear(i);syncClipButtons()};
 inspect();focus='model';updateSplit();
 const explicit=embedded||requestedSubject||requestedVersion;
 if(explicit){focus='';updateSplit()}
 else window.openRoom().catch(fail);
 if(explicit)loadSources();
})();
