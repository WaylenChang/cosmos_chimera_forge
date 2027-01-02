'use strict';
const $=id=>document.getElementById(id),T=THREE,params=new URLSearchParams(location.search);
const renderer=new T.WebGLRenderer({antialias:true,alpha:false,preserveDrawingBuffer:true});
const pane=$('scene'),canvas=renderer.domElement;
renderer.outputEncoding=T.sRGBEncoding;renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
pane.prepend(canvas);renderer.setScissorTest(true);
const S=window.compare={ready:false,banks:{},views:[],role:'attack',cursor:0,playing:false,serial:0};
const names={attack:'攻擊',follow:'追擊',guard:'防禦',block:'格擋',parry:'彈反',evade:'閃避'};
let zoom=1,yaw=1.0,pitch=.11,manualFraming=false;
const refs=S.references=comparisonSources({el:$,three:T,room:S,stop:()=>play(false),redraw:draw,clock:local,view:()=>({yaw,pitch,zoom}),seek});
function camera(){
 [yaw,pitch]={oblique:[1,.11],side:[Math.PI/2,.065],face:[0,.06],back:[Math.PI,.13],top:[.01,1.48]}[$('preset').value];
 if($('track').value==='hilt'&&$('preset').value==='oblique'){yaw=.09;pitch=.50}
 zoom=1;draw();
}
function stop(err){S.ready=false;$('alert').hidden=false;$('alert').textContent=String(err);console.error(err)}
function destroy(v){
 v.mixer.stopAllAction();v.mixer.uncacheRoot(v.root);
 v.scene.traverse(o=>{o.geometry?.dispose();o.material?.dispose();o.skeleton?.dispose?.()});
}
function lights(scene){
 scene.add(new T.HemisphereLight(0xe0f2ff,0xaac5cc,.83));
 for(const [x,y,z,strength,color] of [[2,6,5,1.23,0xffebd6],[-2,3,-4,.89,0x89bfff],[-5,1,1,.48,0xb7e2ff]]){
  const l=new T.DirectionalLight(color,strength);l.position.set(x,y,z);scene.add(l);
 }
}
const poleStems=new Set(['axe_2h','axe_hammer_2h','spear_2h','banner_2h','staff_2h','scythe']);
const singleStems=new Set(['dual','sword_1h','sword_shield_guard','axe_1h','dagger_wand_1h']);
const singles={sourceAF:['QAD','QAF'],linkAF:['QAD','QAF'],sourceEAF:['QAE','QAF'],linkEAF:['QAE','QAF'],sourceAE:['QAD','QAE'],linkAE:['QAD','QAE'],sourceAD:['QAC','QAD'],linkAD:['QAC','QAD'],sourceAC:['QAB','QAC'],linkAC:['QAB','QAC'],sourceAB:['QAA','QAB'],linkAB:['QAA','QAB'],sourceAA:['QZ','QAA'],linkAA:['QZ','QAA'],sourceZ:['QY','QZ'],linkZ:['QY','QZ'],sourceXZ:['QX','QZ'],linkXZ:['QX','QZ'],sourceY:['QX','QY'],linkY:['QX','QY'],sourceX:['QW','QX'],linkX:['QW','QX'],sourceW:['QV','QW'],linkW:['QV','QW'],sourceV:['Q0','QV'],craftV:['QD','QV'],linkV:['Q0','QV'],sourceU:['Q0','QU'],craftU:['QD','QU'],linkU:['Q0','QU'],sourceT:['Q0','QT'],craftT:['QQ','QT'],linkT:['Q0','QT'],draftQ:['Q0','QD'],sourceQ:['Q0','QQ'],craftQ:['QD','QQ'],linkQ:['Q0','QQ']};
for(const [id,title] of Object.entries({sourceAF:'單手 · AD × AF 逐招',linkAF:'單手 · AD × AF 連招',sourceEAF:'單手 · AE × AF 逐招',linkEAF:'單手 · AE × AF 連招',sourceAE:'單手 · AD × AE 逐招',linkAE:'單手 · AD × AE 連招',sourceAD:'單手 · AC × AD 逐招',linkAD:'單手 · AC × AD 連招',sourceAC:'單手 · AB × AC 逐招',linkAC:'單手 · AB × AC 連招',sourceAB:'單手 · AA × AB 逐招',linkAB:'單手 · AA × AB 連招',sourceAA:'單手 · Z × AA 逐招',linkAA:'單手 · Z × AA 連招',sourceZ:'單手 · Y × Z 逐招',linkZ:'單手 · Y × Z 連招',sourceXZ:'單手 · X × Z 逐招',linkXZ:'單手 · X × Z 連招',sourceY:'單手 · X × Y 逐招',linkY:'單手 · X × Y 連招',sourceX:'單手 · W × X 逐招',linkX:'單手 · W × X 連招',sourceW:'單手 · V × W 逐招',linkW:'單手 · V × W 連招',sourceV:'單手 · 828C 原版 × V',craftV:'單手 · 雛型 × V',linkV:'單手 · 原版 × V 連招',sourceU:'單手 · 828C 原版 × U',craftU:'單手 · 雛型 × U',linkU:'單手 · 原版 × U 連招',sourceT:'單手 · 828C 原版 × T',craftT:'單手 · Q × T 持握',linkT:'單手 · 原版 × T 連招',draftQ:'單手 · 原版 × 雛型',sourceQ:'單手 · 828C 原版 × Q',craftQ:'單手 · 雛型 × Q',linkQ:'單手 · 原版 × Q 連招'}))$('old').add(new Option(title,id));
const poleViews={...singles,sourceL:['PF','PL'],linkL:['PK','PL'],sourceK:['PF','PK'],linkK:['PJ','PK'],sourceJ:['PF','PJ'],linkJ:['PI','PJ'],sourceI:['PF','PI'],linkI:['PH','PI'],linkH:['baseH','PH'],proto:['P0','PA'],poles:['P0','PA','PB'],chain:['PA','PB'],refine:['PA','PB','PC'],polish:['PB','PC'],reach:['PC','PD'],linkD:['PC','PD'],sourceA:['PD','PM'],sourceE:['PD','PE'],craft:['PM','PE'],linkE:['PD','PE'],originalF:['P0','PF'],beforeF:['PC','PF'],draftF:['PE','PN'],sourceF:['PE','PF'],craftF:['PN','PF','PO','PG'],linkF:['PE','PF'],draftG:['PF','PO'],craftG:['PO','PG'],sourceG:['PF','PG'],linkG:['PF','PG']};
for(const [id,title] of [['sourceL','長兵器 F × L · 影片與輸入骨架'],['linkL','雙手近戰 K × L · 同步連招'],['sourceK','長兵器 F × K · 影片與輸入骨架'],['linkK','雙手近戰 J × K · 同步連招'],['sourceJ','長兵器 F × J · 影片與輸入骨架'],['linkJ','雙手近戰 I × J · 同步連招'],['sourceI','長兵器 F × I · 影片與輸入骨架'],['linkI','雙手近戰 H × I · 同步連招'],['linkH','雙手近戰 H · 單招與順勢連段'],['proto','雙手近戰 · 828C × A'],['poles','雙手近戰 · 828C × A × B'],['chain','雙手近戰 · A 收勢 × B 連招'],['refine','雙手近戰 · A × B × C 精修'],['polish','雙手近戰 · B × C 同步連招'],['reach','雙手近戰 · C × D 長距離與術式'],['linkD','雙手近戰 · C × D 同步連招'],['sourceA','獨立骨架 · D × E 初稿'],['sourceE','獨立骨架 · D × E'],['craft','獨立骨架 · E 初稿 × 精修'],['linkE','獨立骨架 · D × E 連招'],['originalF','分武器演出 · 828C × F'],['beforeF','分武器演出 · C × F'],['draftF','分武器演出 · E × F 初稿'],['sourceF','分武器演出 · E × F'],['craftF','分武器演出 · F 初稿 × 精修'],['linkF','分武器演出 · E × F 連招'],['draftG','動作雛型 · F × G 初稿'],['craftG','動作精修 · G 初稿 × G'],['sourceG','長刺與亂舞 · F × G'],['linkG','長刺與亂舞 · F × G 連招']])
 $('old').add(new Option(title,id));
const toolOf=v=>v.row.revision>=26?v.root.children.find(o=>o.name.endsWith((v.row.clips[v.bound]?.event?.key||v.row.clips[v.bound]?.working||'').split('-')[0])&&o.name.startsWith('Tool'))||v.root.children.find(o=>o.name.startsWith('Tool54_')):v.root.getObjectByName('Tool54_Kit499sword')||
 (v.pack.parser.json.asset.extras?.stage&&v.root.children.find(o=>o.name.startsWith('Tool54_')));
