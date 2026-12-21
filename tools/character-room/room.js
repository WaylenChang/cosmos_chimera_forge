"use strict";
(()=>{
 const hero=$('hero'), lod=$('lod'), rack=$('rack'), lab=$('lab');
 defaults.motion='walk';
 document.title='角色動作試裝室';
 lab.querySelector('small').remove();
 $('rev').hidden=true;
 // Keep the standalone viewer's composite sheet out of the directional controls.
 delete referenceViews.turnaround;
 buttons['view-turnaround'].remove();
 delete buttons['view-turnaround'];
 const angles={front:0,oblique:Math.PI/4,side:Math.PI/2,back:Math.PI};
 const releaseCloseUp=$('face').onclick;
 function aim(id){
  releaseCloseUp();
  state.orbit=false;alignedCamera=true;
  yaw=angles[id]-.27;pitch=-.10;
  updateControls();rememberView();
 }
 for(const id of Object.keys(angles))buttons['view-'+id].addEventListener('click',()=>aim(id));
 for(const [button,id] of [['face','front'],['side','side']]){
  $(button).onclick=()=>{
   if(refs[id])buttons['view-'+id].click();
   else aim(id);
  };
 }
 const roles=Array.from(hero.options,o=>o.value);
 const drawer=document.createElement('div'), gear=document.createElement('div');
 drawer.id='details39';gear.id='gear39';
 for(const node of [...rack.children])gear.append(node);
 rack.append(gear,drawer);
 const fail=e=>{$('info').textContent=e.message;console.error(e)};
 let sourcesReady;
 const loadSources=()=>sourcesReady??=initializeSources().catch(fail);
 const inspect=()=>{gear.hidden=true;loadSources()};
 const tabs=document.createElement('div');
 tabs.id='tabs39';tabs.setAttribute('role','tablist');tabs.setAttribute('aria-label','試裝設定');
 const panels=['動作','換裝'].map((title,i)=>{
  const panel=document.createElement('div'),tab=document.createElement('button');
  panel.id='roomPanel'+i;tab.id='roomTab'+i;tab.textContent=title;
  panel.setAttribute('role','tabpanel');panel.setAttribute('aria-labelledby',tab.id);
  tab.setAttribute('role','tab');tab.setAttribute('aria-controls',panel.id);
  tab.onclick=()=>activate(i);
  tab.onkeydown=e=>{
   const next={ArrowRight:1-i,ArrowLeft:1-i,Home:0,End:1}[e.key];
   if(next===undefined)return;
   e.preventDefault();activate(next);tabs.children[next].focus();
  };
  tabs.append(tab);rack.append(panel);
  return panel;
 });
 function activate(index){
  panels.forEach((panel,i)=>{
   panel.hidden=i!==index;
   tabs.children[i].setAttribute('aria-selected',String(i===index));
   tabs.children[i].tabIndex=i===index?0:-1;
  });
  rack.scrollTop=0;
 }
 const [motionPanel,outfitPanel]=panels;
 outfitPanel.append(drawer);
 rack.prepend(tabs);activate(0);
 const section=(container,title,...ids)=>{
  const h=document.createElement('h3');h.textContent=title;container.append(h,...ids.map($));
 };
 lab.insertBefore($('sourceTools'),$('rev'));
 $('hero').hidden=true;lod.hidden=true;
 $('strip').append($('parts'));
 section(drawer,'分層與換裝','layers','wardrobeTools');
 section(motionPanel,'基礎動作','motions');
 section(motionPanel,'鏡頭','cameraTools');
 const clipPanel=document.createElement('div');clipPanel.id='clipButtons39';
 motionPanel.append(gear,clipPanel);
 $('clipTools').hidden=true;
 $('groups').hidden=true;$('choices').hidden=true;
 // Use one primary category per action. Equipment variants remain separate.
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
  if(/^(mine|craft|cook|gather|fish|trap_place)/.test(id))return categories[0];
  if(/^(field_deploy|backpack_open|handbook_open|interact|pet_|talk_|revive|climb_|dive_|fly_|glide|mount_|sneak_|swim_|crouch_move)/.test(id))return categories[1];
  if(/^(item_|throw_)/.test(id))return '道具動作';
  if(/^(summon|recall|command)/.test(id))return '戰鬥動作';
  if(left)return left.includes('Shield')?'單手武器＋盾':'雙持單手武器';
  if(['Greatsword','Spear','MagicStaff','Scythe'].includes(right))return '雙手武器';
  const action=actions.get(id);
  if(action?.dist==='melee')return '招式 · 近距離';
  if(action?.dist==='ranged')return '招式 · 遠距離';
  const grips=action?.grips;
  if(grips?.length===1&&gripNames[grips[0]])return gripNames[grips[0]];
  return '戰鬥動作';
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
  // Leaving a fitted variant of the same clip must also release its attachments.
  if(window.trial&&!window.choosingGear&&state.motion===id)state.motion='switching';
  return originalSelectMotion(id);
 };
 const renderClips=()=>{
  for(const {items} of groups.values())items.replaceChildren();
  for(const id of Object.keys(buttons))if(/^(gear|clip)39-/.test(id))delete buttons[id];
  const basic=new Set(Object.values(asset?.clips||{}).filter(Boolean));
  if(window.inFitting)for(const [i,row] of window.tryRows.entries()){
   if(!row[3]&&!row[5]&&asset?.clips[row[1]])continue;
   const groupName=classify(row[1],row[3],row[4]);
   const group=groups.get(groupName),buttonId='gear39-'+i+'-'+groups.get(groupName).items.id;
   iconButton(group.items.id,buttonId,row[0]+' · '+row[2],iconFor(row[1],groupName,row[3]||''),()=>{
    if(!window.inFitting){$('info').textContent='請先選擇支援試裝的角色版本';return}
    sharedAction={type:'row',value:i};window.tryMotion(i).catch(fail);
   },false);
   decorateAction(buttons[buttonId],row[1],row[4]||'');
  }
  const clipOptions=[...$('clipSelect').options].filter(o=>o.value);
  clipKeys=clipOptions.map(o=>o.value);
  for(const [i,key] of clipKeys.entries()){
   const option=clipOptions[i];
   const id=key.slice(key.indexOf(':',5)+1);
   if(basic.has(asset?.actualClips.get(key)))continue;
   const groupName=classify(id);
   const group=groups.get(groupName),buttonId='clip39-'+i+'-'+group.items.id;
   iconButton(group.items.id,buttonId,option.textContent,iconFor(id,groupName),()=>{sharedAction={type:'clip',value:id};selectMotion(key)},false);
   decorateAction(buttons[buttonId],id);
  }
  for(const {box,items} of groups.values())box.hidden=!items.children.length;
  syncClipButtons();
 };
 const syncClipButtons=()=>{
  gear.hidden=!window.trial;
  $('avoid').closest('label').hidden=!window.trial?.items.some(item=>item.type?.endsWith('Shield'));
  for(const id of ['hand','leftHand','hide'])$(id).hidden=!window.trial;
  if(window.trial||asset?.actualClips.has(state.motion)){
   const clip=asset.actualClips.get(state.motion);
   for(const [id,basic] of Object.entries(asset.clips))
    buttons['motion-'+id].setAttribute('aria-pressed',String(!window.trial&&!!clip&&clip===basic));
  }
  for(const button of clipPanel.querySelectorAll('button')){
   const match=/^(clip|gear)39-(\d+)-/.exec(button.dataset.action);
   if(match)button.setAttribute('aria-pressed',String(match[1]==='clip'?(!window.trial&&state.motion===clipKeys[Number(match[2])]):window.trial?.i===Number(match[2])));
  }
 };
 const originalControls=updateControls;
 updateControls=()=>{originalControls();syncClipButtons()};
 new MutationObserver(renderClips).observe($('clipSelect'),{childList:true,subtree:true});
 renderClips();
 const splitBtn=buttons['split-model'];
 splitBtn.id='compare39';splitBtn.textContent='2D 對照';
 lab.insertBefore(splitBtn,lab.querySelector('a'));
 const hair=document.createElement('label');
 hair.innerHTML='<input type="checkbox" id="hair39" checked> 髮束動態';
 drawer.append(hair);
 const savedSplit=updateSplit;
 updateSplit=()=>{savedSplit();setButton('split-model','2D 對照',focus!=='model')};
 const references=k=>{
  const name='chr_protagonist_'+k;
  if(roomRefs.has(name))return roomRefs.get(name);
  const views=['01_portrait_front','01_portrait_3quarter','01_portrait_side','01_portrait_back'];
  return views.map(tag=>({path:'characters/'+name+'/'+name+'_'+tag+'.png',origin:'drive'}));
 };
 const items=()=>roles.flatMap(role=>['','_LOD1'].map(s=>({subject:'chr_protagonist_'+role,version:'motion39'+s.toLowerCase(),path:role+s+'.glb',roomRole:role,lod:s,references:references(role)})));
 const roomRefs=new Map();
 window.roomSources=candidates=>{
  for(const item of candidates)if(item.version==='astra_fit'&&item.references?.length)
   roomRefs.set(item.subject,item.references);
  return [...items(),...candidates];
 };
 localSources=items();
 const id=(k,s)=>'local:chr_protagonist_'+k+':motion39'+s.toLowerCase();
 const clipKey=name=>[...asset.actualClips].find(([,clip])=>clip.name===name)?.[0];
 const buildRoomViews=buildViews;
 buildViews=()=>{
  // Resolve the session choice against the new model before its first frame.
  if(asset&&!views.length&&!window.inFitting&&(sharedAction||currentKey.endsWith(':astra_fit'))){
   const motion=sharedAction?.type==='clip'?clipKey(sharedAction.value):
    sharedAction?.type==='motion'?sharedAction.value:defaults.motion;
   if(asset.clips[motion]||asset.actualClips.has(motion)||motion==='quad')state.motion=motion;
   else{
    if(asset.clips[defaults.motion])state.motion=defaults.motion;
    $('info').textContent='此角色沒有先前選取的動作';
   }
  }
  return buildRoomViews();
 };
 window.enterRoom=k=>{
  window.inFitting=true;currentKey=id(k,lod.value);
  restoreView(currentKey);state.motion=defaults.motion;
  if(sharedControls)Object.assign(state,sharedControls);
  selectedSubject='chr_protagonist_'+k;updateVersions();
  baseReferences=localReferences({references:references(k)},39);const revision=++fileRevision;useLocalImages([]);
  storedFiles('references:'+currentKey).then(x=>{if(x&&revision===fileRevision)useLocalImages(x)});
  sourceNote('本機候選');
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
  $('info').textContent='展示台';
  return false;
 };
 const previous=window.leaveGear;
 window.leaveGear=()=>{
  if(window.trial)gear.dataset.row=window.trial.i;
  previous();
  $('measure').textContent='';$('contact').textContent='';$('warnings').textContent='';
  $('info').textContent='展示台';
 };
 const strip=$('strip'),player=document.createElement('section');
 player.id='player';player.setAttribute('aria-label','動作播放器');
 strip.before(player);
 const controls=document.createElement('div');
 controls.id='transport';
 player.append(controls,strip);
 const pause=$('pause'),replay=$('again'),seek=$('seekTime');
 const elapsed=document.createElement('span');
 elapsed.id='elapsed';
 const speed=document.createElement('select');
 speed.id='playRate';speed.setAttribute('aria-label','播放速度');
 for(const rate of [.1,.25,.5,.75,1,1.25,1.5,2,3,4])speed.add(new Option(rate+'×',String(rate)));
 speed.value='1';
 const makeButton=(id,symbol,label,click)=>{
  const button=document.createElement('button');
  button.id=id;button.textContent=symbol;button.title=label;button.setAttribute('aria-label',label);
  button.onclick=click;
  return button;
 };
 const loop=makeButton('loop','循環','循環播放（L）',()=>{
  loop.setAttribute('aria-pressed',String(loop.getAttribute('aria-pressed')!=='true'));
 });
 loop.setAttribute('aria-pressed','true');
 function timing(){
  const view=views.find(v=>v.clip?.duration>0);
  if(!view)return null;
  const {clip}=view;
  // Match the fitting bridge, motion lead-in and recovery used by the sampler.
  const start=(view.leadIn||0)+(view.bridge ? .2 : 0);
  const duration=!asset.cycles&&view.id==='squat'&&clip.name.toLowerCase()==='chr_getup'?2.8:clip.duration;
  const period=duration+(asset.cycles&&!asset.cycles.has(clip.name)?2*recoverySeconds:0);
  const local=Math.max(0,clock-start);
  const position=Math.min(duration,local%period);
  return {duration,position,base:start+Math.floor(local/period)*period};
 }
 function setPaused(value){
  window.freeze=value;previousFrame=0;
  pause.textContent=value?'▶':'Ⅱ';
  pause.title=value?'播放（空白鍵或 K）':'暫停（空白鍵或 K）';
  pause.setAttribute('aria-label',pause.title);
 }
 function goTo(seconds){
  const t=timing();if(!t)return;
  setPaused(true);
  // A periodic clip samples zero at its exact endpoint.
  clock=t.base+clamp(seconds,0,Math.max(0,t.duration-.000001));
  refreshPlayer();
 }
 function step(delta){
  const t=timing();if(t)goTo(t.position+delta);
 }
 function changeRate(delta){
  speed.selectedIndex=clamp(speed.selectedIndex+delta,0,speed.options.length-1);
 }
 const prev=makeButton('previousFrame','❮','後退 1/30 秒（,）',()=>step(-1/30));
 const next=makeButton('nextFrame','❯','前進 1/30 秒（.）',()=>step(1/30));
 const slower=makeButton('slower','−','減速（[）',()=>changeRate(-1));
 const faster=makeButton('faster','＋','加速（]）',()=>changeRate(1));
 replay.title='從頭播放（R）';replay.setAttribute('aria-label',replay.title);replay.textContent='↻';
 replay.onclick=()=>{clock=0;setPaused(false);refreshPlayer()};
 pause.onclick=()=>{
  const t=timing();
  if(window.freeze&&t&&t.duration-t.position<.00001)clock=0;
  setPaused(!window.freeze);
 };
 seek.title='拖曳定位後暫停，左右方向鍵前後移動 0.25 秒';
 seek.setAttribute('aria-label','播放進度，拖曳後暫停');
 seek.oninput=()=>{const t=timing();if(t)goTo(Number(seek.value)*t.duration/1000)};
 controls.append(replay,prev,pause,next,seek,elapsed,slower,speed,faster,loop);
 gear.querySelector('.timebar').remove();
 setPaused(Boolean(window.freeze));
 const fmt=value=>value.toFixed(2);
 function refreshPlayer(){
  const t=timing(),disabled=!t;
  for(const button of [pause,replay,prev,next,seek])if(button.disabled!==disabled)button.disabled=disabled;
  seek.value=t?Math.round(1000*t.position/t.duration):0;
  const label=t?fmt(t.position)+' / '+fmt(t.duration)+' s':'靜態';
  if(elapsed.textContent!==label){
   elapsed.textContent=label;
   seek.setAttribute('aria-valuetext',label);
  }
  const hint=views.length>1?'四格共用時鐘，進度以第一個有效動作為準':'目前時間／動作長度';
  if(elapsed.title!==hint)elapsed.title=hint;
 }
 advancePlayback=seconds=>{
  const delta=seconds*Number(speed.value);
  if(loop.getAttribute('aria-pressed')==='true')return delta;
  const t=timing();
  if(!t)return delta;
  const remaining=Math.max(0,t.base+t.duration-.000001-clock);
  if(delta<remaining)return delta;
  setPaused(true);
  return remaining;
 };
 updatePlayback=refreshPlayer;
 const fit=window.fitFrame;
 window.fitFrame=(v,t)=>{
  if(window.trial?.v!==v)return;
  fit(v,t);
  // Retain cadence and travel speed without duplicating the transport clock.
  const measure=$('measure');
  measure.textContent=measure.textContent.replace(/(?:　)?[\d.]+ \/ [\d.]+ s$/,'');
 };
 refreshPlayer();
 document.addEventListener('keydown',e=>{
  if(e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||e.isComposing||
     e.target.isContentEditable||!(e.target instanceof Element))return;
  if(e.target!==seek&&e.target.closest('input,select,textarea,[role="tab"],[role="separator"]'))return;
  if(e.code==='Space'&&e.target.closest('button:focus-visible,a'))return;
  const shortcuts={Space:pause,KeyK:pause,KeyR:replay,Comma:prev,Period:next,BracketLeft:slower,BracketRight:faster,KeyL:loop};
  const command=shortcuts[e.code];
  if(command){
   e.preventDefault();
   if(!e.repeat||[prev,next,slower,faster].includes(command))command.click();
  }else if(e.code==='ArrowLeft'||e.code==='ArrowRight'){
   e.preventDefault();step(e.code==='ArrowLeft'?-.25:.25);
  }
 });
 for(const [key,label] of Object.entries({hand:'觀察右手',leftHand:'觀察左手',side:'側面',face:'正面',hide:'顯示／隱藏道具'})){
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
 const syncNames=updateVersions;
 updateVersions=()=>{
  syncNames();
  for(const o of character.options){
   const role=roles.indexOf(o.value.replace('chr_protagonist_',''));
   if(role>=0)o.textContent=hero.options[role].textContent;
  }
  for(const o of version.options){
   const v=options.get(o.value);
   if(v?.roomRole)o.textContent=v.lod?'第 39 輪 · LOD1':'第 39 輪 · 主版';
  }
 };
 const start=window.openRoom;
 window.openRoom=async()=>{
  const selection=sharedAction||{type:'motion',value:defaults.motion};
  if(asset)sharedControls={part:state.part,layer:state.layer,orbit:state.orbit};
  await start();
  if(selection?.type==='row')await window.tryMotion(selection.value);
  else if(selection?.type==='motion')selectMotion(selection.value);
  else if(selection?.type==='clip'){
   const key=clipKey(selection.value);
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
