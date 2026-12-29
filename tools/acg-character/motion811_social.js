const initial=()=>({face:'idle_neutral',pose:'idle_neutral',enabled:false,linked:false,perform:false,
 handR:'auto',handL:'auto',gestureR:'auto',gestureL:'auto',dominant:'R',mouth:'auto',blink:true,gaze:'off',micro:true,
 breath:'calm',talk:false,action:null,since:0,generation:0});
const settings=initial();
const tracking={x:0,y:0};
const cursor={x:0,y:0};
function lockIdle(v){
 return settings.perform&&settings.pose==='none'&&v.clip?.name==='chr_idle'&&compatible();
}
let sync=()=>{},ui,box,launch,opening=false,introCamera=false;
const compatible=()=>typeof asset!=='undefined'&&asset?.model?.userData?.rainProfile==='amemori_sumiha'&&currentKey?.endsWith(':astra_fit');
function actionAt(time){
 const current=settings.action;
 if(!current)return {id:'',u:0,weight:0};
 const u=Math.max(0,(time-current.start)/library.actions[current.id].seconds);
 if(u>=1){
  settings.action=null;sync();return {id:'',u:0,weight:0};
 }
 const span=current.id==='bow_thanks' ? .34:.19;
 return {id:current.id,u,weight:ease(Math.min(u,1-u)/span)};
}
function sample(v,t,save){
 if(!compatible()||v!==views[0])return;
 if(settings.gaze!=='off'){
  for(const axis of ['x','y'])tracking[axis]+=.19*(cursor[axis]-tracking[axis]);
 }
 if(settings.perform&&v.clip?.name==='chr_idle'&&v.sequenceStart===undefined&&!v.exchange805){
  pose(v,t,actionAt(t),save);
 }
}
function dispose(v){v.face811?.dispose();delete v.face811;delete v.socialPose}
function draw(v,t){
 if(!compatible()||!settings.enabled){if(v.face811)dispose(v);return}
 (v.face811??=makeFace(v)).update(t,actionAt(t));
}
function leave(){
 if(opening||!settings.perform)return;
 Object.assign(settings,{perform:false,pose:'idle_neutral',action:null,handR:'auto',handL:'auto',
  gestureR:'auto',gestureL:'auto',linked:false});
 sync();
}
function enter(){
 ui.stopSequence();
 if(views[0]?.clip?.name!=='chr_idle'||views[0]?.sequenceStart!==undefined||views.length!==1){
  opening=true;
  try{selectMotion('idle')}finally{opening=false}
  settings.since=clock;
 }
 if(!settings.perform){settings.since=clock;settings.generation++}
 if(introCamera&&state.part==='head')focusFace(false);
 introCamera=false;
 settings.perform=settings.enabled=true;
 if(window.freeze)ui.setPaused(false);
}
function focusFace(head){
 if(['hair','clothes'].includes(state.layer))selectLayer('dressed');
 selectPart(head?'head':'full');
 state.orbit=false;alignedCamera=true;yaw=-.27;pitch=-.1;zoom=head?1.16:1;
 updateControls();
}
function choose(key,value){
 if(!compatible())return;
 if(key==='reset'){
  const was=settings.perform;
  Object.assign(settings,initial());
  if(was)selectMotion('idle');
 }else if(key==='camera'){
  introCamera=false;focusFace(state.part!=='head');
 }else if(key==='linked'){
  settings.linked=!settings.linked;
 }else if(key==='face'||key==='preset'){
  settings.enabled=true;settings.face=value;
  if(key==='preset'){
   enter();
   Object.assign(settings,{pose:value,handR:'auto',handL:'auto',since:clock});
   settings.generation++;
  }
 }else if(key==='action'){
  if(value==='talk_lipsync'){
   settings.enabled=true;settings.talk=!settings.talk;
   if(settings.talk){settings.mouth='auto';ui.setPaused(false)}
  }else{
   enter();
   settings.action={id:value,start:clock};
  }
 }else if(key==='stop'){
  settings.action=null;settings.talk=false;settings.generation++;
 }else if(key==='mouth'||key==='blink'||key==='micro'||key==='gaze'){
  if(key==='gaze'&&value==='full'){introCamera=false;enter()}
  settings.enabled=true;settings[key]=value;
  if(key==='mouth')settings.talk=false;
 }else{
  enter();
  if(key==='pair'){
   const [r,l]=library.pairs[value];settings.handR=r;settings.handL=l;
  }else settings[key]=value;
  if(key==='pose')settings.since=clock;
  settings.generation++;
 }
 sync();
}
const css=`
#social811{--jade:#a7e6d6;--gold:#ffd39d;margin:6px 0 14px;padding-bottom:12px;border-bottom:1px solid #355460;color:#e3eeef;font:13px/1.35 system-ui}
#social811 .top811,#social811 .status811{display:flex;align-items:center;gap:5px}
#social811 .top811 select{font-weight:600;color:var(--jade);flex:1;background:transparent;border:0;padding:0;font-size:13px}
#social811 .top811 option{background:#1c3643;color:#e3eeef}
#social811 .status811{margin:5px 0 8px;min-height:19px;color:#c2d7df;font-size:12px;flex-wrap:wrap}
#social811 output{color:var(--gold);font-weight:600}
#social811 .tiles811{display:grid;grid-template-columns:repeat(5,1fr);gap:5px}
#rack #social811 button,#rack #launch811{padding:0;min-width:0;min-height:30px;display:grid;place-items:center;background:#1c3643;color:#cfe4e7;border:1px solid #345462;border-radius:8px}
#rack #social811 button{height:35px;position:relative}
#rack #social811 .top811 button{height:29px;width:29px;min-height:29px}
#rack #social811 button:hover,#rack #launch811:hover{background:#345260;border-color:var(--jade)}
#rack #social811 button[aria-pressed=true]{color:#0d332f;background:var(--jade);border-color:var(--jade)}
#rack #social811.link811 [data-face][aria-pressed=true]{background:var(--gold);border-color:var(--gold)}
#social811 svg,#launch811 svg{width:24px;height:24px;stroke:currentColor;stroke-width:1.7;fill:none;stroke-linecap:round;stroke-linejoin:round}
#social811 .top811 svg{width:18px;height:18px}
#social811 details{margin:9px 0 0}
#social811 summary{cursor:pointer;color:#9ad9ce;padding:4px 0;line-height:19px}
#social811 summary span{float:right;color:#ffd39d;font-size:12px}
#social811 .actions811{grid-template-columns:repeat(4,1fr);margin:4px 0}
#social811 .actions811 button{height:32px}
#social811 label{display:grid;grid-template-columns:64px minmax(0,1fr);gap:6px;align-items:center;margin:6px 0;color:#c2d7df;font-size:12px}
#social811 select{min-width:0;width:100%;background:#1c3643;border:1px solid #345462;padding:3px 4px;color:#eef6f2;border-radius:6px;height:30px;font-size:13px}
#rack #launch811{width:36px}
#social811 .quick811{display:flex;gap:4px;margin:5px 0}
#social811 .quick811 button{flex:1}
#social811 .quick811 svg{height:18px;width:18px}
#social811 .quick811 i{display:flex}
#social811 .quick811 svg+svg{transform:scaleX(-1)}
#tip811{position:fixed;z-index:10020;pointer-events:none;max-width:min(230px,85vw);background:#061722;color:white;border:1px solid #527180;padding:6px 9px;border-radius:6px;font:13px/1.45 system-ui;box-shadow:0 3px 15px #06172266}
#social811 button:focus-visible{outline:2px solid var(--gold);outline-offset:1px}
`;
function mount(controls){
 ui=controls;
 stage.addEventListener('pointermove',e=>{
  if(e.buttons||settings.gaze==='off')return;
  const rect=stage.getBoundingClientRect();
  cursor.x=(e.clientX-rect.left)/rect.width*2-1;
  cursor.y=1-(e.clientY-rect.top)/rect.height*2;
 });
 stage.addEventListener('pointerleave',()=>{cursor.x=cursor.y=0});
 const add=(host,tag,cls='')=>{const n=document.createElement(tag);n.className=cls;host.append(n);return n};
 add(document.head,'style').textContent=css;
 box=add(ui.outfitPanel,'section');box.id='social811';ui.outfitPanel.prepend(box);
 box.setAttribute('aria-label','雨森表情與社交');
 const tooltip=add(document.body,'div');tooltip.id='tip811';tooltip.hidden=true;
 const hide=()=>tooltip.hidden=true;
 function tip(button){
  const r=button.getBoundingClientRect();
  tooltip.textContent=button.dataset.hint||button.getAttribute('aria-label');
  tooltip.hidden=false;
  tooltip.style.left=Math.max(5,Math.min(innerWidth-tooltip.offsetWidth-6,r.left+r.width/2-tooltip.offsetWidth/2))+'px';
  tooltip.style.top=(r.top>tooltip.offsetHeight+10?r.top-tooltip.offsetHeight-6:r.bottom+6)+'px';
 }
 $('rack').addEventListener('scroll',hide);window.addEventListener('resize',hide);
 const svg=art=>'<svg aria-hidden="true" viewBox="0 0 24 24">'+art+'</svg>';
 const path=d=>svg('<path d="'+d+'"/>');
 const button=(host,label,icon,click)=>{
  const node=add(host,'button');node.type='button';node.setAttribute('aria-label',label);node.innerHTML=icon;
  node.onclick=()=>{hide();click()};
  node.onpointerenter=e=>{if(e.pointerType!=='touch')tip(node)};
  node.onfocus=()=>tip(node);node.onblur=node.onpointerleave=hide;
  return node;
 };
 const top=add(box,'div','top811');
 const title=add(top,'select');title.setAttribute('aria-label','表情模式');
 title.add(new Option('臉部表情 · 20','face'));title.add(new Option('情境快捷組 · 20','preset'));
 title.onchange=()=>choose('linked');
 const linked=button(top,'連動情境姿勢',path('M10 13a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-2 2M14 11a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l2-2'),()=>choose('linked'));
 const cancel=button(top,'停止疊加動作與說話',path('M5 5h14v14H5z'),()=>choose('stop'));
 const camera=button(top,'臉部特寫／全身',path('M8 3H3v5m13-5h5v5M3 16v5h5m8 0h5v-5M8 11a4 4 0 1 0 8 0 4 4 0 1 0-8 0M7 18q5-4 10 0'),()=>choose('camera'));
 button(top,'還原原始表情與姿勢',path('M4 5v6h6M4 11a8 8 0 1 1 2 7'),()=>choose('reset'));
 const status=add(box,'div','status811'),faceName=add(status,'output'),bodyName=add(status,'span');
 const grid=add(box,'div','tiles811'),faces={},actions={},fields={};
 for(const [key,row] of Object.entries(library.states)){
  const el=button(grid,row.face,svg(library.art.Face[key]),()=>choose(settings.linked?'preset':'face',key));
  el.dataset.face=key;faces[key]=el;
 }
 function fold(label,open=false){
  const detail=add(box,'details');detail.open=open;const summary=add(detail,'summary');summary.textContent=label;
  return [detail,add(summary,'span')];
 }
 const [motion,now]=fold('疊加動作 · 16',true);
 const list=add(motion,'div','tiles811 actions811');
 for(const [key,row] of Object.entries(library.actions)){
  const el=button(list,row.label,svg(library.art.Action[key]),()=>choose('action',key));
  el.dataset.hint=row.label+' · '+(key==='talk_lipsync'?'再按一次停止':row.seconds+' 秒');
  el.dataset.social=key;actions[key]=el;
 }
 const [custom,mode]=fold('姿勢與雙手');
 const menus=(host,key,label,items)=>{
  const l=add(host,'label');l.append(label);
  const field=add(l,'select');fields[key]=field;field.id='social-'+key;
  for(const [id,name] of Object.entries(items))field.add(new Option(name,id));
  field.onchange=()=>choose(key,field.value);
 };
 menus(custom,'pose','全身姿勢',library.poses);
 const quick=add(custom,'div','quick811');
 const pairs=library.pairs.map(([r,l,label],i)=>{
  const el=button(quick,label,'<i>'+svg(library.art.Hand[r])+svg(library.art.Hand[l])+'</i>',()=>choose('pair',i));
  el.dataset.pair=i;return el;
 });
 menus(custom,'handR','角色右手',library.hands);menus(custom,'handL','角色左手',library.hands);
 menus(custom,'dominant','慣用手',{R:'右手',L:'左手'});
 for(const tag of ['R','L'])menus(custom,'gesture'+tag,tag==='R'?'右手指形':'左手指形',{auto:'自動',...library.gestures});
 const [extra]=fold('嘴型、呼吸與視線');
 menus(extra,'mouth','嘴型',library.mouths);
 menus(extra,'breath','呼吸',Object.fromEntries(Object.entries(library.breaths).map(([k,row])=>[k,row[0]])));
 menus(extra,'gaze','視線追蹤',{off:'關閉',eyes_only:'僅眼球',full:'全連動'});
 const micro=add(extra,'label');micro.append('待機微動');
 const motionCheck=add(micro,'input');motionCheck.type='checkbox';motionCheck.onchange=()=>choose('micro',motionCheck.checked);
 const blink=add(extra,'label');blink.append('自動眨眼');
 const check=add(blink,'input');check.type='checkbox';check.onchange=()=>choose('blink',check.checked);
 const pressed=(button,yes)=>button.setAttribute('aria-pressed',String(!!yes));
 sync=()=>{
  const s=settings,on=s.linked;
  title.value=on?'preset':'face';
  box.classList.toggle('link811',on);pressed(linked,on);
  linked.dataset.hint=on?'切回純表情，保留目前姿勢':'切換情境快捷組，表情連動全身姿勢';
  pressed(camera,state.part==='head');
  faceName.textContent=s.enabled?library.states[s.face].face:'原始表情';
  bodyName.textContent='· '+(s.perform?library.poses[s.pose]:'跟隨動作');
  for(const [k,el] of Object.entries(faces)){
   el.setAttribute('aria-label',library.states[k][on?'label':'face']);
   el.dataset.hint=on?library.states[k].label+' · '+library.states[k].face:library.states[k].face;
   pressed(el,s.enabled&&s.face===k&&(!on||s.perform&&s.pose===k&&s.handR==='auto'&&s.handL==='auto'));
  }
  for(const [k,el] of Object.entries(actions))pressed(el,k==='talk_lipsync'?s.talk:s.action?.id===k);
  cancel.hidden=!s.action&&!s.talk;
  now.textContent=[s.action&&library.actions[s.action.id].label,s.talk&&'說話中'].filter(Boolean).join(' · ');
  for(const [k,el] of Object.entries(fields))el.value=s[k];
  check.checked=s.blink;motionCheck.checked=s.micro;
  pairs.forEach((button,i)=>pressed(button,s.handR===library.pairs[i][0]&&s.handL===library.pairs[i][1]));
  mode.textContent=s.handR!=='auto'||s.handL!=='auto'?'自訂雙手':s.perform?'跟隨姿勢':'';
 };
 launch=button(ui.motionPanel,'表情與社交動作',svg(library.art.Face.confident_peace),()=>ui.activate(1));
 launch.id='launch811';ui.motionPanel.prepend(launch);
 const update=updateControls;
 updateControls=function(...args){
  update(...args);box.hidden=launch.hidden=!compatible();
  if(!box.hidden)pressed(camera,state.part==='head');
 };
 box.hidden=launch.hidden=!compatible();
 sync();
 if(new URLSearchParams(location.search).has('social')){
  ui.activate(1);
  const ready=()=>{
   if(window.boot810?.phase==='ready'&&compatible()){
    if(views[0].clip?.name==='chr_idle'){
     choose('preset','idle_neutral');focusFace(true);introCamera=true;
    }
   }else if(window.boot810?.phase!=='failed'&&performance.now()<60000)requestAnimationFrame(ready);
  };
  requestAnimationFrame(ready);
 }
}
return {mount,sample,draw,dispose,leave,lockIdle};