function endOf(v,tip,id){
 if([35,36,37,38,39,40,41].includes(v.row.revision)&&(v.row.clips[id]?.event?.key||v.row.clips[id]?.working||'').includes('shield'))return new T.Vector3(0,0,.18);
 const p=v.pack.parser.json.asset.extras?.physics?.workingPoint;
 if(!p)return new T.Vector3(0,tip,0);
 return new T.Vector3(p[0],p[1],p[2]*(v.row.clips[id]?.event.face||1));
}
async function open(choice,stem){
 const controlH=choice==='baseH';
 if(controlH)choice=stem==='sword_2h'?'R10':reachStems.has(stem)?'PG':'PC';
 const single=choice.startsWith('Q');const pole=single||['PL','PK','PJ','PI','PH','P0','PA','PB','PC','PD','PM','PE','PN','PF','PO','PG'].includes(choice);

 const original=choice==='828';
 const revision=single?({Q0:26,QD:27,QQ:28,QT:29,QU:30,QV:31,QW:32,QX:33,QY:34,QZ:35,QAA:36,QAB:37,QAC:38,QAD:39,QAE:40,QAF:41})[choice]:pole?({PL:25,PK:24,PJ:23,PI:22,PH:21,P0:0,PA:11,PB:12,PC:13,PD:14,PM:15,PE:16,PN:17,PF:18,PO:19,PG:20})[choice]:original?0:choice==='R10'?10:choice==='R9'?9:choice==='R8'?8:choice==='R7'?7:choice==='R6'?6:choice==='R5'?5:choice==='R4'?4:choice==='R3'?3:2;
 const prior=choice==='priorA'||choice==='priorB',v=pole||original||revision>2?'B':prior?choice.slice(-1):choice;
 const remake=pole||!prior&&stem==='sword_2h'&&(v==='A'||v==='B');
 const base=S.banks[v].rows.find(r=>r.stem===stem);
 const filename=stem+(single?'_sq'+choice.slice(1):pole?'_p'+choice[1]:original?'_828':remake?'_r'+revision:'');
 const url='/'+v+'/'+filename+'.glb',pack=await new T.GLTFLoader().loadAsync(url),root=pack.scene;
 let row=base;
 if(remake){
  const json=pack.parser.json;
  if(pole&&choice==='PA'){
   json.asset.extras.transitions={low:{low:[]}};
   for(const a of json.animations)Object.assign(a.extras,{start:'low',end:'low'});
  }
  if(json.asset.extras.control!==base.sha256||json.asset.extras.revision!==revision)throw Error('大劍版本不符');
  row={...base,sha256:undefined,revision,clips:Object.fromEntries(json.animations.map(a=>[a.name,a.extras]))};
 }
 if(['QW','QX','QY','QZ','QAA','QAB','QAC','QAD','QAE','QAF'].includes(choice))await installW(pack,row);
 const scene=new T.Scene(),lens=new T.OrthographicCamera(-2,2,2,-2,.01,90),mixer=new T.AnimationMixer(root);
 const color={A:0x1d2934,B:0x152d34,oldA:0x1b2633,oldB:0x1b2633}[v];
 scene.background=new T.Color(color);scene.fog=new T.Fog(color,13,22);lights(scene);
 root.traverse(o=>{if(o.isMesh){o.frustumCulled=false;if(!o.geometry.attributes.normal)o.geometry.computeVertexNormals()}});
 const grid=new T.GridHelper(24,choice==='R10'||choice==='R9'||(choice==='R8'&&$('old').value==='stance')?240:48,0x6b9aab,0x456679);
 grid.material.transparent=true;grid.material.opacity=.33;
 const bones=new T.SkeletonHelper(root);bones.renderOrder=9;bones.material.depthTest=false;bones.material.transparent=true;
 const shadows=[];
 for(const foot of ['LeftFoot','RightFoot']){
  const o=new T.Mesh(new T.CircleGeometry(.15,24),new T.MeshBasicMaterial({color:0x070b10,transparent:true,depthWrite:false}));
  o.rotation.x=-Math.PI/2;o.scale.y=.51;o.anchor=root.getObjectByName(foot);scene.add(o);shadows.push(o);
 }
 const label={oldA:'舊 A',oldB:'舊 B',A:'新 A',B:'新 B'}[v];
 const el=document.createElement('article');el.innerHTML='<h3></h3><a download title="下載這個版本的 9 段動作">⤓</a><p></p><output></output>';
 el.querySelector('h3').textContent=single?({Q0:'828C · 原版轉移',QD:'D · 換握雛型',QQ:'Q · 單手近戰',QT:'T · 握持與盾位',QU:'U · 單手近戰',QV:'V · 原版',QW:'W · 支撐與換握',QX:'X · 刺擊與直劈',QY:'Y · 輪斬與重心',QZ:'Z · 換握與盾衝',QAA:'AA · 握柄與直立迴旋',QAB:'AB · 蹬轉與承重',QAC:'AC · 原地起跳與一圈斬',QAD:'AD · 空中平衡與踏轉',QAE:'AE · 進動與全圈橫斬',QAF:'AF · 動態平衡與原姿迴旋'})[choice]:pole?({PL:'L · 發力與彈反',PK:'K · 收招與換腳',PJ:'J · 握持與落腳',PI:'I · 控距與重擊',PH:'H · 順勢連段',P0:'828C · 原動作轉移',PA:'A · 握持雛型',PB:'B · 全身與連招',PM:'E 初稿 · 來源重定向',PE:'E · 獨立骨架精修',PO:'G 初稿 · 動作重定向',PG:'G · '+({spear_2h:'滑握連刺',banner_2h:'架旗送刺',staff_2h:'潮汐掌法與亂舞',scythe:'燼火回勾與亂舞'})[stem],PN:'F 初稿 · 動作重定向',PF:'F · '+({spear_2h:'持尾長刺',banner_2h:'滑握送旗',staff_2h:'潮汐掌法',scythe:'燼火收割'})[stem],PC:'C · 握持與回收',PD:'D · '+({spear_2h:'滑握長刺',banner_2h:'持尾送旗',staff_2h:'流光掌印',scythe:'燼火回勾'})[stem]})[choice]:original?'828C · 原動作轉移':revision===10?'R10 · 起跳與承重緩衝':revision===9?'R9 · 支撐腳與重心':revision===8?'R8 · 順勢連招':revision===7?(params.get('view')==='drive'?'R7 · 逐招收勢':'R7 · 慣性銜接'):revision===6?'R6 · 大劍全套':revision===5?'R5 · 雙手握持':revision===4?'R4 · 全身協調':revision===3?'R3 · 原版重製':prior?'前版 '+v:remake?'R2 · '+v+(v==='B'?' 精修':' 打底'):label+'　'+(v==='B'?'精修':v==='A'?'重製':'對照');
 const a=el.querySelector('a');a.href=url;a.title='下載此版本的 '+pack.animations.length+' 段動作';a.download=v+'-'+filename+'.glb';
 if(controlH)el.querySelector('h3').textContent=choice.replace(/^P/,'')+' · 單招完整收勢';
 scene.add(root,bones,grid);
 return {v,row,fx:poleElements(T,root,[21,22,23,24,25].includes(revision)?{...row,revision:20}:row),scene,grid,lens,root,pack,mixer,bones,el,shadows,hips:root.getObjectByName('Hips'),clock:el.querySelector('output')};
}
async function loadBanks(){
 const serial=++S.serial;S.ready=false;
 const stem=$('weapon').value;
 const sword=stem==='sword_2h';
 const layouts={...poleViews,landing:['R9','R10'],stance:['R8','R9'],drive:['R7','R8'],flow:['R6','R7'],library:['828','R6'],project:['oldA',sword?'R5':'B'],grip:['R4','R5'],hands:['oldA','R4','R5'],r4:['oldA','R4'],r2:['oldA','B'],r3:['oldA','R3'],
  coordination:['R3','R4'],sequence:['oldA','R3','R4'],three:['oldA','B','R3']};
 const picker=$('old');
 for(const option of picker.options){
  if(option.value in singles)option.disabled=option.hidden=!singleStems.has(stem);
  else if(['linkH','linkI','linkJ','linkK','linkL'].includes(option.value))option.disabled=option.hidden=!sword&&!poleStems.has(stem);
  else if(option.value in poleViews)option.disabled=option.hidden=!poleStems.has(stem)||poleViews[option.value].some(v=>['PD','PM','PE','PN','PF','PO','PG'].includes(v))&&!reachStems.has(stem);
  else if(option.value.startsWith('prior')||option.value in layouts&&option.value!=='project')option.disabled=option.hidden=!sword;
 }
 if(picker.value in singles&&!singleStems.has(stem))picker.value='project';
 if(!(picker.value in singles)&&picker.value in poleViews&&!poleStems.has(stem)&&!(sword&&['linkH','linkI','linkJ','linkK','linkL'].includes(picker.value)))picker.value=sword?'landing':'project';
 if(poleViews[picker.value]?.some(v=>['PD','PM','PE','PN','PF','PO','PG'].includes(v))&&!reachStems.has(stem))picker.value=picker.value==='linkD'?'polish':'refine';
 if(!sword&&!(picker.value in poleViews)&&picker.value in layouts)picker.value='project';
 if(!(picker.value in layouts)&&sword&&S.views[0]?.row.stem!=='sword_2h')picker.value='priorB';
 else if(!sword&&picker.value.startsWith('prior'))picker.value='oldB';
 const choices=layouts[picker.value]||[picker.value,'A','B'];
 const views=await Promise.all(choices.map(v=>open(v,stem)));
 if(serial!==S.serial){views.forEach(destroy);return}
 if(choices[1]==='QZ'){
  const v=views[0],clips=v.row.clips;
  const fallback={idle_forward:'idle',adv_watch_forward:'adv_watch',atk_shield_charge_start:'guard',atk_shield_charge_loop:'run',atk_shield_charge_finish:'block'};
  for(const [id,base] of Object.entries(fallback)){
   if(!views[1].row.clips[id])continue;
   const clip=T.AnimationClip.findByName(v.pack.animations,base).clone();
   clip.name=id;v.pack.animations.push(clip);
   clips[id]={...clips[base],label:choices[0][1]+' 無此招 · 對照 '+clips[base].label,controlOnly:true};
  }
 }
 S.pair=views.length===2;
 S.projectRevision=views.at(-1).row.revision>2?views.at(-1).row.revision:0;
 if(picker.value in layouts){
  if(choices[0]==='oldA')views[0].el.querySelector('h3').textContent='專案原版 · 828C';
  if(choices[1]==='B')views[1].el.querySelector('h3').textContent=sword?'R2 B · 鏡像精修':'最新版 · B';
 }
 S.views.forEach(destroy);S.views=views;$('views').replaceChildren(...views.map(v=>v.el));
 $('back').href='/?weapon='+stem;
 S.single=picker.value in singles;S.poles=picker.value in poleViews;S.polish=['linkL','linkK','linkJ','linkI','polish','linkD','linkE','linkF','linkG'].includes(picker.value);S.inertia=['linkAF','linkEAF','linkAE','linkAD','linkAC','linkAB','linkAA','linkZ','linkXZ','linkY','linkX','linkW','linkV','linkU','linkT','linkQ','linkH','linkI','linkJ','linkK','linkL'].includes(picker.value);S.chain=S.inertia||picker.value==='chain'||S.polish;
 S.landing=picker.value==='landing';S.stance=S.polish||S.landing||picker.value==='stance';S.drive=S.chain||S.stance||picker.value==='drive';S.flow=S.drive||picker.value==='flow';
 $('catalog6').parentElement.firstChild.nodeValue=S.poles?'武器動作 ':'大劍動作 ';
 $('catalog6').setAttribute('aria-label',S.single?'單手近戰全部動作':S.poles?'雙手近戰全部動作':'大劍全部動作');
 $('elements').hidden=!views.at(-1).fx;
 $('trail').textContent=S.poles?'打擊端軌跡':'劍尖軌跡';
 $('trail').title=S.poles?'查看各武器的打擊端':'從起手到目前的劍尖軌跡';
 $('track').querySelector('[value=hilt]').textContent=S.poles?'鎖定握柄':'鎖定劍柄';
 S.library=S.poles||S.flow||picker.value==='library';
 $('flowBar').hidden=!S.flow;
 $('sync').disabled=S.flow;
 if(S.flow)$('sync').value='seconds';
 $('catalogBar').hidden=!S.library;
 const raw=$('refMode').querySelector('[value=rig]');
 raw.disabled=S.library&&!(S.projectRevision>=15&&!S.flow);
 raw.textContent=S.projectRevision>=15?'動作輸入骨架':'原始骨架';
 if(S.projectRevision>=15&&!S.flow&&params.get('rig')==='1'&&!S.initialized)$('refMode').value='rig';
 if(S.library){
  if(!views[1].row.clips[S.role])S.role='attack';
  if(raw.disabled&&$('refMode').value==='rig')$('refMode').value='none';
  const clips=views[1].row.clips;
  const families={atk:'攻擊',adv:'移動與待機',def:'防禦',hit:'受擊',wpn:'舊制相容'};
  $('catalog6').replaceChildren(...Object.entries(families).map(([group,label])=>{
   const g=document.createElement('optgroup');g.label=label;
   for(const [id,c] of Object.entries(clips))if(c.id.startsWith('chr_'+group+'_'))g.append(new Option(c.label.replace(/^大劍・?/,''),id));
   return g;
  }));
  if(S.flow){
   $('flowNext').replaceChildren(...Array.from($('catalog6').children,e=>e.cloneNode(true)));
   $('flowNext').value=findRole('atk_front')||findRole('atk_reap')||'follow';
  }
  if(!S.initialized){
   const slot=Object.keys(clips).find(k=>k===params.get('role')||clips[k].id===params.get('role')||clips[k].route===params.get('role'));
   if(slot&&!clips[slot].transition)S.role=slot;
  }
 }
 S.initialized=true;
 if(S.flow&&!S.seenFlow){
  S.seenFlow=true;
  flow.pending=(params.get('queue')||'').split(',').map(findRole).filter(Boolean);
 }else flow.pending=[];
 flow.base.set(0,0,0);flow.turn=0;flow.played=[];flow.finishLocked=false;
 if(!S.library&&!Object.hasOwn(names,S.role))S.role='attack';
 $('alert').hidden=true;S.ready=true;select(S.role,true);
}
// Keep one actor live across state changes. A route already under way is never cancelled.
const flow={played:[],pending:[],base:new T.Vector3(),destination:null,parts:[],turn:0};
function shortName(r){return S.views[1].row.clips[r].label.replace(/^大劍・?/,'')}
function findRole(s){
 const clips=S.views[1].row.clips;
 return Object.keys(clips).find(k=>!clips[k].transition&&[k,clips[k].id,clips[k].route].includes(s));
}
function releaseTrace(v){
 if(!v.trace)return;
 v.scene.remove(v.trace);v.trace.geometry.dispose();v.trace.material.dispose();v.trace=null;
}
function repeatPhase(){return [35,36,37,38,39,40,41].includes(S.projectRevision)&&!flow.played.length&&['atk_flurry_loop','atk_shield_charge_loop'].includes(S.role)}
function repeatChain(){return $('repeat').classList.contains('on')&&(flow.played.length>0||repeatPhase())}
function choicesQ(){return singles[$('old').value][1]}
// Construct only the requested bridge. Both endpoint clips stay immutable.
function singleJoin(v,from,to){
 const clips=v.row.clips,meta=v.pack.parser.json.asset.extras;
 const a=clips[from],b=clips[to],id='sq_'+from+'__'+to;
 if(clips[id]||!b.event.at||!(a.event.at||['guard','block','parry','evade'].includes(from)))return;
 const last=Math.max(a.event.tick||Math.floor(a.frames*(from==='evade'?.8:.58)),...Object.values(a.event.accents||{}));
 const depart=Math.min(a.frames-3,last+Math.round(.052*a.frames));
 const entry=/jump|roll|dash|sneak|rise/.test(b.route);
 const resume=entry?0:Math.max(0,b.event.tick-Math.floor(b.frames*.13));
 const span=entry?38:36, times=Float32Array.from({length:span+1},(_,i)=>i/120);
 const A=T.AnimationClip.findByName(v.pack.animations,from),B=T.AnimationClip.findByName(v.pack.animations,to);
 const hip=new T.Vector3().fromArray(a.hips[depart]),goal=new T.Vector3().fromArray(b.hips[resume]);
 const delta=hip.clone().sub(goal);delta.y=0;
 const tracks=[],samples=new Map();
 for(const t of A.tracks){
  const other=B.tracks.find(x=>x.name===t.name);
  const x=t.createInterpolant(),y=other.createInterpolant(),rot=t.name.endsWith('.quaternion');
  const values=[],valuesByFrame=[];
  for(let i=0;i<=span;i++){
   const r=i/span,w=r*r*(3-2*r);
   const p=rot?new T.Quaternion():new T.Vector3(),q=p.clone();
   p.fromArray(x.evaluate((depart+Math.min(i,7))/120));
   q.fromArray(y.evaluate(Math.max(0,resume-Math.min(span-i,7))/120));
   if(t.name==='Hips.position'||(t.name.startsWith('Tool')&&t.name.endsWith('.position')))q.add(delta);
   if(rot)p.slerp(q,w);else p.lerp(q,w);
   valuesByFrame.push(p);values.push(...p.toArray());
  }
  samples.set(t.name,valuesByFrame);
  tracks.push(new t.constructor(t.name,times,Float32Array.from(values)));
 }
 // Prop positions follow FK through the bridge. For a change in grip, rotate
 // about the retained index/thumb pinch and extend the other three fingers.
 const read=(o,key,i)=>samples.get(o.name+'.'+key)[i];
 const set=(o,key,i,p)=>{const t=tracks.find(x=>x.name===o.name+'.'+key);p.toArray(t.values,i*t.getValueSize())};
 const swaps=[];
 for(const [index,key] of meta.props.entries()){
  const tool=v.root.children.find(o=>o.name.startsWith('Tool'+(54+index)+'_'));
  if(!tool||read(tool,'scale',0).x===0)continue;
  const s=/left|shield/.test(key)?1:-1,side=s>0?'Left':'Right',hand=v.root.getObjectByName(side+'Hand');
  const chain=[];for(let o=hand;o&&o!==v.root;o=o.parent)chain.unshift(o);
  const f0=a.turns[key][depart],f1=b.turns[key][resume];
  const change=Math.abs(f0-f1)>.5;
  if(change)swaps.push(side);
  const rel=[];
  for(let i=0;i<=span;i++){
   const p=new T.Vector3(),q=new T.Quaternion();
   for(const o of chain){
    p.add(read(o,'position',i).clone().applyQuaternion(q));
    if(v.row.stem==='dual'&&s===1&&o.name==='LeftUpperArm'&&['guard','block','parry'].includes(from)){
     // Uncross the covering blade before the low hand comes forward.
     const r=i/span,arc=.86*Math.sin(Math.PI*r)**2*(1.4-.8*r);
     const yaw=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),arc);
     const local=q.clone().invert().multiply(yaw).multiply(q);
     const arm=read(o,'quaternion',i).premultiply(local);
     set(o,'quaternion',i,arm);
    }
    q.multiply(read(o,'quaternion',i));
   }
   p.add(new T.Vector3(s*.052,-.026,0).applyQuaternion(q));
   set(tool,'position',i,p);
   rel.push(q);
  }
  const local=i=>rel[i].clone().invert().multiply(read(tool,'quaternion',i));
  const start=local(0),end=local(span);
  if(change){
   const axis=new T.Vector3(0,1,0);
   const expect=new T.Quaternion().setFromAxisAngle(axis,s*Math.PI*(f1-f0)).multiply(start);
   const adjust=expect.invert().multiply(end);
   for(let i=0;i<=span;i++){
    const r=i/span,w=r*r*(3-2*r),open=.84*Math.sin(Math.PI*w)**2;
    const turn=new T.Quaternion().setFromAxisAngle(axis,s*Math.PI*(f1-f0)*w);
    set(tool,'quaternion',i,rel[i].clone().multiply(turn).multiply(start).multiply(new T.Quaternion().slerp(adjust,w)));
    for(const digit of ['Middle','Ring','Little'])for(const joint of ['Proximal','Intermediate','Distal']){
     const bone=v.root.getObjectByName(side+digit+joint);
     set(bone,'quaternion',i,read(bone,'quaternion',i).clone().slerp(new T.Quaternion(),open));
    }
   }
  }else{
   for(let i=0;i<=span;i++){
    const r=i/span;
    set(tool,'quaternion',i,rel[i].clone().multiply(start.clone().slerp(end,r*r*(3-2*r))));
   }
  }
 }
 const c={id,depart,resume,swaps,frames:span+1,duration:span/120,delta:delta.toArray(),transition:true,combo:true,event:{},working:b.event.key,label:swaps.length?'換握 → '+b.label:'帶勢 → '+b.label};
 Object.defineProperty(clips,id,{value:c,enumerable:false});
 v.pack.animations.push(new T.AnimationClip(id,c.duration,tracks));
 (meta.combinations[from]??={})[to]=id;
}

