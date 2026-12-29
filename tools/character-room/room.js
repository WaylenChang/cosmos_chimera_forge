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
 // Order the most specific stems first. Only the mounted player's table can
 // disambiguate legacy attack IDs shared by several weapon families.
 const grips=['雙手','雙持','單手＋盾'];
 const ranges=new Map([
  ['近戰武器',[
   [0,'大劍',/^sword_2h/,'greatBlade'],[0,'長斧',/^axe_2h/,'axeAction'],[0,'重錘',/^axe_hammer/,'hammerAction'],
   [0,'大鐮',/^scythe/,'scytheAction'],[0,'通用近戰',/^(?:melee_(?!.*_[lr]$)|dash$)/,'strikeAction'],
   [1,'雙持近戰',/^(?:dual(?:_|$)|(?:melee|dash).*_[lr]$)/,'pairedBlade'],
   [2,'劍盾',/^sword_shield/,'pairSword'],[2,'斧盾',/^axe_1h/,'pairAxe'],[2,'單手劍',/^sword_1h/,'swordAction'],
   [2,'短刃',/^dagger_wand_1h(?!_ranged)/,'daggerAction'],[3,'徒手',/^unarmed(?:_|$)/,'fistAction'],
  ]],
  ['中距離',[
   [0,'長槍',/^spear_/,'spearAction'],[0,'軍旗',/^banner_/,'bannerAction'],[0,'法杖',/^staff_/,'staffAction'],[0,'魚叉',/^harpoon/,'harpoon'],
   // In the fitting player the right hand holds the blade and the left casts the chain.
   [1,'鎖鐮（右鐮、左鏈）',/^sickle_chain/,'chainBlade'],[2,'回力鏢',/^boomerang/,'boomerang'],[2,'投石索',/^sling/,'slingAction'],
  ]],
  ['遠距離',[
   [0,'弓直射',/^bow_line/,'bowAction'],[0,'弓扇射',/^bow_cone/,'bowFan'],[0,'弓曲射',/^bow_arc/,'bowArc'],[0,'弓弩',/^bow_/,'bowAction'],
   [0,'衝鋒槍',/^smg/,'smg'],[0,'精確射手步槍',/^marksman/,'marksman'],[0,'狙擊槍',/^sniper/,'sniper'],
   [0,'火箭筒',/^rocket_launcher/,'rocketAction'],[0,'機槍',/^cannon_2h_line_/,'cannonAction'],
   [0,'雙管霰彈槍',/^cannon_2h_cone_/,'heavyScatter'],[0,'重型榴彈發射器',/^cannon_2h_arc_/,'heavyGrenade'],
   [0,'重砲',/^cannon_/,'cannonAction'],[0,'吹箭',/^blowgun/,'blowgunAction'],[0,'定點爆破',/^burst_target/,'targetAction'],[0,'裝填',/^reload_/,'longGun'],
   [1,'雙持左直射',/^ranged_line_l/,'pairedGun'],[1,'雙持右直射',/^ranged_line_r/,'pairedGun'],
   [1,'雙持左散射',/^ranged_cone_l/,'pairedScatter'],[1,'雙持右散射',/^ranged_cone_r/,'pairedScatter'],
   [1,'雙持左曲射',/^ranged_arc_l/,'pairedArc'],[1,'雙持右曲射',/^ranged_arc_r/,'pairedArc'],
   [0,'步槍',/^ranged_line/,'longGun'],[0,'霰彈槍',/^ranged_cone/,'shotgun'],[0,'榴彈發射器',/^ranged_arc/,'grenade'],
   [2,'手槍',/^dagger_wand_1h_ranged/,'gunAction'],[2,'左輪手槍',/^revolver/,'revolver'],
  ]],
 ]);
 const ns='http://www.w3.org/2000/svg';
 const mainTabs=[
  ['動作','M15 4a2 2 0 1 1 4 0 2 2 0 1 1-4 0 M4 11l3-4 6 1 3 5 5-1 M13 8l-3 7 5 2-1 5 M10 15l-3 5H2'],
  ['換裝','M8 3a4 4 0 0 0 8 0l6 3-2 6-3-1v10H7V11l-3 1-2-6z'],
  ['組合動作','M3 5h17M3 11h9M3 17h7M15 11l7 5-7 5z'],
 ];
 const panels=mainTabs.map(([title,d],i)=>{
  const panel=document.createElement('div'),tab=document.createElement('button');
  panel.id='roomPanel'+i;tab.id='roomTab'+i;tab.setAttribute('aria-label',title);
  const svg=document.createElementNS(ns,'svg'),path=document.createElementNS(ns,'path');
  svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');
  path.setAttribute('d',d);svg.append(path);tab.append(svg);
  panel.setAttribute('role','tabpanel');panel.setAttribute('aria-labelledby',tab.id);
  tab.setAttribute('role','tab');tab.setAttribute('aria-controls',panel.id);
  tab.onclick=()=>activate(i);
  tab.onkeydown=e=>{
   const next={ArrowRight:(i+1)%panels.length,ArrowLeft:(i+panels.length-1)%panels.length,Home:0,End:panels.length-1}[e.key];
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
 // A viewer-scoped cookie follows the browser across local stage ports.
 const foldKey='cosmosRoomFoldsV1=';
 const expanded=new Set();
 try{
  const value=document.cookie.split('; ').find(pair=>pair.startsWith(foldKey));
  if(value)for(const id of decodeURIComponent(value.slice(foldKey.length)).split('|'))if(id)expanded.add(id);
 }catch{} // Keep in-memory preferences when browser storage is disabled.
 function fold(container,title,...nodes){
  const box=document.createElement('details'),heading=document.createElement('summary');
  box.className='motionFold';
  const parent=container.closest('details[data-fold]');
  const id=parent?parent.dataset.fold+'/'+title:(container.id==='comboPicker'?'combo/':'motion/')+title;
  box.dataset.fold=id;
  box.open=expanded.has(id);
  box.ontoggle=()=>{
   if(!box.isConnected||box.open===expanded.has(id))return;
   if(box.open)expanded.add(id);else expanded.delete(id);
   try{
    document.cookie=foldKey+encodeURIComponent([...expanded].join('|'))+
     '; Path=/character-skill-demo.html; Max-Age=31536000; SameSite=Strict';
   }catch{}
  };
  heading.textContent=title;
  box.append(heading,...nodes);container.append(box);
  return box;
 }
 const adventure='不持武探險';
 fold(motionPanel,'鏡頭',$('cameraTools'));
 const clipPanel=document.createElement('div');clipPanel.id='clipButtons39';
 motionPanel.append(gear,clipPanel);
 $('clipTools').hidden=true;
 $('groups').hidden=true;$('choices').hidden=true;
 // One primary home per clip. Equipment trials are separate mount choices.
 const library={
  [adventure]:{
   idle_long:'長待機',walk_bwd:'後退',strafe_left:'左移',strafe_right:'右移',
   sprint_enter:'起跑',sprint:'衝刺',sprint_exit:'收步',
   turn90_l:'左90°',turn90_r:'右90°',turn180_l:'左180°',turn180_r:'右180°',
   turn_left_90:'左90°Ⅱ',turn_right_90:'右90°Ⅱ',turn_left_180:'左180°Ⅱ',turn_right_180:'右180°Ⅱ',

   crouch_enter:'蹲下',crouch_idle:'蹲姿',crouch_move:'蹲行',crouch_exit:'站起',
   crouch_roll:'蹲滾',crouch_jump:'蹲跳',crouch_block:'蹲防',sneak_idle:'潛伏',sneak_move:'潛行',

   jump_start:'起跳',jump_loop:'滯空',jump_land:'落地',land_heavy:'重落地',
   jump_forward:'前跳',jump_backward:'後跳',jump_left:'左跳',jump_right:'右跳',fall_freefall:'墜落',
   roll_dodge_backward:'後滾',roll_dodge_left:'左滾',roll_dodge_right:'右滾',dodge_miss:'閃避',

   climb_enter:'攀上',climb_idle:'攀停',climb_move:'攀移',climb_exit:'離壁',
   ledge_hang:'懸掛',ledge_climb_up:'翻上',vault_obstacle:'跨越',

   swim_idle:'浮水',swim_move:'游泳',dive_idle:'潛停',dive_move:'潛泳',fly_idle:'懸空',fly_move:'飛行',glide:'滑翔',mount_idle:'乘坐',mount_run:'騎行',
   backpack_open:'背包',handbook_open:'手冊',field_deploy:'佈署',trap_place:'設陷阱',
   throw_bead:'投珠',throw_card:'投卡',throw_cube:'投方塊',
  },
  '社交':{
   emote_greet:'招呼',emote_head_nod:'點頭',emote_no:'搖頭',talk_idle:'聆聽',talk_gesture:'交談',
   coop_pass_drink_a:'遞飲料',coop_pass_drink_b:'接飲料',victory:'勝利',

   sit_chair_enter:'入座',sit_chair_idle:'坐姿',sit_chair_talk:'坐談',sit_chair_exit:'離座',
   pet_xs:'撫摸XS',pet_s:'撫摸S',pet_m:'撫摸M',pet_l:'撫摸L',pet_xl:'撫摸XL',
   item_use_other:'給予',
  },
  '生活':{
   item_use_self:'自用',
   interact_pickup:'拾取',pickup_kneeling:'跪拾',pickup_table:'桌拾',putdown:'放下',

   gather_forage:'採集',gather_chop:'伐木',gather_dig:'挖掘',mine_pick:'採礦',farm_plant:'播種',craft_water:'澆水',
   craft_forge:'鍛造',craft_mix_alchemy:'調藥',cook_chop_prep:'切菜',cook_camp:'烹飪',
   fish_cast:'拋竿',fish_wait:'等魚',fish_reel:'收竿',fish_catch:'上魚',
  },
  '宙獸指令':{
   summon:'召喚',recall:'召回',command_point:'指定',command_attack:'進攻',command_overload:'超載',command_recall:'集合',
  },
  '防禦與受擊':{
   block:'格擋',perfect_block:'完美防',block_hit:'擋擊',guard_break:'破防',shield_break:'破盾',
   hit_react:'受擊',hit_shoulder_l:'左肩',hit_shoulder_r:'右肩',hit_knockback:'擊退',stagger:'踉蹌',knockdown:'倒地',defeated:'戰敗',
  },
  '支援與武器切換':{
   sup_self:'自援',sup_ally:'援護',sup_war_banner_plant:'插旗',revive_ally:'復甦',
   weapon_draw:'拔出',weapon_sheathe:'收起',moveset_switch:'切換',moveset_forced_switch:'強切',
  },
  '近戰與徒手':{
   atk_melee_front:'前斬',atk_melee_sweep:'橫掃',atk_melee_burst:'環擊',atk_dash:'突進',
   wpn_unarmed_fist_idle:'拳架',wpn_unarmed_fist_block:'拳防',atk_unarmed_fist_dash:'衝拳',atk_unarmed_fist_front:'直拳',atk_unarmed_fist_sweep:'旋拳',
  },
  '單手與劍盾':{
   wpn_sword_1h_idle:'持劍',wpn_sword_1h_block:'劍防',atk_sword_1h_front:'劍斬',atk_sword_1h_sweep:'劍掃',atk_sword_1h_dash:'劍刺',
   atk_sword_shield_guard_front:'盾刺',atk_sword_shield_guard_sweep:'盾掃',atk_sword_shield_guard_dash:'盾衝',
   wpn_axe_1h_idle:'持斧',wpn_axe_1h_block:'斧防',atk_axe_1h_front:'斧劈',atk_axe_1h_sweep:'斧掃',atk_axe_1h_dash:'斧衝',
   wpn_dagger_wand_1h_idle:'短刃架',wpn_dagger_wand_1h_block:'短刃防',atk_dagger_wand_1h_front:'連刺',atk_dagger_wand_1h_sweep:'弧斬',atk_dagger_wand_1h_ranged:'飛刃',
  },
  '雙手與長柄':{
   wpn_sword_2h_idle:'大劍架',wpn_sword_2h_block:'大劍防',atk_sword_2h_front:'大劍劈',atk_sword_2h_sweep:'大劍掃',atk_sword_2h_dash:'大劍衝',
   wpn_axe_hammer_2h_idle:'重斧架',wpn_axe_hammer_2h_block:'重斧防',atk_axe_hammer_2h_front:'重砸',atk_axe_hammer_2h_sweep:'重旋',atk_axe_hammer_2h_dash:'砸地',
   wpn_spear_2h_idle:'持槍',wpn_spear_2h_block:'槍防',atk_spear_2h_front:'槍刺',atk_spear_2h_sweep:'槍掃',atk_spear_2h_dash:'槍衝',atk_spear_2h_ranged:'擲槍',
   atk_scythe_reap:'鐮割',atk_sickle_chain_throw:'甩鏈',
  },
  '雙持':{
   atk_dash_l:'左突',atk_dash_r:'右突',atk_melee_front_l:'左斬',atk_melee_front_r:'右斬',atk_melee_sweep_l:'左掃',atk_melee_sweep_r:'右掃',
   atk_ranged_arc_l:'左拋',atk_ranged_arc_r:'右拋',atk_ranged_line_l:'左射',atk_ranged_line_r:'右射',atk_ranged_cone_l:'左散',atk_ranged_cone_r:'右散',
  },
  '弓弩':{
   wpn_bow_idle:'持弓',bow_notch:'搭箭',bow_2h_draw:'拉弓',bow_aim_idle:'瞄準',bow_2h_release:'放箭',
   atk_bow_line:'弓直射',atk_bow_arc:'弓曲射',atk_bow_cone:'弓扇射',
  },
  '槍械與重砲':{
   reload_2h:'裝填',atk_revolver_1h_line:'左輪',atk_smg_2h_line:'衝鋒槍',atk_marksman_2h_line:'精射槍',atk_sniper_2h_line:'狙擊槍',atk_rocket_launcher_2h_line:'火箭筒',
   wpn_cannon_2h_idle:'架砲',atk_cannon_2h_line:'砲直射',atk_cannon_2h_cone:'砲散射',atk_cannon_2h_arc:'砲曲射',
  },
  '射擊與爆破':{
   atk_ranged_line:'直射',atk_ranged_cone:'散射',atk_ranged_arc:'拋射',atk_burst_target:'定點爆',
   wpn_blowgun_idle:'持吹筒',atk_blowgun_shot:'吹箭',atk_boomerang_throw:'擲鏢',atk_boomerang_catch:'接鏢',atk_harpoon_reel:'收叉',atk_sling_whirl:'甩索',
  },
  '法杖':{wpn_staff_2h_idle:'持杖',atk_staff_2h_line:'直施',atk_staff_2h_arc:'弧施',atk_staff_2h_cone:'扇施'},
 };
 const basicNames={idle:'待機',walk:'走路',run:'跑步',jump:'跳躍',roll_dodge:'翻滾',getup:'起身'};
 const weapons=[...ranges].flatMap(([range,rows])=>rows.map(([grip,label,pattern,icon])=>({range,grip,label,pattern,icon})));
 // These generic IDs actually mount the sword and shield in the equipped room.
 const shieldClips=new Set(['chr_block','chr_perfect_block','chr_block_hit','chr_guard_break',
  'chr_shield_break','chr_crouch_block','chr_wpn_sword_1h_idle','chr_wpn_sword_1h_block']);
 const bareReactions=new Set(Object.keys(library['防禦與受擊']).map(id=>'chr_'+id).filter(name=>!shieldClips.has(name)));
 const aliases=new Map();
 const actionName=node=>node.dataset.clip||node.dataset.comboClip||node.value;
 const weaponAction=name=>window.armed803?.menu[name];
 function weaponFor(name){
  if(window.armed803&&bareReactions.has(name))return weapons.find(w=>w.grip===3);
  if(window.armed803&&shieldClips.has(name))return weapons.find(w=>w.label==='劍盾');
  if(!/^chr_(atk_|wpn_|adv_|def_|hit_|bow_|reload_)/.test(name))return;
  const row=weaponAction(name);
  // The equipped room also mounts these specific weapons on stationary shots.
  if(window.armed803&&/^chr_(?:atk_cannon_2h_(?:line|cone|arc)|wpn_cannon_2h_idle)$/.test(name)){
   const stem=name.startsWith('chr_wpn_')?'cannon_2h_line':name.slice(8);
   return weapons.find(w=>w.pattern.test(stem+'_'));
  }
  const id=row?.stem?row.stem+'_':aliases.get(name)||name.replace(/^chr_(?:(?:atk|wpn|adv|def|hit)_)?/,'');
  return weapons.find(weapon=>weapon.pattern.test(id));
 }
 function groupWeapons(nodes){
  const rows=new Map(weapons.map(weapon=>[weapon,[]]));
  for(const node of nodes){
   const weapon=weaponFor(actionName(node));
   if(weapon)rows.get(weapon).push(node);
  }
  return [...rows].filter(([,items])=>items.length);
 }
 const actionKinds=['移動','防禦','受擊','攻擊'];
 function actionKind(name){
  if(name.startsWith('chr_adv_'))return 0;
  if(shieldClips.has(name))return 1;
  if(bareReactions.has(name))return 2;
  if(/^chr_(?:wpn_|def_)/.test(name))return 1;
  return name.startsWith('chr_hit_')?2:3;
 }
 function arrangeWeapons(group,range){
  const rows=groupWeapons(group.children);
  if(!rows.length)return;
  const count=items=>items.filter(b=>!b.disabled).length+'/'+items.length;
  const names=range==='近戰武器'?[...grips,'徒手']:grips;
  for(const [grip,title] of names.entries()){
   const matching=rows.filter(([weapon])=>weapon.grip===grip);
   const all=matching.flatMap(([,items])=>items);
   const box=fold(group,title);
   box.classList.add('weaponGrip');
   box.dataset.grip=title;
   // Preserve the saved fold key while describing both actual loadouts.
   const heading=grip===2?(range==='近戰武器'?'單手／單手＋盾':'單手'):title;
   box.firstChild.textContent=heading+' · '+count(all);
   if(!all.length){
    const empty=document.createElement('small');
    empty.textContent='目前沒有此握法的動作';box.append(empty);
   }
   for(const [weapon,items] of matching){
    const section=title==='徒手'?box:fold(box,weapon.label);
    if(section!==box)section.firstChild.textContent=weapon.label+' · '+count(items);
    section.dataset.weapon=weapon.label;
    for(const [kind,label] of actionKinds.entries()){
     const buttons=items.filter(b=>actionKind(actionName(b))===kind);
     if(!buttons.length)continue;
     if(kind===0||kind===1){
      const order=kind===0?['walk','run','jump','roll']:['guard','block'];
      const rank=b=>{
       const name=actionName(b);
       const i=order.findIndex(s=>name.endsWith('_'+s));
       return name.startsWith('chr_wpn_')||i<0?order.length:i;
      };
      buttons.sort((a,b)=>rank(a)-rank(b));
     }
     const row=document.createElement('div'),caption=document.createElement('span');
     row.className='weaponRow';row.dataset.kind=label;
     row.setAttribute('role','group');row.setAttribute('aria-label',weapon.label+' · '+label);
     caption.textContent=label;
     row.append(caption,...buttons);section.append(row);
    }
   }
  }
 }
 // The stage attaches this picker asynchronously, after room.js has started.
 function mountWeaponMenu(){
  const menu=$('combat794-actions');
  if(!menu||clipPanel.contains(menu))return;
  // The equipped picker already has a weapon selector and action groups.
  if($('combat803-weapon'))return;
  const strip=menu.parentElement,selected=menu.value;
  const options=[...menu.querySelectorAll('optgroup option')];
  // Some stages reuse generic melee IDs for heavy weapons.
  for(const option of options){
   if(option.text.startsWith('重錘'))aliases.set(option.value,'axe_hammer');
   if(option.text.startsWith('長斧'))aliases.set(option.value,'axe_2h');
  }
  const byRange=new Map([...ranges.keys()].map(range=>[range,document.createElement('optgroup')]));
  for(const [weapon,items] of groupWeapons(options))byRange.get(weapon.range).append(...items);
  for(const group of [...menu.querySelectorAll('optgroup')])if(!group.children.length)group.remove();
  for(const [range,group] of byRange)if(group.children.length){
   group.label=range;menu.append(group);
  }
  menu.value=selected;
  const heading=strip.querySelector('h3');
  if(heading)heading.hidden=true;
  // Keep the stage's original controls shared across all open ranges.
  strip.classList.add('weaponPicker');
  clipPanel.querySelector('.weaponRange').before(strip);
 }
 const groups=new Map();
 const entries=new Map();
 for(const [title,items] of Object.entries(library)){
  for(const [id,label] of Object.entries(items))entries.set('chr_'+id,{title,label});
 }
 for(const {id,zh} of window.COSMI_CATALOG?.ACTIONS?.character||[]){
  if(!entries.has('chr_'+id)&&!basicNames[id])entries.set('chr_'+id,{title:'其他動作',label:zh});
 }
 for(const [name,{label}] of entries)if(!motionTranslations.has(name))motionTranslations.set(name,label);
 const titles=new Set();
 for(const [name,entry] of entries)if(!weaponFor(name))titles.add(entry.title);
 for(const title of [...ranges.keys(),'裝備試演','其他動作'])titles.add(title);
 for(const title of titles){
  const items=document.createElement('div');
  items.className='group';items.id='clipGroup39-'+groups.size;
  const box=fold(clipPanel,title,items);
  if(ranges.has(title))box.classList.add('weaponRange');
  if(title===adventure)box.insertBefore($('motions'),items);
  groups.set(title,{box,items,h:box.firstElementChild});
 }
 Object.assign(icons,{
  seatAction:'M5 3v12h14v-4H9V3z M7 15v6 M17 15v6',
  cupAction:'M5 7h14l-2 14H7z M6 12h12 M13 12l2-9h5',
  turnAction:'M6 20v-8a6 6 0 0 1 6-6h8 M16 2l4 4-4 4',
  landAction:'M12 3v13 M6 10l6 6 6-6 M3 20h18',
  gunAction:'M3 6h18v5H11l-3 9H4l2-9H3z M11 11v4h3v-4 M5 6V4',
  rocketAction:'M3 14L16 3l5 1-1 5L7 20z M6 12l5 5 M5 17l-3 4 5-1',
  scopeAction:'M4 12a8 8 0 1 0 16 0 8 8 0 1 0-16 0 M1 12h7 M16 12h7 M12 1v7 M12 16v7',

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
 // The large silhouette identifies the activity. A smaller contrasting
 // symbol indicates direction, timing or the object being acted on.
 const symbols={
  enter:'M1 6h8M5 2l4 4-4 4M11 1v10',exit:'M1 1v10M3 6h8M7 2l4 4-4 4',
  idle:'M4 2v8M8 2v8',move:'M1 2l4 4-4 4M7 2l4 4-4 4',
  start:'M6 11V1M2 5l4-4 4 4',loop:'M1 6a5 5 0 1 0 2-4M1 1v4h4',
  land:'M6 1v7M2 4l4 4 4-4M1 11h10',heavy:'M1 2l5 4 5-4M1 7l5 4 5-4',
  front:'M6 11V1M2 5l4-4 4 4',sweep:'M1 9Q6 0 11 9M6 9h5V4',
  dash:'M1 2l4 4-4 4M7 2l4 4-4 4',line:'M1 6h10M7 2l4 4-4 4',
  arc:'M1 10Q6 -5 11 10',cone:'M1 6l10-5v10z',block:'M1 2l5-1 5 1v4l-5 5-5-5z',
  left:'M11 6H1M5 2L1 6l4 4',right:'M1 6h10M7 2l4 4-4 4',
  backward:'M6 1v10M2 7l4 4 4-4',forward:'M6 11V1M2 5l4-4 4 4',
  double:'M2 9l4-6M6 9l4-6',long:'M1 6a5 5 0 1 0 10 0 5 5 0 1 0-10 0M6 3v3l2 1',
  break:'M8 1L3 6h6l-5 5',hit:'M6 1v10M1 6h10M2 2l8 8M2 10l8-8',
  miss:'M2 2l8 8M10 2l-8 8',perfect:'M1 6l3 4 7-8',burst:'M1 1l10 10M11 1L1 11M1 5V1h4M7 11h4V7',
  draw:'M1 11L11 1M4 1h7v7',sheathe:'M11 1L1 11M1 4v7h7',
  self:'M6 2a2 2 0 1 0 .1 0M2 11q4-8 8 0',other:'M1 6h10M7 2l4 4-4 4',
  ally:'M6 1v10M1 6h10',point:'M1 6h10M6 1v10M3 6a3 3 0 1 0 6 0 3 3 0 1 0-6 0',
  cast:'M2 10Q1 1 10 2M6 6l4-4-4-1',wait:'M4 1v10M8 1v10',
  reel:'M2 4a5 5 0 1 1 0 5M2 1v4h4',catch:'M1 6Q5 0 9 6Q5 12 1 6L1 3M9 6l2-3v6z',
  talk:'M1 1h10v7H6l-4 3V8H1z',water:'M6 1Q-2 11 6 11Q14 11 6 1',
  plant:'M6 11V6Q0 6 1 1Q6 1 6 6Q6 1 11 1Q11 6 6 6',
  kneeling:'M1 10h10M2 3h5l-3 5h6',table:'M1 4h10M3 4v6M9 4v6',
  notch:'M1 2l5 5 5-5M6 7v4',aim:'M1 6h10M6 1v10M3 6a3 3 0 1 0 6 0 3 3 0 1 0-6 0',
  release:'M1 6h10M7 2l4 4-4 4M1 2l3 4-3 4',ranged:'M1 10L11 2M6 2h5v5',
  pack:'M2 4h8v7H2zM4 4V1h4v3M4 8h4',
 };
 const modifiers={
  crouch_roll:'loop',crouch_jump:'start',sprint:'move',sprint_enter:'draw',sprint_exit:'land',
  emote_no:'miss',emote_head_nod:'backward',coop_pass_drink_a:'right',coop_pass_drink_b:'left',
  command_recall:'left',command_attack:'hit',command_overload:'break',recall:'sheathe',
  talk_gesture:'draw',putdown:'backward',fish_catch:'catch',gather_dig:'backward',
  moveset_forced_switch:'break',perfect_block:'perfect',guard_break:'break',defeated:'miss',
  hit_shoulder_l:'left',hit_shoulder_r:'right',hit_knockback:'backward',hit_react:'hit',
  sneak_idle:'long',sneak_move:'line',ledge_hang:'backward',ledge_climb_up:'start',
  vault_obstacle:'arc',fall_freefall:'backward',mount_run:'move',bow_aim_idle:'aim',
  atk_boomerang_throw:'draw',atk_boomerang_catch:'sheathe',atk_sickle_chain_throw:'line',
  reload_2h:'loop',atk_sniper_2h_line:'point',atk_smg_2h_line:'move',atk_burst_target:'burst',
  pet_xs:'dot',pet_s:'small',pet_m:'medium',pet_l:'large',pet_xl:'full',
 };
 for(const [i,size] of ['dot','small','medium','large','full'].entries()){
  const r=i+1;
  symbols[size]='M'+(6-r)+' 6a'+r+' '+r+' 0 1 0 '+2*r+' 0a'+r+' '+r+' 0 1 0 '+(-2*r)+' 0';
 }
 // The upper row shows the action and its direction. The lower row is a
 // 30 × 12 equipment silhouette, with space reserved for a second item.
 const equipment={
  pairSword:'M1 6h5M5 2v8M6 4h8l3 2-3 2H6',
  pairAxe:'M1 4h15M10 2v3l-2 4q4 2 9 0l-2-4V2z',
  plate:'M19 2l5-1 5 1v4q0 3-5 5-5-2-5-5z',
  sideKnife:'M19 10l3-3M20 5l4 4M21 6l7-5-3 6-2 1',
  swordAction:'M3 6h6M9 2v8M10 4h13l4 2-4 2H10',
  greatBlade:'M1 6h8M9 1v10M10 3h15l4 3-4 3H10M12 6h12',
  daggerAction:'M6 6h6M12 2v8M13 3l11 3-11 3',
  axeAction:'M2 4h26M17 1v4l-3 4q6 3 14 0l-3-4V1z',
  hammerAction:'M2 6h16M18 1h8v10h-8zM16 3v6',
  scytheAction:'M2 3h25M24 3Q19 11 5 11Q19 8 19 3',
  strikeAction:'M3 10L22 2h5L9 9M6 5l4 6',
  pairedBlade:'M1 3h5M6 1v5M7 2h19l3 1-3 1H7 M4 9h5M9 7v4M10 8h13l3 1-3 1H10',
  fistAction:'M8 7V3l3-1 3 1 3-2 4 2v5l-4 3h-6zM12 3v3M16 3v3M21 7h-6',
  spearAction:'M1 6h18M19 2l10 4-10 4zM16 4v4',
  bannerAction:'M5 11V1h20l-4 3 4 4H5',
  staffAction:'M1 6h18M18 2l4 4-4 4M22 6l3-4 4 4-4 4z',
  harpoon:'M1 6h27M21 2l7 4-7 4M15 2l6 4-6 4',
  chainBlade:'M2 10L11 2q6 0 7 6l-7-3-6 6M18 10h4M24 9l2-3 3 3-3 2z',
  boomerang:'M3 10L15 1l12 9-3 1-9-4-9 4z',
  slingAction:'M2 2l14 4-14 4M16 6Q21-3 27 6Q21 15 16 6z',
  bowAction:'M2 9Q15-6 28 9L15 7zM15 11V1',
  bowFan:'M2 10Q15-6 28 10L15 8zM15 10V1M15 10L9 2M15 10l6-8',
  bowArc:'M2 10Q12-5 22 10L12 8zM12 9Q21-6 29 6',
  gunAction:'M7 2h17v4H14l-2 5H8l2-5H7zM15 6v2h3V6',
  revolver:'M6 3h5V1h6v2h9v2h-9v2h-6l-2 4H5l3-6H6zM13 4h1',
  longGun:'M1 4h19v3H7L1 9zM20 5h9M11 7l-2 4M15 7l2 4',
  smg:'M4 2h15v4H9l-2 5H4l2-5H4zM19 4h6M13 6l2 5h3l-2-5',
  marksman:'M1 5h17v3H7l-6 2zM18 6h11M9 5V2h6M12 8l-1 3',
  sniper:'M1 5h20v2H7l-6 3zM21 6h8M8 1h9v2H8zM19 7l3 4M19 7l-2 4',
  rocketAction:'M2 3h17V1l10 5-10 5V9H2l3-3zM8 3v6',
  cannonAction:'M2 2h22l4-1v6l-4-1H2zM10 6l-4 5M16 6l4 5',
  shotgun:'M2 5l6-2h20v3H9L2 9zM12 6v3h8V6',
  heavyScatter:'M1 3h27v5H8l-7 3zM12 3v5M20 3v5M23 3v5',
  grenade:'M3 3h23v5H9l-6 3zM12 3v5M19 3v5M10 8v3',
  heavyGrenade:'M2 2h25v7H7l-5 2zM9 2v7M21 2v7M13 5h4',
  blowgunAction:'M2 5h18v3H2zM22 6h7M26 3l3 3-3 3',
  targetAction:'M10 6a5 5 0 1 0 10 0 5 5 0 1 0-10 0M6 6h6M18 6h6M15 4v4',
  pairedGun:'M1 2h12v3H6l-2 5H1l2-5H1z M16 2h12v3h-7l-2 5h-3l2-5h-2z',
  pairedScatter:'M1 2h12v4H6l-2 5H1l2-5H1zM9 2v4M16 2h12v4h-7l-2 5h-3l2-5h-2zM24 2v4',
  pairedArc:'M1 3l5-2 7 2v4H6l-2 4H1l2-4H1zM16 3l5-2 7 2v4h-7l-2 4h-3l2-4h-2z',
  castAction:'M2 10L18 4M18 1v6M15 4h6M25 5v6M22 8h6',
 };
 Object.assign(icons,{
  airStrike:'M11 3a2 2 0 1 0 .01 4A2 2 0 0 0 11 3M3 11l7-2 5 3 6-8M11 9l-2 6 6 1-1 5M9 15l-6 4',
  cut:'M3 21l5-5M3 11l10 10M6 14L16 4l5-1-1 5-10 10',
  leap:'M12 2a2 2 0 1 0 .01 4A2 2 0 0 0 12 2M4 5l8 5 8-5M12 10v5l6 2-2 4M12 15l-6 2 2 4',
  tumble:'M4 12a8 8 0 1 1 5 8M1 8l3 5 5-3M10 13a3 3 0 1 0 6 0 3 3 0 1 0-6 0',
  recoil:'M2 8h9l-4-4M11 8l-4 4M16 3v18M21 4v16',
  brokenShield:'M9 3L3 5v7q0 5 6 9M15 3l6 2v7q0 5-6 9M14 2l-5 10h6l-5 10',
  knock:'M8 4l-5 5 5 5M3 9h10M17 4l4 5-4 5M14 3l-4 10h4l-4 8',
  windup:'M6 3l14 9-14 9z',
  repeat:'M3 10l4-5h13M16 1l4 4-4 4M21 14l-4 5H4M8 15l-4 4 4 4',
  finish:'M5 22V3M5 4h15v11H5M12 4v11M5 9h15',
  comboStrike:'M3 20L10 4M9 20L16 4M15 20L22 4',
  throwShot:'M6 4a2 2 0 1 0 .01 4A2 2 0 0 0 6 4M2 12l7-2 4 4 8-6M9 10L6 21M12 6l8-4',
  sweep:'M21 5Q-9 10 13 20L6 13Q10 9 21 9z',
  rush:'M17 2a2 2 0 1 0 .01 4A2 2 0 0 0 17 2M3 8h11l3 5h5M14 8l-5 6 7 2-1 5M9 14l-4 6H2M2 12h4',
  parry:'M4 20L19 3l-1 6-9 7M3 12l8 8M4 3l16 17M14 20l7-7',
  spinCut:'M4 10a9 9 0 1 1 2 8M3 4l1 6 6-1M9 16l8-9',
  thrust:'M12 22V9M8 10l4-8 4 8zM3 20v-7M21 20v-7',
  punch:'M3 9h5l3-5h8l2 4-2 7h-7l-3-2H3M13 5v4M17 5v4M19 15l-5 4h-4',
  castShot:'M12 2l2 7 7 3-7 2-2 8-2-8-7-2 7-3z',
 });
 Object.assign(symbols,{
  walk:'M4 2l4 4-4 4',run:symbols.move,
  down:symbols.backward,cross:'M1 1l10 10M7 11h4V7M11 1L1 11M1 7v4h4',
  downLeft:'M11 1L1 11M1 5v6h6',downRight:'M1 1l10 10M5 11h6V5',
  fan:'M6 11L1 2M6 11V1M6 11l5-9',lob:'M1 10Q5-6 11 8M7 7l4 1V4',
  side:'M1 6h10M4 3L1 6l3 3M8 3l3 3-3 3',
  parry:'M1 10l5-5h5M8 2l3 3-3 3',
  stop:'M1 6h7M5 3l3 3-3 3M11 1v10',
  locked:'M2 5h8v6H2zM4 5V3a2 2 0 0 1 4 0v2',
 });
 const trialShapes={Sword:'swordAction',Axe:'axeAction',Dagger:'daggerAction',Greatsword:'greatBlade',
  Spear:'spearAction',MagicStaff:'staffAction',Wand:'castAction',Scythe:'scytheAction',
  WarBanner:'bannerAction',Boomerang:'boomerang'};
 function equipmentIcon(family,gear){
  if(gear){
   if(gear[4]==='Sword')return 'pairedBlade';
   if(gear[4]?.includes('Shield')||gear[4]==='Dagger')return gear[3]==='Axe'?'pairAxe':'pairSword';
   return trialShapes[gear[3]];
  }
  return family?.icon;
 }
 // 810F tip travel over the last tick into the first hit, viewed from behind.
 // +X is the actor's left. Forward thrusts use ↑, downward blows use ↓.
 function strikeMark(id,phase,hand){
  if(id==='atk_melee_burst'&&!weaponAction('chr_'+id))return 'burst';
  if(phase==='cross')return 'cross';
  if(/dual_flurry/.test(id))return phase==='start'?'start':'down';
  if(/(?:spear|banner)_2h_(?:front|whirlwind)|spear_2h_dash|unarmed_fist_(?:front|dash)/.test(id))return 'forward';
  if(/whirlwind|_spin$/.test(id)||phase==='sweep'||phase==='dash')return hand==='l'?'right':'left';
  if(phase==='front'&&hand)return hand==='l'?'downRight':'downLeft';
  return 'down';
 }
 function weaponPictogram(id,family,gear,kit){
  const hand=id.match(/_([lr])(?:_(?:walk|jump|dash|roll|run|guard|block|parry|front|side))?$/)?.[1];
  const phase=id.replace(/_[lr]$/,'').split('_').pop();
  const paired=kit==='pairSword'||kit==='pairAxe';
  const offhand=paired?(gear?.[4]==='Dagger'?'sideKnife':'plate'):null;
  const graphic=(action,mark)=>({shape:equipment[kit],offhand:equipment[offhand],action:icons[action],
   detail:symbols[mark],mark,mirror:hand==='l'&&!offhand});
  if(phase==='walk'||phase==='run')return graphic(phase,phase);
  if(id==='sup_war_banner_plant')return graphic('hands','down');
  if(id.startsWith('adv_'))return phase==='jump'?graphic('leap','start'):graphic('tumble','side');
  if(phase==='idle'&&id!=='bow_aim_idle')return graphic('idle','idle');
  if(id.startsWith('hit_'))return graphic('hitAction',phase==='side'?'side':'backward');
  if(id.startsWith('def_')){
   if(phase==='parry')return graphic('parry','parry');
   if(phase==='block')return graphic('guardAction','hit');
   return graphic('guardAction','idle');
  }
  if(id.startsWith('wpn_'))return graphic('guardAction','locked');
  if(id==='block')return graphic('guardAction','stop');
  if(id==='perfect_block')return graphic('guardAction','perfect');
  if(id==='crouch_block')return graphic('squat','block');
  if(id==='block_hit')return graphic('recoil','hit');
  if(id==='shield_break')return graphic('brokenShield','break');
  if(id==='guard_break')return graphic('knock','break');
  if(id==='reload_2h')return graphic('switchAction','loop');
  if(id.startsWith('bow_'))return graphic(id==='bow_aim_idle'?'scopeAction':'hands',
   {bow_notch:'notch',bow_2h_draw:'left',bow_aim_idle:'aim',bow_2h_release:'forward'}[id]);
  const mobile={jump:'airStrike',dash:'rush',roll:'tumble'}[phase];
  if(family?.range==='遠距離'||/_(?:line|arc|cone|ranged|throw|catch|shot|whirl|reel)(_|$)/.test(id)){
   const mark=/_cone/.test(id)?'fan':/_arc/.test(id)?'lob':/catch|reel/.test(id)?'backward':
    /burst_target/.test(id)?'burst':'forward';
   const shot=/staff/.test(id)?'castShot':/throw|boomerang|sling|(?:spear|banner)_2h_ranged/.test(id)?'throwShot':'scopeAction';
   return graphic(mobile||shot,mark);
  }
  const sequence=/whirlwind|flurry/.test(id);
  // Retain the generic and compatibility actions alongside their dedicated takes.
  const alias={atk_melee_front:'landAction',atk_melee_sweep:'cut',atk_melee_burst:'spinCut',
   atk_axe_hammer_2h_dash:'run'}[id];
  const impact=strikeMark(id,phase,hand);
  const swing=phase==='sweep'?'sweep':impact==='forward'?'thrust':'cut';
  const action=sequence?({start:'windup',loop:'repeat',finish:'finish'}[phase]||'comboStrike'):
   alias||mobile||({spin:'spinCut',cross:'parry'}[phase]||(kit==='fistAction'?'punch':swing));
  return graphic(action,impact);
 }
 function pictogram(id,base,gear){
  const name='chr_'+id;
  const family=weaponFor(name),kit=equipmentIcon(family,gear);
  if(kit&&!bareReactions.has(name)){
   const clip=weaponAction(name)?.baseClip||name;
   return weaponPictogram(clip.slice(4),family,gear,kit);
  }
  let shape=icons[base];
  if(/^turn/.test(id)&&id.includes('180'))shape='M5 21V10a7 7 0 0 1 14 0v7 M15 13l4 4 4-4';
  if(/^strafe/.test(id))shape='M3 12h18 M15 6l6 6-6 6 M4 6v12';
  if(id==='walk_bwd')shape='M12 3v17 M6 14l6 6 6-6 M4 3h16';
  const phase=id.replace(/_(l|r)$/,'').split('_').pop();
  let mark=modifiers[id]||phase;
  if(/^strafe|^turn/.test(id))mark=/^turn_/.test(id)?'double':null;
  if(id==='jump_forward')mark='draw';
  if(id.startsWith('crouch_'))shape=icons.squat;
  const mirror=/left|_l$/.test(id)&&/turn|strafe|roll|jump/.test(id);
  return {shape,mirror,detail:symbols[mark],mark:symbols[mark]?mark:null,trial:!!gear};
 }
 function drawPictogram(svg,{shape,action,offhand,detail,mirror,mark,trial}){
  const path=svg.firstElementChild;
  svg.replaceChildren(path);
  path.setAttribute('d',shape);
  const add=(d,transform,kind)=>{
   const part=document.createElementNS(ns,'path');
   part.setAttribute('d',d);part.setAttribute('transform',transform);
   part.classList.add(kind);svg.append(part);
  };
  svg.setAttribute('viewBox','0 0 30 30');
  if(action){
   svg.classList.add('weapon-icon');
   path.setAttribute('transform',mirror?'translate(30 17) scale(-1 1)':'translate(0 17)');
   if(offhand)add(offhand,'translate(0 17)','offhand');
   add(action,'scale(.7)','activity');
   if(detail)add(detail,'translate(17 2)','motion-symbol');
  }else{
   const x=detail?0:3;
   path.setAttribute('transform',mirror?'translate('+(24+x)+' 1) scale(-1 1)':'translate('+x+' 1)');
   if(detail)add(detail,'translate(17 17)','motion-symbol');
   if(trial)add('M1 8l5-4 5 4v2H1zM6 4V2h2','translate(0 19) scale(.85)','motion-symbol');
  }
  if(mark)svg.dataset.mark=mark;
 }
 const decorateAction=(button,available,id,base,gear)=>{
  const graphic=pictogram(id,base,gear);
  drawPictogram(button.querySelector('svg'),graphic);
  if(graphic.action&&id.startsWith('atk_')){
   const direction={left:'向左橫擊',right:'向右橫擊',down:'向下打擊',forward:'向前',
    downLeft:'向左下斬',downRight:'向右下斬',cross:'交叉下斬',fan:'扇形',lob:'拋物線'}[graphic.mark];
   if(direction)button.setAttribute('aria-label',button.getAttribute('aria-label')+' · '+direction);
  }
  button.disabled=!available;
  if(!available)setButton(button.dataset.action,button.getAttribute('aria-label'),false,'此版本未實裝');
 };
 const iconFor=(id,group,equipment='')=>{
  const family=weaponFor(id);
  if(family&&!bareReactions.has(id))return 'weapon';
  const n=(equipment+' '+id).toLowerCase();
  if(/turn/.test(n))return 'turnAction';
  if(/strafe/.test(n))return 'feet';
  if(/sprint/.test(n))return 'run';
  if(/land|fall|vault/.test(n))return 'landAction';
  if(/ledge/.test(n))return 'climbAction';
  if(/sneak/.test(n))return 'squat';
  if(/emote/.test(n))return /greet/.test(n)?'hands':'head';
  if(/sit_chair/.test(n))return 'seatAction';
  if(/drink/.test(n))return 'cupAction';
  if(/putdown/.test(n))return 'pickupAction';
  if(/farm|craft_water/.test(n))return 'gatherAction';
  if(/gather_chop/.test(n))return 'axeAction';
  if(/gather_dig/.test(n))return 'pickAction';
  if(/cook_chop/.test(n))return 'knifeAction';
  if(/alchemy/.test(n))return 'potionAction';
  if(/hit_shoulder|hit_knockback/.test(n))return 'hitAction';
  if(/shield_break/.test(n))return 'shieldAction';
  if(/rocket_launcher/.test(n))return 'rocketAction';
  if(/sniper|marksman/.test(n))return 'scopeAction';
  if(/reload|revolver|smg/.test(n))return 'gunAction';
  if(/atk_ranged/.test(n))return 'targetAction';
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
  if(!family&&/walk/.test(n))return 'walk';if(!family&&/run/.test(n))return 'run';
  if(!family&&/jump/.test(n))return 'jump';if(!family&&/roll|dodge/.test(n))return 'roll';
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
  if(/idle/.test(n))return 'idle';
  if(group==='雙持')return 'dualAction';
  if(/atk|wpn/.test(n))return 'strikeAction';
  return 'idle';
 };
 let clipKeys=[],sharedAction=null,sharedControls=null;
 const originalSelectMotion=selectMotion;
 let sequenceIndex=-1,sequenceEnd=null,selectingStep=false;
 selectMotion=id=>{
  if(!selectingStep)stopSequence();
  if(!window.choosingGear){
   const name=id.startsWith('clip:')?id.slice(id.indexOf(':',5)+1):id;
   sharedAction={type:id.startsWith('clip:')?'clip':'motion',value:name};
  }
  // Leaving a fitted variant of the same clip must also release its attachments.
  if(window.trial&&!window.choosingGear&&state.motion===id)state.motion='switching';
  return originalSelectMotion(id);
 };
 for(const id of ['walk','run']){
  drawPictogram(buttons['motion-'+id].querySelector('svg'),pictogram(id,id));
 }
 const renderClips=()=>{
  mountWeaponMenu();
  for(const {items} of groups.values())items.replaceChildren();
  for(const id of Object.keys(buttons))if(/^(gear|clip|missing)39-/.test(id))delete buttons[id];
  clipKeys=[...$('clipSelect').options].map(o=>o.value).filter(Boolean);
  const mounted=new Map(clipKeys.map((key,i)=>[asset?.actualClips.get(key)?.name,i]));
  const available=key=>{
   const clip=asset?.actualClips.get(key);
   return !!clip?.tracks.length&&clip.duration>0;
  };
  const choices=new Map();
  for(const id of ['walk','run','roll_dodge','jump','getup','idle']){
   const label=basicNames[id],motion=({roll_dodge:'roll',getup:'squat'})[id]||id;
   const name='chr_'+id;
   choices.set(name,{label,title:adventure,basic:true,source:buttons['motion-'+motion],key:clipKeys[mounted.get(name)]});
  }
  const addClip=(name,{title,label},i)=>{
   const key=clipKeys[i],clip=asset?.actualClips.get(key);
   const weapon=weaponFor(name);
   title=weapon?.range||title;
   const group=groups.get(title),buttonId=(key?'clip39-'+i:'missing39-'+name)+'-'+group.items.id;
   const full=weaponAction(name)?.label||(clip?motionDisplayName(clip):label+' · '+name);
   if(clip)label=weaponAction(name)?.label||motionTranslations.get(name)||label;
   const base=iconFor(name,weapon?.label||title);
   iconButton(group.items.id,buttonId,full,base,()=>selectMotion(key),false);
   decorateAction(buttons[buttonId],available(key),name.replace(/^chr_/,''),base);
   buttons[buttonId].dataset.clip=name;
   // Keep saved variant IDs playable without duplicating the public actions.
   const internal=!!weaponAction(name)?.baseClip;
   if(internal)buttons[buttonId].remove();
   choices.set(name,{title,label,key,internal,source:buttons[buttonId]});
  };
  for(const [name,entry] of entries)addClip(name,entry,mounted.get(name));
  for(const [i,key] of clipKeys.entries()){
   const clip=asset?.actualClips.get(key);
   if(!clip||choices.has(clip.name))continue;
   addClip(clip.name,{title:'其他動作',label:motionDisplayName(clip).split(' · ')[0]},i);
  }
  if(window.inFitting)for(const [i,row] of window.tryRows.entries()){
   if(!row[3]&&!row[5]&&asset?.clips[row[1]])continue;
   const title='裝備試演',group=groups.get(title),buttonId='gear39-'+i+'-'+group.items.id;
   const base=iconFor(row[1],title,row[3]||'');
   iconButton(group.items.id,buttonId,row[0]+' · '+row[2],base,()=>{
    if(!window.inFitting)return;
    stopSequence();
    sharedAction={type:'row',value:i};window.tryMotion(i).catch(fail);
   },false);
   decorateAction(buttons[buttonId],available(clipKeys[mounted.get('chr_'+row[1])]),row[1],base,row);
  }
  for(const [title,{box,items,h}] of groups){
   if(ranges.has(title))arrangeWeapons(items,title);
   box.hidden=title!==adventure&&!items.children.length;
   const clips=[...choices.values()].filter(entry=>entry.title===title&&!entry.internal);
   const counts=title==='裝備試演'?[items.querySelectorAll('button:enabled').length,items.children.length]:
    [clips.filter(entry=>available(entry.key)).length,clips.length];
   h.textContent=title+' · '+counts.join('/');
  }
  syncClipButtons();
  populateSequence(choices,available);
 };
 const syncClipButtons=()=>{
  if(asset?.clips.squat?.name==='chr_getup'){
   buttons['motion-squat'].setAttribute('aria-label','倒地起身');
   buttons['motion-squat'].querySelector('path').setAttribute('d',icons.getupAction);
  }else buttons['motion-squat'].querySelector('path').setAttribute('d',icons.squat);
  for(const button of $('motions').querySelectorAll('button[data-action^="motion-"]')){
   button.disabled=button.getAttribute('aria-disabled')==='true';
  }
  gear.hidden=!window.trial;
  $('avoid').closest('label').hidden=!window.trial?.items.some(item=>item.type?.endsWith('Shield'));
  for(const id of ['hand','leftHand','hide'])$(id).hidden=!window.trial;
  if(window.trial||asset?.actualClips.has(state.motion)){
   const clip=asset.actualClips.get(state.motion);
   for(const [id,basic] of Object.entries(asset.clips))
    buttons['motion-'+id].setAttribute('aria-pressed',String(!window.trial&&!!clip&&clip===basic));
  }
  for(const button of rack.querySelectorAll('[data-action^="clip39-"],[data-action^="gear39-"]')){
   const match=/^(clip|gear)39-(\d+)-/.exec(button.dataset.action);
   if(!match)continue;
   const selected=match[1]==='clip'?(!window.trial&&(state.motion===clipKeys[Number(match[2])]||
    button.dataset.clip===weaponAction(views[0]?.clip?.name)?.baseClip)):window.trial?.i===Number(match[2]);
   if(button.getAttribute('aria-pressed')!==String(selected))button.setAttribute('aria-pressed',String(selected));
  }
 };
 const originalControls=updateControls;
 updateControls=()=>{originalControls();syncClipButtons()};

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
 // Re-resolve by name on each mount. Clip indices are local to a GLB.
 function attackSequence(id,loops){
  return ['start',...Array(loops).fill('loop'),'finish'].map(phase=>'atk_'+id+'_'+phase).join(' ');
 }
 const presets={
  ...window.playback96?.route805?{
   '跨武器切換':'adv_sword_2h_walk def_ranged_line_guard def_unarmed_guard adv_dual_walk',
   '徒手與劍盾':'adv_unarmed_walk def_sword_shield_guard_block hit_unarmed_front',
   '弓與長槍':'adv_bow_line_walk def_bow_arc_guard adv_spear_2h_walk',
  }:{},
  '旋風斬':attackSequence('sword_2h_whirlwind',2),
  '舞空輪斬':attackSequence('dual_flurry',1),
  '瘋狂突刺':attackSequence('spear_2h_whirlwind',2),
  '大劍防守':'adv_sword_2h_walk def_sword_2h_guard def_sword_2h_block hit_sword_2h_front',
  '雙持防守':'adv_dual_walk def_dual_guard def_dual_block hit_dual_front',
  '劍盾防守':'adv_sword_shield_guard_walk def_sword_shield_guard_guard def_sword_shield_guard_block hit_sword_shield_guard_front',
  '徒手防守':'adv_unarmed_walk def_unarmed_guard def_unarmed_block hit_unarmed_front',
  '長槍防守':'adv_spear_2h_walk def_spear_2h_guard def_spear_2h_block hit_spear_2h_front',
  '步槍防守':'adv_ranged_line_walk def_ranged_line_guard def_ranged_line_block hit_ranged_line_front',
  '走跑交替':'walk run walk idle',
  '步行與衝刺':'walk sprint_enter sprint sprint_exit idle',
  '蹲下與起身':'crouch_enter crouch_idle crouch_move crouch_exit',
  '起跳與落地':'jump_start jump_loop jump_land',
  '入座交談':'sit_chair_enter sit_chair_idle sit_chair_talk sit_chair_exit',
  '釣魚':'fish_cast fish_wait fish_reel fish_catch',
  '攀爬':'climb_enter climb_idle climb_move climb_exit',
  '弓箭':'bow_notch bow_2h_draw bow_aim_idle bow_2h_release',
  '劍盾反擊':'weapon_draw block block_hit atk_sword_shield_guard_front weapon_sheathe',
 };
 const sequencePanel=panels[2];
 sequencePanel.innerHTML=`
  <div id="comboTools" class="group"><span id="comboStatus" role="status"></span></div>
  <ol id="comboList" aria-label="播放順序"></ol>
  <div id="comboPicker" aria-label="點選圖示加入播放順序"></div>`;
 const list=$('comboList');
 let queue=[],choices=new Map();
 function stopSequence(){
  sequenceEnd=null;
  if(sequenceIndex<0)return;
  fixed?.cancel805?.(views[0]);
  if(fixed&&'queued806' in fixed)fixed.queued806=null;
  sequenceIndex=-1;updateSequence();
 }
 function editQueue(change){
  if(sequenceIndex>=0)setPaused(true);
  stopSequence();change();drawQueue();
 }
 // Resolve the current hand configuration on entry, including for saved combos.
 // Explicit variant IDs in older saved queues remain addressable.
 function sequenceEntry(i){
  const name=queue[i],entry=choices.get(name);
  if(!entry?.enabled||entry.internal||!weaponAction(name))return entry;
  return choices.get(window.armed803.resolve(name))||entry;
 }
 function hasNextStep(){
  return sequenceIndex>=0&&(sequenceIndex+1<queue.length||loop.getAttribute('aria-pressed')==='true');
 }
 const fixed=window.playback96;
 // Only the selected clip changes between continuous steps. Avoid rebuilding
 // the wardrobe and scanning hundreds of controls on the frame of the cut.
 if(fixed?.canSequence)fixed.sequenceSelected=(previous,next,key)=>{
  const highlight=(clip,value)=>{
   const name=weaponAction(clip.name)?.baseClip||clip.name;
   choices.get(name)?.source.setAttribute('aria-pressed',String(value));
  };
  highlight(previous,false);highlight(next,true);
  $('clipSelect').value=key;
 };
 if(fixed?.canSequence)fixed.nextSequenceKey=(view,t)=>{
  if(sequenceIndex<0||window.freeze)return;
  const duration=view.exchange805?.duration??view.clip.duration;
  // Some exported durations are a few float32 ulps longer than a whole tick.
  if(t-(view.sequenceStart??0)<duration-.000001)return;
  if(view.exchange805?.kind==='draw'){
   updateSequence();return {kind:'resume'};
  }
  if(!hasNextStep()){
   if(view.exchange805){stopSequence();setPaused(true)}
   return;
  }
  const i=(sequenceIndex+1)%queue.length;
  const entry=sequenceEntry(i);
  if(!entry?.enabled||!asset.actualClips.has(entry.key)){
   stopSequence();setPaused(true);return;
  }
  const target=asset.actualClips.get(entry.key).name;
  const kind=fixed.route805?.(view,target);
  // A stow belongs to the outgoing step. Advance exactly once, even when
  // a draw is needed before the incoming clip starts its own clock.
  if(kind==='sheathe'){
   updateSequence('收武 · '+fixed.equipment805[view.clip.name].title);
   return {kind};
  }
  sequenceIndex=i;sequenceEnd=null;
  sharedAction={type:'clip',value:queue[i]};
  updateSequence(kind==='draw'?'拔武 · '+fixed.equipment805[target].title:null);
  return kind?{kind,key:entry.key}:entry.key;
 };
 function playStep(i){
  const entry=sequenceEntry(i);
  if(!entry?.enabled||!asset?.actualClips.has(entry.key))return;
  fixed?.cancel805?.(views[0]);
  sequenceIndex=i;sequenceEnd=null;
  if(fixed&&'queued806' in fixed){
   fixed.queued806=queue.map((_,index)=>asset.actualClips.get(sequenceEntry(index)?.key)).filter(Boolean);
  }
  selectingStep=true;
  try{
   // Start a fresh clip clock even when interrupting an in-place gait blend.
   setPaused(true);selectMotion(entry.key);
   clock=0;setPaused(false);
  }finally{selectingStep=false}
  updateSequence();refreshPlayer();
 }
 const playAll=makeButton('comboPlay','▶','從頭連播',()=>playStep(0));
 const stop=makeButton('comboStop','■','停止連播',()=>{stopSequence();setPaused(true)});
 const clear=makeButton('comboClear','⌫','清空組合',()=>editQueue(()=>queue=[]));
 const storageKey='cosmos.character-room.combos.v1';
 let saved=[],renderSaved=()=>{};
 function readSaved(){
  let raw;
  try{raw=localStorage.getItem(storageKey)}catch{return []}
  const rows=JSON.parse(raw??'[]');
  if(!Array.isArray(rows)||!rows.every(row=>Array.isArray(row)&&row.length&&row.every(n=>typeof n==='string'&&n)))throw Error('Invalid combos');
  return rows;
 }
 const comboURL='/__local_review__/combos';
 let pending=Promise.resolve();
 function syncSaved(op='list',names){
  // Serialize imports and edits so a slow refresh cannot undo a later deletion.
  pending=pending.then(async()=>{
   const legacy=readSaved();
   if(legacy.length){
    const migration=await request('import',legacy);
    if(migration!==null)localStorage.removeItem(storageKey);
   }
   const rows=await request(op,names?[names]:[]);
   if(rows===null){
    // Already running older servers have no shared endpoint until restarted.
    const rest=legacy.filter(row=>JSON.stringify(row)!==JSON.stringify(names));
    saved=op==='save'?[names,...rest]:op==='delete'?rest:legacy;
    if(op!=='list')localStorage.setItem(storageKey,JSON.stringify(saved));
    $('comboStatus').textContent='僅存此版本，重啟服務後同步';
   }else saved=rows;
   renderSaved(op==='save');
  }).catch(()=>{$('comboStatus').textContent='組合同步失敗，請重試'});
 }
 async function request(op,rows){
  const response=await fetch(comboURL,op==='list'?{cache:'no-store'}:{
   method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({op,rows})
  });
  if(response.status===404||response.status===501)return null;
  if(!response.ok)throw Error('Combo request failed');
  return response.json();
 }
 window.addEventListener('focus',()=>syncSaved());
 $('roomTab2').addEventListener('click',()=>syncSaved());
 const save=makeButton('comboSave','＋','儲存為跨版本自訂組合',()=>syncSaved('save',queue.slice()));
 $('comboTools').append(playAll,stop,save,clear);
 function drawQueue(){
  const ready=queue.length>0&&queue.every(name=>choices.get(name)?.enabled);
  playAll.disabled=save.disabled=!ready;clear.disabled=!queue.length;
  cancelDrag();
  const offset=list.scrollLeft;
  list.replaceChildren();
  queue.forEach((name,i)=>{
   const row=document.createElement('li'),entry=choices.get(name);
   const button=document.createElement('button');
   button.type='button';
   button.dataset.step=name;
   button.title=(i+1)+' · '+(entry?.label||name)+(entry?.enabled?'':'（未實裝）')+'　拖曳排序，右鍵刪除';
   const source=entry?.source||buttons['motion-idle'];
   button.append(source.querySelector('svg').cloneNode(true));
   if(entry?.basic)button.className='basic';
   if(!entry?.enabled)row.className='unavailable';
   attachTip(button);
   row.append(button);list.append(row);
  });
  list.scrollLeft=offset;
  updateSequence();
 }
 function updateSequence(label){
  stop.disabled=sequenceIndex<0;
  const active=list.children[sequenceIndex];
  for(const row of list.children){
   if(row===active)row.setAttribute('aria-current','step');
   else row.removeAttribute('aria-current');
  }
  const ready=queue.every(name=>choices.get(name)?.enabled);
  $('comboStatus').textContent=active?
   (sequenceIndex+1)+' / '+queue.length+'　'+(label||choices.get(queue[sequenceIndex]).label):
   !queue.length?'點圖示加入順序':ready?queue.length+' 段動作':'請移除未實裝動作';
  $('comboStatus').title=$('comboStatus').textContent;
  if(active&&!drag){
   const rect=active.getBoundingClientRect(),bounds=list.getBoundingClientRect();
   if(rect.left<bounds.left)list.scrollLeft+=rect.left-bounds.left;
   if(rect.right>bounds.right)list.scrollLeft+=rect.right-bounds.right;
  }
 }
 // Track the playing occurrence by position, even for repeated clip names.
 function changeStep(from,to){
  tooltip.hidden=true;
  if(to===from||from<0||from>=queue.length)return;
  const [name]=queue.splice(from,1);
  if(to!==null)queue.splice(to,0,name);
  if(sequenceIndex===from){
   if(to===null){stopSequence();setPaused(true)}
   else sequenceIndex=to;
  }else if(sequenceIndex>=0){
   if(sequenceIndex>from)sequenceIndex--;
   if(to!==null&&sequenceIndex>=to)sequenceIndex++;
  }
  drawQueue();
 }
 const stepIndex=target=>Array.prototype.indexOf.call(list.children,target.closest('li'));
 list.oncontextmenu=e=>{
  const i=stepIndex(e.target);
  if(i<0)return;
  e.preventDefault();cancelDrag();changeStep(i,null);
 };
 list.onkeydown=e=>{
  const i=stepIndex(e.target);
  if(i<0)return;
  const delta={ArrowLeft:-1,ArrowRight:1}[e.key];
  if(!delta&&e.key!=='Delete'&&e.key!=='Backspace')return;
  e.preventDefault();
  const to=delta?clamp(i+delta,0,queue.length-1):null;
  changeStep(i,to);
  list.children[Math.min(to??i,queue.length-1)]?.firstChild.focus();
 };
 list.onwheel=e=>{
  if(!e.deltaY||e.ctrlKey||list.scrollWidth<=list.clientWidth)return;
  e.preventDefault();list.scrollLeft+=e.deltaY;
 };
 let drag=null;
 function cancelDrag(){
  if(!drag)return;
  const {pointer,frame}=drag;
  drag=null;
  cancelAnimationFrame(frame);
  if(list.hasPointerCapture(pointer))list.releasePointerCapture(pointer);
  list.classList.remove('sorting');
  for(const row of list.children){row.style.transform='';row.classList.remove('moving')}
 }
 function positionDrag(){
  const {x,start,scroll,from,pitch}=drag;
  const bounds=list.getBoundingClientRect();
  if(list.scrollWidth>list.clientWidth){
   if(x<bounds.left+14)list.scrollLeft-=5;
   if(x>bounds.right-14)list.scrollLeft+=5;
  }
  const dx=clamp(x-start+list.scrollLeft-scroll,-from*pitch,(queue.length-1-from)*pitch);
  const to=clamp(from+Math.round(dx/pitch),0,queue.length-1);
  for(let i=0;i<queue.length;i++){
   const shift=i===from?dx:i>from&&i<=to?-pitch:i<from&&i>=to?pitch:0;
   list.children[i].style.transform='translateX('+shift+'px)';
  }
  drag.frame=requestAnimationFrame(positionDrag);
 }
 list.onpointerdown=e=>{
  const from=stepIndex(e.target);
  if(from<0||e.button!==0||queue.length<2||drag)return;
  const pitch=list.children[1].offsetLeft-list.children[0].offsetLeft;
  drag={from,pointer:e.pointerId,x:e.clientX,start:e.clientX,scroll:list.scrollLeft,pitch};
  list.setPointerCapture(e.pointerId);
 };
 list.onpointermove=e=>{
  if(drag?.pointer!==e.pointerId)return;
  drag.x=e.clientX;
  if(!drag.frame&&Math.abs(drag.x-drag.start)>3){
   tooltip.hidden=true;list.classList.add('sorting');
   list.children[drag.from].classList.add('moving');positionDrag();
  }
 };
 list.onpointerup=e=>{
  if(drag?.pointer!==e.pointerId)return;
  const {from,start,scroll,pitch}=drag;
  const to=clamp(from+Math.round((e.clientX-start+list.scrollLeft-scroll)/pitch),0,queue.length-1);
  cancelDrag();changeStep(from,to);
 };
 list.onlostpointercapture=list.onpointercancel=cancelDrag;
 const steps=title=>presets[title].split(' ').map(id=>'chr_'+id);
 function chooseSteps(names,preset){
  if(!names.every(name=>choices.get(name)?.enabled))return;
  if(preset){
   editQueue(()=>queue=names.slice());
   list.scrollLeft=0;
  }else{
   queue.push(...names);drawQueue();
   list.scrollLeft=list.scrollWidth;
  }
 }
 function populateSequence(nextChoices,available){
  stopSequence();choices=nextChoices;
  const picker=$('comboPicker');
  picker.replaceChildren();
  const buckets=new Map();
  function bucket(title){
   if(!buckets.has(title)){
    const group=document.createElement('div');
    group.className='group';
    group.setAttribute('role','group');group.setAttribute('aria-label',title);
    fold(picker,title,group);buckets.set(title,group);
   }
   return buckets.get(title);
  }
  function addIcon(group,svg,label,names,preset=false){
   const button=document.createElement('button');
   button.type='button';
   button.disabled=!names.every(name=>choices.get(name)?.enabled);
   button.title=button.disabled?label+'（此版本未實裝）':(preset?'載入預設 · ':'加入順序 · ')+label;
   button.append(svg.cloneNode(true));
   button.onclick=()=>chooseSteps(names,preset);
   attachTip(button);group.append(button);
   return button;
  }
  const shortcuts=bucket('預設組合'),custom=bucket('自訂組合');
  const used=new Set([...choices.values()].map(entry=>entry.title));
  for(const title of groups.keys())if(used.has(title))bucket(title);
  for(const [name,entry] of choices){
   entry.enabled=available(entry.key);
   if(entry.internal)continue;
   const svg=entry.source.querySelector('svg');
   const label=(entry.basic||!entry.enabled)?entry.label:entry.source.getAttribute('aria-label');
   const button=addIcon(bucket(entry.title),svg,label,[name]);
   button.dataset.comboClip=name;
   if(entry.basic)button.className='basic';
  }
  for(const title of ranges.keys())if(buckets.has(title))arrangeWeapons(buckets.get(title),title);
  function shortcut(title,names,personal){
   const representative=!personal&&names.includes('chr_sprint')?'chr_sprint':names[0];
   const source=choices.get(representative)?.source||buttons['motion-idle'];
   const svg=source.querySelector('svg').cloneNode(true);
   const shape=svg.firstElementChild;
   // Presets use a representative action with a stacked playback symbol.
   const armed=svg.classList.contains('weapon-icon');
   delete svg.dataset.mark;
   const offhand=svg.querySelector('.offhand');
   svg.replaceChildren(shape);
   svg.setAttribute('viewBox','0 0 30 30');
   shape.setAttribute('transform',armed?'translate(0 2)':'translate(0 0) scale(.92)');
   if(offhand){
    offhand.setAttribute('transform',shape.getAttribute('transform'));svg.append(offhand);
   }
   const stack=document.createElementNS(ns,'path');
   if(armed)stack.setAttribute('transform','translate(-6 -2)');
   stack.setAttribute('d','M13 20h7m-7 4h7m-7 4h7M23 19l6 5-6 5z');
   stack.classList.add('motion-symbol');svg.append(stack);
   const label=title+' · '+names.map(n=>choices.get(n)?.label||n).join(' → ');
   const button=addIcon(personal?custom:shortcuts,svg,label,names,true);
   if(!personal){button.dataset.preset=title;return}
   // Keep unavailable combinations deletable after a role switch.
   const unavailable=button.disabled;
   button.disabled=false;
   button.setAttribute('aria-disabled',String(unavailable));
   button.setAttribute('aria-label',(unavailable?'此角色未實裝 · ':'載入 · ')+label+'　右鍵刪除');
   button.dataset.savedCombo=title;
   const remove=()=>{tooltip.hidden=true;syncSaved('delete',names)};
   button.oncontextmenu=e=>{e.preventDefault();remove()};
   button.onkeydown=e=>{if(e.key==='Delete'){e.preventDefault();remove()}};
  }
  for(const title of Object.keys(presets))shortcut(title,steps(title),false);
  renderSaved=reveal=>{
   custom.replaceChildren();
   const box=custom.parentElement;
   box.hidden=!saved.length;
   box.firstElementChild.textContent='自訂組合 · '+saved.length;
   if(reveal){box.open=true;picker.scrollTop=0;box.scrollIntoView({block:'nearest'})}
   saved.forEach((names,i)=>shortcut('自訂 '+(i+1),names,true));
  };
  drawQueue();
  syncSaved();
 }
 // Wait for the physics clock to drain its debt before replacing the view.
 function finishStep(){
  if(sequenceEnd===null||clock+1/30<sequenceEnd)return;
  sequenceEnd=null;
  const i=sequenceIndex+1;
  if(i===queue.length&&loop.getAttribute('aria-pressed')!=='true'){
   stopSequence();setPaused(true);return;
  }
  const owner=views[0],index=sequenceIndex;
  queueMicrotask(()=>{
   if(views[0]===owner&&sequenceIndex===index)playStep(i%queue.length);
  });
 }
 const loop=makeButton('loop','↻','循環播放（L）',()=>{
  loop.setAttribute('aria-pressed',String(loop.getAttribute('aria-pressed')!=='true'));
 });
 loop.setAttribute('aria-pressed','true');
 function timing(){
  const view=views.find(v=>v.clip?.duration>0);
  if(!view)return null;
  const {clip}=view;
  // Match the fitting bridge, motion lead-in and recovery used by the sampler.
  const start=(view.sequenceStart??0)+(view.leadIn||0)+(view.bridge ? .2 : 0);
  const duration=view.exchange805?.duration??(!asset.cycles&&view.id==='squat'&&clip.name.toLowerCase()==='chr_getup'?2.8:clip.duration);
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
  sequenceEnd=null;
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
 replay.title='從頭播放（R）';replay.setAttribute('aria-label',replay.title);replay.textContent='⏮';
 replay.onclick=()=>{
  if(sequenceIndex>=0)return playStep(0);
  clock=views[0]?.sequenceStart??0;setPaused(false);refreshPlayer();
 };
 pause.onclick=()=>{
  const t=timing();
  if(window.freeze&&t&&t.duration-t.position<.00001)clock=t.base;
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
  finishStep();
  const t=timing(),disabled=!t;
  for(const button of [pause,replay,prev,next,seek,slower,speed,faster,loop])if(button.disabled!==disabled)button.disabled=disabled;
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
  if(sequenceIndex<0&&loop.getAttribute('aria-pressed')==='true')return delta;
  // Keep elapsed time and outstanding work intact across live boundaries.
  if((hasNextStep()||views[0]?.exchange805)&&fixed?.canSequence?.(views[0]))return delta;
  const t=timing();
  if(!t)return delta;
  const remaining=Math.max(0,t.base+t.duration-.000001-clock);
  if(delta<remaining)return delta;
  if(sequenceIndex>=0)sequenceEnd=clock+remaining;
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
  const show=()=>{tooltip.textContent=button.getAttribute('aria-label');tooltip.hidden=false;const r=button.getBoundingClientRect();tooltip.style.left=Math.max(4,Math.min(r.left,innerWidth-tooltip.offsetWidth-4))+'px';tooltip.style.top=(r.bottom+tooltip.offsetHeight+8<innerHeight?r.bottom+5:r.top-tooltip.offsetHeight-5)+'px'};
  for(const event of ['pointerenter','focus'])button.addEventListener(event,show);
  for(const event of ['pointerleave','blur','click'])button.addEventListener(event,()=>{tooltip.hidden=true});
 };
 for(const button of document.querySelectorAll('#tabs39 button,#strip button,#lab button'))attachTip(button);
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
 new MutationObserver(()=>{
  if($('combat794-actions')?.parentElement?.parentElement===motionPanel)renderClips();
 }).observe(motionPanel,{childList:true});
 new MutationObserver(renderClips).observe($('clipSelect'),{childList:true,subtree:true});
 renderClips();
 inspect();focus='model';updateSplit();
 const explicit=embedded||requestedSubject||requestedVersion;
 if(explicit){focus='';updateSplit()}
 else window.openRoom().catch(fail);
 if(explicit)loadSources();
})();