// Materialize the small set of packed W edges actually requested by the user.
// Standalone clips retain ordinary glTF animation channels.
async function installW(pack,row){
 const meta=pack.parser.json.asset.extras;
 if(!((meta.revision===32&&meta.stage==='SQW')||(meta.revision===33&&meta.stage==='SQX')||(meta.revision===34&&meta.stage==='SQY')||(meta.revision===35&&meta.stage==='SQZ')||(meta.revision===36&&meta.stage==='SQAA')||(meta.revision===37&&meta.stage==='SQAB')||(meta.revision===38&&meta.stage==='SQAC')||(meta.revision===39&&meta.stage==='SQAD')||(meta.revision===40&&meta.stage==='SQAE')||(meta.revision===41&&meta.stage==='SQAF')))throw Error('W 版本不符');
 const buffer=await pack.parser.getDependency('bufferView',meta.edgeView);
 const nodes=pack.parser.json.nodes;
 const stride=215+10*meta.props.length;
 for(const [id,e] of Object.entries(meta.edges)){
  const label=(e.mode==='out'?'收勢':e.mode==='in'?'入勢':e.swaps.length?'換握':'帶勢')+' → '+row.clips[e.last].label;
  const edge={...e,label,id,transition:true,combo:e.mode==='queue',event:{},duration:(e.frames-1)/120,working:row.clips[e.last].event.key,start:e.first,end:e.last};
  Object.defineProperty(row.clips,id,{value:edge,enumerable:false});
 }
 row.expand=id=>{
  const e=meta.edges[id];
  if(!e||T.AnimationClip.findByName(pack.animations,id))return;
  const n=1+(e.frames-1)*e.density,times=Float32Array.from({length:n},(_,i)=>i/(120*e.density));
  const x=new Float32Array(buffer,4*e.offset,n*stride),tracks=[];
  function put(node,prop,k,size){
   const values=new Float32Array(n*size);
   for(let i=0;i<n;i++)for(let j=0;j<size;j++)values[i*size+j]=x[i*stride+k+j];
   const Key=size===4?T.QuaternionKeyframeTrack:T.VectorKeyframeTrack;
   tracks.push(new Key(nodes[node].name+'.'+prop,times,values));
  }
  put(1,'position',0,3);
  for(let i=0;i<53;i++)put(i,'quaternion',3+4*i,4);
  for(let i=0;i<meta.props.length;i++){
   const k=215+10*i;
   put(54+i,'position',k,3);put(54+i,'quaternion',k+3,4);put(54+i,'scale',k+7,3);
  }
  pack.animations.push(new T.AnimationClip(id,(e.frames-1)/120,tracks));
 };
}
// Keep the V side on its own authored cut and resume frames, including its
// earlier roll markers. Never modify or time-stretch V to match the new cut.
function referenceW(v,time,advance=false){
 const ref=flow.ref,from=ref.startV||0;
 const id='sq_'+S.role+'__'+flow.destination;
 const cut=flow.combo?v.row.clips[id]:null;
 const cur=v.row.clips[S.role],stop=cut?cut.depart:cur.frames-1;
 const length=(stop-from)/120;
 if(advance){
  ref.startV=cut?cut.resume:0;
  ref.offset.add(new T.Vector3().fromArray((cut||cur).delta));
  return;
 }
 const edge=cut&&time>=length;
 const clip=edge?cut:cur;
 bindPart(v,edge?id:S.role);
 v.root.position.copy(ref.offset);
 v.el.querySelector('p').textContent=clip.label;
 return [edge?Math.min(clip.duration,time-length):Math.min(stop/120,time+from/120),clip.duration];
}

// Keep the W comparison on its own queue and recovery curves. Match only
// the end of the comparison interval if the two transfers differ in length.
function referenceX(v,time,advance=false){
 const ref=flow.ref, clips=v.row.clips, from=ref.fromW||0;
 const id='sq_'+S.role+'__'+flow.destination, cut=flow.combo?clips[id]:null;
 const segments=[[S.role,from,cut?cut.depart:clips[S.role].frames-1]];
 if(cut)segments.push([id,0,cut.frames-1]);
 else if(S.projectRevision===35){
  if(!flow.combo)for(const item of flow.parts.slice(1)){
   const edge=item.clip;
   const key=edge.mode==='out'?'out_'+clips[edge.first].end:'in_'+clips[edge.last].start;
   if(!clips[key])throw Error('Control missing '+key);
   segments.push([key,0,clips[key].frames-1]);
  }
 }else for(const part of flow.parts.slice(1))segments.push([part.id,0,clips[part.id].frames-1]);
 const length=segments.reduce((n,[id,a,b])=>n+(b-a)/120,0);
 let t=time;
 if(length>S.duration&&length>0)t*=length/S.duration;
 const origin=ref.offset.clone();
 for(const seg of segments){
  const [key,a,b]=seg,duration=(b-a)/120,clip=clips[key];
  if(!advance&&(t<duration||seg===segments.at(-1))){
   v.row.expand(key);bindPart(v,key);v.root.position.copy(origin);
   v.el.querySelector('p').textContent=clip.label;
   return [(a/120)+Math.min(duration,Math.max(0,t)),clip.duration];
  }
  if(b===clip.frames-1)origin.add(new T.Vector3().fromArray(clip.delta));
  t-=duration;
 }
 if(advance){ref.offset.copy(origin);ref.fromW=cut?cut.resume:0}
}

function planFlow(){
 const v=S.views[1],clips=v.row.clips,current=clips[S.role],next=flow.pending[0]||(repeatChain()?flow.played[0]||S.role:S.role);
 const old=S.cursor*S.duration||0;
 const meta=v.pack.parser.json.asset.extras;
 if(S.single&&(flow.pending.length||repeatChain()))singleJoin(S.projectRevision===32?S.views[0]:v,S.role,next);
 const stages=meta.transitions[current.end][clips[next].start];
 const offset=new T.Vector3(),from=flow.resume||0;
 let elapsed=0;
 if(S.drive)releaseTrace(v);
 if(S.polish)releaseTrace(S.views[0]);
 flow.destination=next;flow.parts=[];flow.nextFrame=0;flow.late=false;flow.combo=false;
 function append(id,first=0,until=clips[id].frames-1){
  v.row.expand?.(id);
  const clip=clips[id],start=elapsed,origin=offset.clone();
  elapsed+=(until-first)/120;
  flow.parts.push({id,clip,start,end:elapsed,origin,from:first/120});
  if(until===clip.frames-1)offset.add(new T.Vector3().fromArray(clip.delta));
 }
 if(S.drive&&(flow.pending.length||repeatChain())&&(S.single?!!meta.combinations[S.role]?.[next]:current.event.at&&clips[next].event.at)){
  // A spinning exit meets a spinning entry at speed. Enter or leave that turn
  // through its authored start/finish if the other attack isn't rotating yet.
  const finish=current.end==='spin',wind=clips[next].start==='spin';
  const a=finish?findRole('atk_whirlwind_finish'):S.role;
  const b=wind?findRole('atk_whirlwind_start'):next;
  const id=meta.combinations[a]?.[b],cut=clips[id];
  if(!cut)throw Error('缺少連招 '+a+' → '+b);
  if(finish&&wind){
   append(S.role,from);flow.combo=true;
  }else if(finish||old<=(cut.depart-from)/120+1e-7){
   if(finish)append(S.role,from);
   append(a,finish?0:from,cut.depart);
   append(id);
   if(wind)append(b,cut.resume);
   else flow.nextFrame=cut.resume;
   flow.combo=true;
  }else flow.late=true;
 }
 if(!flow.combo){
  append(S.role,from);
  // In one-shot playback the end stance is the destination. Returning to
  // the selected clip's start would re-arm a completed finisher.
  if(S.inertia&&!flow.pending.length&&!$('repeat').classList.contains('on')){
   if(current.end==='spin')append(findRole('atk_whirlwind_finish'));
   if([35,36,37,38,39,40,41].includes(S.projectRevision)&&['dual','dagger_wand_1h'].includes(v.row.stem)&&current.event.at)append('out_'+S.role);
  }else for(const id of stages){
   if([35,36,37,38,39,40,41].includes(S.projectRevision)&&clips[id].mode==='out'&&clips[id].first===clips[id].last)continue;
   append(id);
  }
 }
 flow.delta=offset;flow.lock=false;
 const event=current.event.at?{...current.event,tick:current.event.tick-from,at:(current.event.tick-from)/120}:current.event;
 v.c={...current,event,duration:elapsed,frames:1+Math.round(elapsed*120)};
 S.duration=elapsed;S.cursor=old/elapsed;
}
// Keep the R7 comparison running on its own clock. Never accelerate its recovery
// to hide the time saved in the R8 queue.
function parallel8(v,t,advance=false){
 const origin=flow.ref.offset.clone();
 for(const item of flow.parts){
  const clip=v.row.clips[item.id];
  if(!advance&&(t<item.end-1e-8||item===flow.parts.at(-1))){
   bindPart(v,item.id);v.root.position.copy(origin);
   v.el.querySelector('p').textContent=clip.label;
   return [Math.max(0,t-item.start)+item.from,clip.duration];
  }
  if(item.end-item.start+item.from>=clip.duration-1e-6)origin.add(new T.Vector3().fromArray(clip.delta));
 }
 if(advance)flow.ref.offset.copy(origin);
}
function advanceReference(){
 if([33,34,35,36,37,38,39,40,41].includes(S.projectRevision))return referenceX(S.views[0],0,true);
 if(S.projectRevision===32)return referenceW(S.views[0],0,true);
 if(S.stance)return parallel8(S.views[0],0,true);
 const clips=S.views[0].row.clips;
 const ref=flow.ref;
 const seq=[S.role,...S.views[0].pack.parser.json.asset.extras.transitions[clips[S.role].end][clips[flow.destination].start]];
 for(const id of seq){
  const clip=clips[id],start=ref.until;
  ref.until+=clip.duration;
  ref.items.push({id,start,end:ref.until,origin:ref.offset.clone(),clip});
  ref.offset.add(new T.Vector3().fromArray(clip.delta));
 }
 ref.clock+=S.duration;
 while(ref.items.length&&ref.items[0].end<=ref.clock+1e-8)ref.items.shift();
}
function reference8(v,dt){
 if([33,34,35,36,37,38,39,40,41].includes(S.projectRevision))return referenceX(v,dt);
 if(S.projectRevision===32)return referenceW(v,dt);
 const ref=flow.ref,t=ref.clock+dt,clips=v.row.clips;
 let item=ref.items.find(x=>t<x.end);
 if(!item){
  let start=ref.until,origin=ref.offset.clone();
  for(const id of [S.role,...v.pack.parser.json.asset.extras.transitions[clips[S.role].end][clips[flow.destination].start]]){
   const clip=clips[id];
   item={id,clip,start,origin:origin.clone()};
   start+=clip.duration;
   if(t<start)break;
   origin.add(new T.Vector3().fromArray(clip.delta));
  }
 }
 bindPart(v,item.id);v.root.position.copy(item.origin);
 v.el.querySelector('p').textContent=item.clip.label;
 return [Math.min(item.clip.duration,Math.max(0,t-item.start)),item.clip.duration];
}



function bindPart(v,id){
 if(v.bound===id)return;
 if(!(S.drive&&(S.polish||v===S.views[1])))releaseTrace(v);
 v.mixer.stopAllAction();
 const a=v.action=v.mixer.clipAction(T.AnimationClip.findByName(v.pack.animations,id));
 a.reset().setLoop(T.LoopOnce,1);a.clampWhenFinished=true;a.play();a.paused=true;v.bound=id;
}
function showQueue(){
 const names=flow.pending.map(shortName);
 $('unqueue').disabled=!names.length&&!flow.played.length;
 if(repeatChain())names.push('↻ '+shortName(flow.played[0]||S.role));
 const txt=names.length?names.slice(0,5).join(' → ')+(names.length>5?' … +'+(names.length-5):''):'按 ＋ 排入下一招。播放中切換動作會排隊，暫停可直接選招。';
 $('change').textContent=S.inertia&&!names.length?'未接招會完整收勢。播放時選下一招可順勢銜接。':txt;
}
function queueRole(r){
 if(!S.ready||!S.flow||!r||!S.views[0].row.clips[r])return;
 const edit=!flow.pending.length&&!flow.lock;
 if(S.drive&&flow.lock&&!flow.pending.length&&!flow.combo&&flow.destination===S.role){
  // Already in the solo return. Finish the committed transfer, then take the
  // queued action without replaying or seeking back into the previous cut.
  const v=S.views[1],clips=v.row.clips,seconds=S.cursor*S.duration;
  const routes=v.pack.parser.json.asset.extras.transitions;
  const port=S.inertia?flow.parts.at(-1).clip.end:clips[S.role].start;
  const path=routes[port][clips[r].start];
  const landed=[35,36,37,38,39,40,41].includes(S.projectRevision)&&flow.parts.at(-1).clip.mode==='out';
  for(const id of landed?path.slice(1):path){
   v.row.expand?.(id);
   const clip=clips[id],origin=flow.delta.clone(),start=S.duration;
   S.duration+=clip.duration;flow.delta.add(new T.Vector3().fromArray(clip.delta));
   flow.parts.push({id,clip,origin,start,end:S.duration,from:0});
  }
  flow.destination=r;flow.late=true;
  v.c.duration=S.duration;v.c.frames=1+Math.round(120*S.duration);S.cursor=seconds/S.duration;
  releaseTrace(v);if(S.polish)releaseTrace(S.views[0]);setupTimeline();marks();
 }else if(flow.lock&&!flow.pending.length)flow.pending.push(flow.destination);
 flow.pending.push(r);
 if(edit){planFlow();setupTimeline();marks()}
 showQueue();draw();
}
function clearPending(){
 if(!S.flow)return;
 flow.pending.length=0;flow.played=[];flow.finishLocked=flow.lock;
 if(flow.lock)flow.pending.push(flow.destination);
 else{planFlow();setupTimeline();marks()}
 showQueue();draw();
}
function chooseRole(r){
 if(S.flow&&S.playing)queueRole(r);
 else select(r);
 if(S.library)$('catalog6').value=S.role;
}
function tickFlow(elapsed){
 const next=flow.destination;
 if(flow.pending.length){
  flow.pending.shift();
  if(!flow.finishLocked)flow.played.push(S.role);
  flow.finishLocked=false;
 }else if(repeatChain()&&flow.played[0]===next){
  flow.pending=[...flow.played.slice(1),S.role];
  flow.played=[];
 }
 if(S.drive){
  advanceReference();
  flow.trail=flow.parts.map(p=>({...p,origin:p.origin.clone().sub(flow.delta)}));
 }
 flow.resume=flow.nextFrame;flow.base.add(flow.delta);flow.turn++;
 select(next,true);
 seek(Math.max(0,elapsed/S.duration));
}
function segment(v,t){
 const item=flow.parts.find(p=>t<p.end-1e-8)||flow.parts.at(-1);
 flow.lock=item!==flow.parts[0];
 bindPart(v,item.id);
 v.root.position.copy(flow.base).add(item.origin);
 $('source').textContent=flow.lock?(item.clip.combo?'順勢　':'銜接　')+shortName(item.id):shortName(S.role)+'　·　'+(flow.late?'已過接點，卸力後銜接':flow.combo?(t>=v.c.event.at?'帶勢':'連招'):v.c.event.at&&t>=v.c.event.at?'卸力與回勢':'主動作');
 v.el.querySelector('p').textContent=item.clip.label;
 return [item.from+Math.max(0,t-item.start),item.clip.duration];
}
$('enqueue').onclick=()=>queueRole($('flowNext').value);
$('unqueue').onclick=clearPending;
Object.assign(S,{queueRole,clearPending,flowState:flow});
function select(role,continuation=false){
 if(!S.ready)return;
 if(!continuation){flow.played=[];flow.pending=[];flow.finishLocked=false;flow.base.set(0,0,0);flow.turn=0}
 if(!continuation||flow.turn===0){flow.resume=0;flow.trail=[];flow.ref={items:[],clock:0,until:0,offset:new T.Vector3()}}
 S.cursor=0;
 S.role=role;
 if(S.library)$('catalog6').value=role;
 $('back').href='/?version='+(S.projectRevision?'R'+S.projectRevision:'B')+'&weapon='+encodeURIComponent($('weapon').value);
 for(const e of $('family').children)e.classList.toggle('on',e.dataset.act===role);
 S.duration=0;
 for(const o of S.views){
  const c=o.row.clips[role];
  o.c=c;o.mixer.stopAllAction();o.bound=role;releaseTrace(o);
  const a=o.action=o.mixer.clipAction(T.AnimationClip.findByName(o.pack.animations,role));
  a.reset();a.setLoop(T.LoopOnce,1);a.clampWhenFinished=true;a.play();a.paused=true;
  S.duration=Math.max(S.duration,c.duration);
  o.el.querySelector('p').textContent=S.library?c.label:o.row.label+' · '+names[role];
 }
 if(S.flow)planFlow();
 const f=S.views.at(-1).row.family;
 const r2=f==='great'&&role==='attack';
 $('trail').hidden=!((S.pair||S.projectRevision)&&r2);
 document.querySelector('a[href="/coverage.json"]').textContent=r2?'前版全武器來源 ↗':'來源與動作對照 ↗';
 document.querySelector('a[href="/checks.json"]').textContent=r2?'前版全武器驗證 ↗':'驗證結果 ↗';
 if(!manualFraming)$('track').value=(S.pair||S.projectRevision)&&r2?'base':['attack','follow'].includes(role)&&['boom','sling','chain','harpoon','blow'].includes(f)?'flight':'hips';
 $('source').textContent='KayKit  /  '+S.views[1].c.donors.join(' + ');
 $('change').textContent={attack:'留意蓄力、支撐腳、武器方向與收勢。',follow:'觀察跑入、踏定、追擊和煞停。',guard:'觀察持械位置與重心高度。',block:'觀察接觸前架勢、卸力和回穩。',parry:'觀察外撥方向與反制後的防守位置。',evade:'觀察重心先移、後撤、換腳及立穩。'}[role];
 if(['sling','chain','harpoon','blow','boom'].includes(f))$('change').textContent+=' 特殊器材軌跡為手工設計。';
 if(r2){
  $('source').textContent='R2　KayKit / Melee_2H_Attack_Slice　鏡像重定向';
  $('change').textContent='右手領劍、踏定橫斬、左側卸力。比較前版護手與左臂的距離。';
 }
 if((S.pair||S.projectRevision)&&r2){
  $('source').textContent='828C 原版　／　R2 B · KayKit 鏡像精修';
  $('change').textContent='原版繞背蓄力，新版從身側起劍。兩版揮向相反，假人臂長不同。';
 }
 if(S.projectRevision===5&&r2){
  $('source').textContent='R5　828C 轉身橫斬 · 雙手握持';
  $('change').textContent='右手靠護手，左手靠柄尾。切到「鎖定劍柄」檢查手指，按 K 看斬點，I 和 O 設定循環。';
 }else if(S.projectRevision===4&&r2){
  $('source').textContent='R4　828C 轉身橫斬 · 全身協調';
  $('change').textContent='觀察支撐腳、骨盆轉向、肩肘伸展和回劍。雙手跟隨劍柄與劍面。';
 }else if(S.projectRevision===3&&r2){
  $('source').textContent='R3　828C 原版轉身橫斬';
  $('change').textContent='保留原版步法和揮擊節奏，重算雙手握點、刃向與回劍。R2 B 與 R3 使用相同假人。';
 }else if(S.projectRevision)$('change').textContent+=' 此段沿用 R2 B。';
 if(S.library){
  const c=S.views[1].c;
  if(!manualFraming)$('track').value='hips';
  document.querySelector('a[href="/coverage.json"]').textContent='前版全武器來源 ↗';
  document.querySelector('a[href="/checks.json"]').textContent='前版全武器驗證 ↗';
  $('trail').hidden=!S.drive&&!c.event.at&&S.views.at(-1).row.revision<13;
  $('source').textContent=c.id;
  $('change').textContent=c.support==='flat'?'右手握柄，左手托劍面。觀察手掌與護手的距離。':c.entry?'接續 '+c.entry[0].replace('chr_adv_sword_2h_','')+'，共用開頭 '+c.entry[2]+' 格原版動作。':c.route.includes('whirlwind')?'旋風斬可分開查看起勢、旋轉和終擊，或選擇連段。':c.event.at?'按 K 查看斬點，切換「鎖定劍柄」檢查握持。':'對照重心、腳步、劍尖與手腕。';
 }
 if(S.flow){showQueue();$('back').href='/?version='+(S.landing?'R10':S.stance?'R9':S.drive?'R8':'R7')+'&weapon=sword_2h'}
 if(S.poles){
  $('back').href='/?weapon='+encodeURIComponent($('weapon').value)+'&version='+(S.projectRevision===25?'PL':S.projectRevision===24?'PK':S.projectRevision===23?'PJ':S.projectRevision===22?'PI':S.projectRevision===20?'PG':S.projectRevision>=18?'PF':[16,17].includes(S.projectRevision)?'PE':S.views.at(-1).row.revision>=14?'PD':S.views.at(-1).row.revision===13?'PC':S.views.at(-1).row.revision===11?'PA':'PB');
  if(S.single){
   const c=S.views[1].c;
   $('back').href='/?weapon='+$('weapon').value+'&version='+choicesQ();
   $('back').textContent='單手攻防 ↗';
   $('source').textContent=c.id+' · 828C 0–'+c.inputFrames[1]+'f';
   $('change').textContent=c.mounted.filter(x=>!(x.includes('shield')&&S.views[1].row.stem==='sword_1h'&&!c.id.startsWith('chr_wpn_'))).join(' / ')+' · '+(c.grip==='reverse'?'鬆指、樞轉、反手刺、回握':c.grip==='forward'?'正手直刺':'原動作與握點對照');
   if(S.flow)showQueue();
   if(S.projectRevision===41){
    $('trail').textContent=cutWindow()?'橫斬軌跡':c.event.surface==='shield'?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+(S.views[0].row.revision===40?' · AE → AF':' · AD → AF');
    if(!S.flow)$('change').textContent=S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 腰肩錯開、雙腿交替展收':c.level?'保留原姿高低 · 橫斬第 '+c.level.join('–')+' 幀 · 不含起收':'沿用 AD 招式';
   }else if(S.projectRevision===40){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    if(cutWindow())$('trail').textContent='橫斬軌跡';
    $('source').textContent=c.id+' · AD → AE';
    if(!S.flow)$('change').textContent=shield?'靠盾前指、移重踏步、承力制動':S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 軸心進動、展收換側、屈膝卸力':S.role.includes('spin')?'橫斬第 '+(c.event.tick-20)+'–'+(c.event.tick+48)+' 幀 · 不含起收':'正反手握持 · 換握見連招';
   }else if(S.projectRevision===39){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · AC → AD';
    if(!S.flow)$('change').textContent=shield?'靠盾前指、移重踏步、承力制動':S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 蹬地展身、動態平衡、屈膝卸力':S.role.includes('spin')?'迴旋斬 · 足底承重、整圈帶刃':'正反手握持 · 換握見連招';
   }else if(S.projectRevision===38){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · AB → AC';
    if(!S.flow)$('change').textContent=shield?'靠盾前指、移重踏步、承力制動':S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 原地蹬跳、連續環斬、低姿落地':S.role.includes('spin')?'迴旋斬 · 單次整圈、腰胯帶刃':'正反手握持 · 換握見連招';
   }else if(S.projectRevision===37){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · AA → AB';
    if(!S.flow)$('change').textContent=shield?'靠盾前指、移重踏步、承力制動':S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 蹬地側傾、收展、落地卸力':S.role.includes('spin')?'迴旋斬 · 髖先行、腰帶肩、展臂收勢':'正反手握持 · 換握見連招';
   }else if(S.projectRevision===36){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · Z → AA';
    if(!S.flow)$('change').textContent=shield?'靠盾前指、蹬地推進、承力回穩':S.role.startsWith('atk_flurry')?'舞空迴旋斬 · 起跳、直立迴旋、落地卸力':S.role.includes('spin')?'迴旋斬 · 旋轉中心與配重':'切換連招可看換握中的手指接觸。';
   }else if(S.projectRevision===35){
    const shield=c.event.surface==='shield';
    $('trail').textContent=shield?'盾面軌跡':'打擊端軌跡';
    $('source').textContent=c.id+' · '+(shield?'Z · 持盾步法與撞擊':'Y → Z');
    if(!S.flow)$('change').textContent=shield?'左側為架防、奔跑或格擋對照，右側為重盾衝擊。':['dual','dagger_wand_1h'].includes(S.views[1].row.stem)?'收勢留在'+(c.hold==='F'?'正手':'反手')+'。切換連招可檢查下一招的換握時機。':'Z · 迴旋斬與承力';
   }else if(S.projectRevision===34&&!S.flow)$('change').textContent='X × Y · 檢查輪斬手腕、刺擊抽回與重心。切換連招可看完整入勢與收勢。';else if(S.projectRevision===33&&!S.flow)$('change').textContent='W × X · 刺擊看刀尖送入與抽回，直劈看落刃平面。切換連招測試收勢。';else if(S.projectRevision===32&&!S.flow)$('change').textContent='V × W · 檢查指腹、腕肘與雙腳。切換「V × W 連招」可排入下一招。';
  }else if(S.inertia){
   $('back').href='/?weapon='+encodeURIComponent($('weapon').value)+'&version='+(S.projectRevision===25?'PL':S.projectRevision===24?'PK':S.projectRevision===23?'PJ':S.polish?'PI':'PH');
   $('back').textContent=(S.projectRevision===25?'L':S.projectRevision===24?'K':S.projectRevision===23?'J':S.polish?'I':'H')+' 版雙人攻防 ↗';
   $('source').textContent=S.views[1].c.id;
   showQueue();
  }else if(S.projectRevision>=15){
   const c=S.views[1].c,info=c.motion;
   const src=info.tracks.map(a=>a.name||a.entry).join(' ＋ ');
   $('source').textContent=c.id;
   $('change').textContent=src+(info.video?' · '+info.video.clip+' 肘腕估算片段':'')+' · 持握與武器由雙手解算';
   if(S.projectRevision>=19&&c.beats)$('change').textContent=(['scythe','staff_2h'].includes(S.views[1].row.stem)?'狂野亂舞':'滑握連刺')+' · '+c.beats.length+' 個動作節點 · '+(info.video?'局部肘腕估算':'編排動作')+' · 保留原操作時點';
   if(S.projectRevision===17)$('back').textContent='E 版雙人攻防 ↗';
   else if(S.projectRevision===15)$('back').textContent='D 版雙人攻防 ↗';
   else $('back').textContent='雙人攻防 ↗';
  }else if(S.projectRevision===14){
   const method=S.views.at(-1).c.method;
   $('change').textContent=({
    slide:'後手控竿尾，前手滑握。按 K 查看打擊端與雙手位置。',
    release:'前手滑握後短暫放開，後手送出竿尾。逐格查看回握。',
    seal:'踏步轉腰，開掌結印。關閉術效可檢查回握。',
    staff:'短促接杖，轉身發勁。青金光沿杖頭移動。',
    reap:'先越過目標，再翻刃回勾。紫紅火弧跟隨刃口。',
    crescent:'輕轉送刃，回身收鐮。關閉術效可查看刃面。'
   })[method]||'沿用 C 版的支撐與動作節奏。';
  }else if(S.polish&&!flow.pending.length)$('change').textContent='B 與 C 同步播放。排入下一招可檢查轉向與握持，錯過接招時機會完整收勢。';
  else if(!S.flow&&S.views.at(-1).row.revision===13)$('change').textContent='A、B 與 C 逐格對照。鎖定握柄可看手腕，開啟軌跡可看打擊端。';
  else if(!S.flow)$('change').textContent=S.views.length===3?'828C 原動作轉移，A 校正握持，B 調整全身與武器。切至連招可排入下一招。':'828C 原動作轉移，A 校正雙手握持。';
 }
 const hit=S.pair?S.views.every(o=>!!o.c.event.at):!!S.views[1].c.event.at;
 $('sync').options[0].disabled=!hit;
 if(!hit&&$('sync').value==='event')$('sync').value='phase';
 const hilt=$('track').querySelector('[value=hilt]');
 hilt.disabled=!S.views.every(v=>toolOf(v));
 if(hilt.disabled&&$('track').value==='hilt')$('track').value='hands';
 S.cursor=0;refs.source();marks();setupTimeline();draw();
}
function marks(){
 const v=$('sync').value;
 const pairMarks=S.pair&&S.role==='attack'&&S.views[0].row.stem==='sword_2h';
 const tags=S.library&&S.views[1].c.event.at&&v==='seconds'?[[cursorAt(S.views[1].c,S.views[1].c.event.at),'斬點']]:S.projectRevision&&S.role==='attack'&&v==='seconds'?[[.72/S.duration,'蓄力'],[S.views.at(-1).c.event.at/S.duration,'揮斬'],[1.49/S.duration,'卸力']]:pairMarks&&v==='seconds'?[[S.views[1].c.event.at/S.duration,'新版斬點'],[S.views[0].c.event.at/S.duration,'原版斬點']]:v==='event'?[[.24,'起手'],[.54,'接觸'],[.81,'收勢']]:[[.24,'24%'],[.5,'50%'],[.78,'78%']];
 if(S.flow){
  const c=S.views[1].c;
  tags.length=0;
  if((S.landing||S.chain)&&c.landing){
   const {push,touch,absorb}=c.landing;
   for(const [tick,name] of [[push,'蹬地'],[touch,'落地'],[absorb,'承重']]){
    const seconds=(tick-flow.resume)/120;
    if(seconds>=0&&seconds<=S.duration)tags.push([seconds/S.duration,name]);
   }
  }
  if(S.inertia&&c.phases){
   for(const [i,p] of c.phases.entries()){
    const z=(p[1]-flow.resume)/120/S.duration;
    if(z>=0&&z<.98)tags.push([z,['起勢','循環 1','循環 2','終擊'][i]]);
   }
  }
  if(c.event.at&&tags.every(([z])=>Math.abs(z-c.event.at/S.duration)>.07))tags.push([c.event.at/S.duration,'斬點']);
  for(const item of flow.parts.slice(1)){
   const position=item.start/S.duration;
   if(position<.94&&tags.every(([z])=>Math.abs(z-position)>.07))tags.push([position,item.clip.combo?'順勢':item.clip.transition?'換勢':'接續']);
  }
 }
 if(S.projectRevision>=19&&!S.flow&&S.views[1].c.beats){
  const c=S.views[1].c;
  tags.length=0;
  for(const [i,t] of c.beats.entries()){
   const x=cursorAt(c,t/120);
   if(x>.024&&x<.976)tags.push([x,t===c.event.tick?'打擊點':String(i+1)]);
  }
 }
 $('ruler').replaceChildren(...tags.map(([p,name])=>{
  const e=document.createElement('button');e.textContent=S.poles&&name==='斬點'?'打擊點':name;
  e.style.whiteSpace='nowrap';e.style.left=p*100+'%';e.onclick=()=>{play(false);seek(p)};return e;
 }));
}
function local(c,z){
 const v=$('sync').value;
 if(v==='seconds')return Math.min(c.duration,z*S.duration);
 if(v==='event'&&c.event.at){
  const point=c.event.at;
  return z<.54?point*z/.54:point+(z-.54)/.46*(c.duration-point);
 }
 return c.duration*z;
}
// The two greatswords share an unscaled mesh with the tip on its positive Y axis.
// The optional paired trace uses the AE attack window on both versions.
// Keep playing the entire action so its entry and recovery stay visible.
function cutWindow(){
 return params.get('cut')==='1' && [40,41].includes(S.projectRevision) && !S.flow && S.views.at(-1).c.level;
}
function cutTrace(v,window){
 const [first,last]=window;
 const clip=v.action.getClip();
 const blades=v.root.children.filter(o=>o.name.startsWith('Tool')&&!o.name.includes('shield'));
 const probes=blades.map(o=>{
  const sample=k=>clip.tracks.find(x=>x.name===o.name+'.'+k).createInterpolant();
  const pos=sample('position'),rot=sample('quaternion'),length=o.geometry.boundingBox.max.y;
  return t=>new T.Vector3(0,length,0).applyQuaternion(new T.Quaternion().fromArray(rot.evaluate(t)))
     .add(new T.Vector3().fromArray(pos.evaluate(t)));
 });
 const points=[];
 for(let j=2*first;j<2*last;j++)for(const probe of probes)points.push(probe(j/240),probe((j+1)/240));
 const line=new T.LineSegments(new T.BufferGeometry().setFromPoints(points),
  new T.LineBasicMaterial({color:v===S.views[0]?0xffc47c:0x68f9d8,transparent:true,opacity:.95,depthWrite:false}));
 line.userData.cut={first,stride:2*probes.length};
 v.scene.add(line);
 return line;
}
function swordTrace(v){
 const window=cutWindow();
 if(window)return cutTrace(v,window);
 const sword=toolOf(v);
 const clip=v.action.getClip();
 const sample=property=>clip.tracks.find(x=>x.name===sword.name+'.'+property).createInterpolant();
 const pos=sample('position'),rotation=sample('quaternion'),tip=sword.geometry.boundingBox.max.y;
 const count=Math.ceil(clip.duration*120),points=[];
 const q=new T.Quaternion(),p=new T.Vector3();
 for(let j=0;j<=count;j++){
  const t=clip.duration*j/count;
  q.fromArray(rotation.evaluate(t));p.fromArray(pos.evaluate(t));
  points.push(endOf(v,tip,v.bound).applyQuaternion(q).add(p));
 }
 const line=new T.Line(new T.BufferGeometry().setFromPoints(points),
  new T.LineBasicMaterial({color:v===S.views[0]?0xffc47c:0x68f9d8,transparent:true,opacity:.85,depthWrite:false}));
 v.scene.add(line);
 return line;
}
function driveTrace(v){
 const sword=toolOf(v);
 const tip=sword.geometry.boundingBox.max.y,q=new T.Quaternion(),p=new T.Vector3(),points=[];
 function append(items){
  for(const item of items){
   const clip=T.AnimationClip.findByName(v.pack.animations,item.id);
   const sword=S.single?toolOf({...v,bound:item.id}):toolOf(v);
   const sample=property=>clip.tracks.find(x=>x.name===sword.name+'.'+property).createInterpolant();
   const pos=sample('position'),rotation=sample('quaternion');
   for(let j=0;j<Math.round(120*(item.end-item.start));j++){
    const t=item.from+j/120;
    q.fromArray(rotation.evaluate(t));p.fromArray(pos.evaluate(t));
    points.push(endOf(v,tip,item.id).applyQuaternion(q).add(p).add(item.origin));
   }
  }
 }
 append(flow.trail);
 const skip=points.length;
 append(flow.parts);
 const line=new T.Line(new T.BufferGeometry().setFromPoints(points),
  new T.LineBasicMaterial({color:0x68f9d8,transparent:true,opacity:.85,depthWrite:false}));
 line.userData.skip=skip;line.position.copy(flow.base);v.scene.add(line);return line;
}
function draw(){
 if(!S.ready||!pane.clientWidth||!pane.clientHeight)return;
 const width=pane.clientWidth,height=pane.clientHeight,ar=width/S.views.length/height;
 const isLong=['great','hammer','axe','staff','banner','scythe','spear'].includes(S.views.at(-1).row.family);
 const full=$('track').value==='flight';
 const follow=$('track').value!=='base';
 const active=['attack','follow'].includes(S.role);
 const span=active?({sling:4.7,chain:3.45,harpoon:4.7,boom:3.85,bow:5.35,blow:5.25}[S.views.at(-1).row.family]||0):0;
 const radius=S.projectRevision>=14&&['spear','banner'].includes(S.views.at(-1).row.family)?5.5*zoom:(full&&span?span+1.25:(isLong?3.95:3.18))*zoom;
 const pairSweep=(S.pair||S.projectRevision)&&S.role==='attack'&&S.views[0].row.stem==='sword_2h';
 const feetView=$('track').value==='feet',grip=$('track').value==='hilt',close=grip||$('track').value==='hands';
 const support=S.flow||(S.library&&S.views[1].c.support==='flat');
 const h=S.single&&!close&&!feetView?Math.max(2.70,3.35/ar)*zoom:feetView?Math.max(1.27,1.78/ar)*zoom:close?S.poles?Math.max(.85,1.14/ar)*zoom:Math.max(grip&&!support?.34:.61,(grip&&!support?.44:.78)/ar)*zoom:S.library?Math.max(3.75,4.75/ar)*zoom:pairSweep
  ?Math.max(2.68+1.98*Math.abs(Math.sin(pitch)),4.68/ar)*zoom
  :Math.max(isLong?3.36:2.54,(radius+(follow?0:1.15))/ar);
 for(const [i,v] of S.views.entries()){
  const t=local(v.c,S.cursor);
  const [clipTime,clipLength]=S.flow&&i===1?segment(v,t):S.stance?parallel8(v,S.cursor*S.duration):S.drive?reference8(v,S.cursor*S.duration):[t,v.c.duration];
  v.action.time=Math.min(clipTime,v.action.getClip().duration);v.mixer.update(0);
  const trace=(S.drive||!$('trail').hidden)&&$('trail').classList.contains('on');
  if(trace&&S.drive&&(S.polish||i===1)){
   v.trace??=driveTrace(v);
   const count=Math.min(v.trace.geometry.attributes.position.count,v.trace.userData.skip+1+Math.floor(S.cursor*S.duration*120));
   v.trace.geometry.setDrawRange(Math.max(0,count-96),Math.min(count,96));
  }else if(trace){
   v.trace??=swordTrace(v);
   const path=v.trace.geometry;
   v.trace.position.copy(v.root.position);
   const cut=v.trace.userData.cut;
   if(cut)path.setDrawRange(0,Math.min(path.attributes.position.count,cut.stride*Math.max(0,Math.floor(clipTime*240+.0001)-2*cut.first)));
   else path.setDrawRange(0,1+Math.floor((path.attributes.position.count-1)*clipTime/clipLength));
  }
  if(v.trace)v.trace.visible=trace;
  v.fx?.update(v.bound,v.action.time,$('elements').classList.contains('on'));
  v.root.updateMatrixWorld(true);v.bones.visible=$('bones').classList.contains('on');
  for(const foot of v.shadows){
   foot.anchor.getWorldPosition(foot.position);
   foot.material.opacity=Math.max(0,.76-2.4*foot.position.y);foot.position.y=.007;foot.position.z+=.042;
  }
  const center=v.hips.getWorldPosition(new T.Vector3());
  if((S.drive||S.flow&&i===1)&&follow)v.grid.position.set(Math.round(center.x),0,Math.round(center.z));
  else v.grid.position.set(0,0,0);
  if(!follow)center.set(0,0,0);
  center.y=pairSweep?1.02:isLong?1.19:.96;
  center.z+=follow?(full&&span?span*.4:(isLong?.43:.19)):S.role==='follow'?.87:S.role==='evade'?-.72:.29;
  if(pairSweep)center.z+=.20-(follow?.43:.29);
  if(S.library&&!close){
   if(follow)center.y+=v.hips.getWorldPosition(new T.Vector3()).y-.74;
   center.y+=.18;
  }
  const lens=v.lens;
  lens.left=-h*ar/2;lens.right=-lens.left;lens.top=h/2;lens.bottom=-h/2;lens.updateProjectionMatrix();
  const eye=new T.Vector3(Math.cos(pitch)*Math.sin(yaw),Math.sin(pitch),Math.cos(pitch)*Math.cos(yaw));
  lens.up.set(0,1,0);
  if(feetView){
   // A floor-fixed camera for the turn and planted cuts. Reframe only when the
   // actor travels far enough to leave the central part of the view.
   const p=v.hips.getWorldPosition(new T.Vector3());
   const center0=S.stance?(i===1?flow.base:flow.ref.offset):new T.Vector3();
   const dead=(d,r)=>Math.sign(d)*Math.max(0,Math.abs(d)-r);
   center.set(center0.x+dead(p.x-center0.x,.37),.405,center0.z+.21+dead(p.z-center0.z-.21,.39));
  }else if(grip){
   const tool=toolOf(v);
   tool.getWorldPosition(center);
   const rotation=tool.getWorldQuaternion(new T.Quaternion());
   // Sword Y points to the guard. Keep the handle horizontal in the reset view.
   if(S.poles&&!S.single){
    v.root.getObjectByName('LeftHand').getWorldPosition(center);
    center.lerp(v.root.getObjectByName('RightHand').getWorldPosition(new T.Vector3()),.5);
    // Look in from the exposed side of the hands. The actor hides the grip from behind.
    const axis=new T.Vector3(0,1,0).applyQuaternion(rotation);
    const chest=v.root.getObjectByName('UpperChest').getWorldPosition(new T.Vector3());
    eye.copy(center).sub(chest).projectOnPlane(axis);
    if(eye.lengthSq()<1e-5)eye.set(1,0,0).applyQuaternion(rotation);
    eye.normalize().applyAxisAngle(axis,yaw-($('preset').value==='oblique'?.09:0));
    lens.up.crossVectors(eye,axis).normalize();
    eye.applyAxisAngle(lens.up,.46*pitch);
   }else if(support){
    center.add(new T.Vector3(0,.195,0).applyQuaternion(rotation));
    eye.set(eye.z,eye.x,eye.y).applyAxisAngle(new T.Vector3(0,1,0),1.72).applyQuaternion(rotation);
   }else eye.set(eye.z,eye.x,eye.y).applyQuaternion(rotation);
   if(!S.poles)lens.up.set(0,0,1).applyQuaternion(rotation);
  }else if(close){
   v.root.getObjectByName('LeftHand').getWorldPosition(center);
   center.lerp(v.root.getObjectByName('RightHand').getWorldPosition(new T.Vector3()),.5);
  }
  lens.position.copy(center).addScaledVector(eye,12);
  lens.lookAt(center);
  const x=Math.round(width*i/S.views.length),w=Math.round(width*(i+1)/S.views.length)-x;
  renderer.setViewport(x,0,w,height);renderer.setScissor(x,0,w,height);renderer.render(v.scene,lens);
  v.clock.textContent=S.stance?((S.cursor*S.duration).toFixed(3)+' / '+S.duration.toFixed(3)+' s'):S.drive&&!i?clipTime.toFixed(3)+' / '+clipLength.toFixed(3)+' s':t.toFixed(3)+' / '+v.c.duration.toFixed(3)+' s';
 }
 refs.draw();
 $('slider').value=S.cursor;
 const frame=nearest(S.cursor);
 if(document.activeElement!==$('frameNo')||S.playing)$('frameNo').value=frame;
 $('clock').textContent=(S.cursor*S.duration).toFixed(3)+' / '+S.duration.toFixed(3)+' s';
 $('slider').setAttribute('aria-valuetext',$('clock').textContent+'，第 '+frame+' 幀');
}
function play(on){
 S.playing=on;
 $('play').classList.toggle('playing',on);
 $('play').setAttribute('aria-label',on?'暫停（空白鍵）':'播放（空白鍵）');
 if(!on&&S.ready)refs.draw();
}
function seek(t){refs.resync();S.cursor=Math.max(0,Math.min(1,t));draw()}
Object.assign(S,{seek,draw,play,select,loadBanks});
// Map the rightmost take's actual key times back onto the shared scrubber.
function cursorAt(c,t){
 if($('sync').value==='seconds')return t/S.duration;
 const at=c.event.at;
 if($('sync').value==='event'&&at>0&&at<c.duration)
  return t<=at?.54*t/at:.54+.46*(t-at)/(c.duration-at);
 return t/c.duration;
}
let keys=[0,1],lo=0,hi=1;
function nearest(z){
 const k=keys.findIndex(x=>x>=z);
 if(k<0)return keys.length-1;
 return k>0&&z-keys[k-1]<keys[k]-z?k-1:k;
}
function setupTimeline(){
 const v=S.views.at(-1),c=v.c;
 const times=S.flow?Array.from({length:c.frames},(_,i)=>i/120):v.action.getClip().tracks.reduce((a,b)=>a.length>=b.times.length?a:b.times,[]);
 keys=Array.from(!S.flow&&c.event.times?.length>=times.length?c.event.times:times,t=>Math.min(1,cursorAt(c,t)));
 if(keys.length<2)keys=[0,1];
 $('frameNo').max=keys.length-1;$('total').textContent='/ '+(keys.length-1);
 $('jump').disabled=!c.event.at;
 setRange(0,1);
}
function setRange(a,b){
 lo=a;hi=b;
 const all=lo===0&&hi===1;
 $('clear').disabled=all;$('band').hidden=all;
 $('band').style.left=100*lo+'%';$('band').style.width=100*(hi-lo)+'%';
 $('segment').textContent=all?'全段':nearest(lo)+'–'+nearest(hi);
}
function mark(inPoint){
 play(false);
 const z=keys[nearest(S.cursor)];
 if(inPoint&&z<1)setRange(z,z<hi?hi:1);
 if(!inPoint&&z>0)setRange(z>lo?lo:0,z);
 seek(z);$('repeat').classList.add('on');$('repeat').setAttribute('aria-pressed','true');
}
function go(index){play(false);seek(keys[Math.max(0,Math.min(keys.length-1,Math.round(index)))])}
function step(d){
 const k=nearest(S.cursor);
 go((keys[k]-S.cursor)*d>1e-7?k:k+d);
}
$('frameNo').onfocus=()=>play(false);
$('frameNo').onblur=()=>{$('frameNo').value=nearest(S.cursor)};
$('frameNo').onchange=()=>{const n=$('frameNo');if(n.value!=='')go(+n.value);n.value=nearest(S.cursor)};
$('frameNo').onkeydown=e=>{if(e.key==='Enter'){e.target.onchange();e.target.blur()}};
$('start').onclick=()=>mark(true);$('end').onclick=()=>mark(false);$('clear').onclick=()=>setRange(0,1);
$('jump').onclick=()=>{const c=S.views.at(-1).c;play(false);seek(cursorAt(c,c.event.at))};
$('slider').oninput=()=>{play(false);seek(+$('slider').value)};
$('play').onclick=()=>{if(!S.playing&&(S.cursor>=hi||S.cursor<lo))seek(lo);play(!S.playing)};
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
$('restart').onclick=()=>seek(lo);
$('expand').hidden=!document.fullscreenEnabled;
$('expand').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
$('elements').onclick=()=>{$('elements').setAttribute('aria-pressed',$('elements').classList.toggle('on'));draw()};
for(const k of ['bones','repeat','trail'])$(k).onclick=()=>{
 $(k).setAttribute('aria-pressed',$(k).classList.toggle('on'));
 if(k==='repeat'&&S.ready&&S.flow){
  if(!flow.pending.length&&!flow.lock&&(S.inertia||flow.played.length)&&lo===0&&hi===1){planFlow();setupTimeline();marks()}
  showQueue();
 }
 draw();
};
$('catalog6').onchange=()=>{chooseRole($('catalog6').value);$('catalog6').blur()};
$('weapon').onchange=$('old').onchange=()=>loadBanks().catch(stop);
$('preset').onchange=camera;
$('sync').onchange=()=>{
 const c=S.views.at(-1).c,t=S.views.at(-1).action.time;
 marks();setupTimeline();seek(cursorAt(c,t));
};
$('track').onchange=()=>{manualFraming=true;camera()};
$('rate').onchange=()=>{$('rate').blur();draw()};
$('home').onclick=camera;
for(const e of $('family').children)e.onclick=()=>chooseRole(e.dataset.act);
document.addEventListener('keydown',e=>{
 if(!S.ready||e.altKey||e.ctrlKey||e.metaKey||e.target.matches('select,input:not(#slider)'))return;
 if(e.code==='End'){e.preventDefault();play(false);seek(hi);return}
 const id={Space:'play',ArrowLeft:'prev',ArrowRight:'next',KeyB:'bones',Home:'restart',KeyI:'start',KeyO:'end',KeyL:'repeat',KeyK:'jump',KeyF:'expand',Escape:'clear'}[e.code];
 if(id){e.preventDefault();$(id).click()}
});
for(const target of [canvas,$('refSkeleton')]){
target.onpointerdown=e=>target.setPointerCapture(e.pointerId);
target.onpointermove=e=>{if(target.hasPointerCapture(e.pointerId)){yaw-=.009*e.movementX;pitch=Math.max(-.35,Math.min(1.53,pitch+.008*e.movementY));draw()}};
target.ondblclick=camera;
target.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.min(3,Math.max(.23,zoom*Math.exp(.001*e.deltaY)));draw()},{passive:false});
}
new ResizeObserver(()=>{renderer.setSize(pane.clientWidth,pane.clientHeight,false);draw()}).observe(pane);
let last=0;
function frame(now){
 const dt=Math.min(.15,(now-last)/1000);last=now;
 if(S.playing&&S.ready){
  let t=S.cursor+dt*parseFloat($('rate').value)/S.duration;
  if(t<lo)t=lo;
  if(t>=hi){
   if(S.flow&&lo===0&&hi===1&&(flow.pending.length||$('repeat').classList.contains('on'))){
    tickFlow((t-hi)*S.duration);requestAnimationFrame(frame);return;
   }
   if($('repeat').classList.contains('on'))t=lo+(t-lo)%(hi-lo);
   else{t=hi;play(false)}
  }
  seek(t);
 }
 requestAnimationFrame(frame);
}
async function boot(){
 const catalog=refs.setup().catch(()=>{});
 await Promise.all(['A','B','oldA','oldB'].map(async v=>{
  const resp=await fetch('/'+v+'/manifest.json');
  if(!resp.ok)throw Error(v+' 暫無清單');
  S.banks[v]=await resp.json();
 }));
 const rows=S.banks.B.rows;
 $('weapon').replaceChildren(...rows.map((r,i)=>new Option(String(i+1).padStart(2,'0')+'　'+r.label,r.stem)));
 if(rows.some(r=>r.stem===params.get('weapon')))$('weapon').value=params.get('weapon');
 if(Object.hasOwn(names,params.get('role')))S.role=params.get('role');
 if([...Object.keys(poleViews),'landing','stance','drive','flow','library','project','r2','r3','r4','three','sequence','coordination','grip','hands'].includes(params.get('view'))){
  $('old').value=params.get('view');
  $('trail').classList.toggle('on',params.get('trail')==='1');
  const film=params.has('film')&&['reach','sourceE','sourceA','craft','sourceF','draftF','craftF','originalF','beforeF','sourceL','sourceK','sourceJ','sourceI','draftG','sourceG','craftG'].includes(params.get('view'));
  $('refMode').value=film?'movie':'none';
  $('sync').value=film?'event':'seconds';
 }
 for(const id of ['sync','preset']){
  const value=params.get(id);
  if(value&&[...$(id).options].some(o=>o.value===value))$(id).value=value;
 }
 if(['hilt','hands','feet'].includes(params.get('focus'))){manualFraming=true;$('track').value=params.get('focus')}
 if([...$('rate').options].some(o=>o.value===params.get('rate')+'×'))$('rate').value=params.get('rate')+'×';
 camera();
 await catalog;await loadBanks();
 if(S.poles&&params.has('zoom')){
  const value=Number(params.get('zoom'));
  if(value>=.23&&value<=3){zoom=value;draw()}
 }
 if(S.drive&&(params.get('repeat')==='0'||(S.inertia&&!params.has('repeat')))&&$('repeat').classList.contains('on'))$('repeat').click();
 if(params.has('frame'))go(Number(params.get('frame'))||0);
 requestAnimationFrame(frame);play(!params.has('frame'));
}
boot().catch(stop);




