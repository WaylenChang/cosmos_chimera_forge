'use strict';
const $ = id => document.getElementById(id);
const icons = {
  note:'M6 3h8l4 4v14H6ZM14 3v5h4M9 12h6M9 16h5',
  pause:'M8 5v14M16 5v14', play:'M6 4l13 8-13 8Z',
  refresh:'M20 5v5h-5M20 10a8.5 8.5 0 1 0-1 7',
  help:'M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M9.5 9a2.6 2.6 0 1 1 4.4 1.9L12 12.5v1M12 17h.01',
  layers:'M12 3l10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5',
  search:'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0M15 15l6 6',
  filter:'M3 7h6m4 0h8M3 17h9m4 0h5M9 5h4v4H9zM12 15h4v4h-4z',
  down:'M6 9l6 6 6-6',left:'M15 6l-6 6 6 6',right:'M9 6l6 6-6 6',
  clock:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l3 2',
  focus:'M19.5 12a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0M12 2v4m0 12v4M2 12h4m12 0h4M14 12a2 2 0 1 1-4 0 2 2 0 0 1 4 0',
  folder:'M3 19V5h7l2 3h9v11zM3 10h18',
  fullscreen:'M4 9V4h5m6 0h5v5m0 6v5h-5M9 20H4v-5',
  fit:'M3 8V4h4m10 0h4v4m0 8v4h-4M7 20H3v-4M7 8h10v8H7z',
  minus:'M5 12h14', plus:'M5 12h14M12 5v14', x:'M6 6l12 12M6 18 18 6',
  external:'M10 5H4v15h15v-6M14 4h6v6M20 4l-9 9',
  image:'M3 4h18v16H3zM3 17l5-5 4 4 4-5 5 6M11 8a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0',
  top:'M5 4h14M12 21V8M6 14l6-6 6 6',pulse:'M2 12h5l3-8 4 16 3-8h5',
  checked:'M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0M8 12l3 3 5-6',
  active:'M21 12a9 9 0 1 1-9-9M17 4l.3.2M20 7l.2.4',
  waiting:'M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0',failed:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v6m0 3h.01',
  shield:'M12 2L4 5v6q0 7 8 11 8-4 8-11V5zM8.5 11.5l2.5 2.5 4.5-5',
  cpu:'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3'
};
icons.review=icons.failed;icons.offline=icons.failed;
const icon=k=>'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+icons[k]+'"/></svg>';
for(const el of document.querySelectorAll('[data-icon]')) el.innerHTML=icon(el.dataset.icon);
const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const txt=(id,s)=>$(id).textContent=s;
const toggle=(id,val)=>$(id).setAttribute('aria-pressed',String(val));
const label=(id,val)=>$(id).setAttribute('aria-label',val);
const pad=n=>String(n).padStart(2,'0');
const time=iso=>iso?iso.slice(11,19):'—';
const groups={blackhole:'黑洞黨',warden:'關主',quest:'任務角色'};
const statuses={checked:'已複驗',active:'製作中',waiting:'等待中',review:'待複查',failed:'失敗',offline:'狀態異常'};
const state={data:null, lane:'A', pinned:'', closed:new Set(),filter:'all',log:'roleLog',autoLog:true,
  tab:'renders',pick:'',paused:false,offline:false,req:0,loading:false,stamp:0,wall:0};
const roleTitle=r=>r.replace(/^chr_(blackhole_(chairman_|leader_)?|warden_|quest_)/,'').replace(/_01$/,'').split('_').map(s=>s[0].toUpperCase()+s.slice(1)).join(' ');
const group=r=>r.split('_')[1];
const media=(role,name,size='',rev='')=>'/media/'+role+'/'+name.split('/').map(encodeURIComponent).join('/')+'?size='+size+'&v='+rev;
const imgURL=(item,kind='')=>media(state.data.selected,item[0],kind,item[1]+'-'+item[2]);
const views=[['@front',0,0,'正面'],['@3quarter',0,0,'斜側面'],['@side',0,0,'側面'],['@back',0,0,'背面']];
const currentRow=()=>state.data.rows.find(r=>r.role===state.data.selected);
const uiStatus=r=>r.status==='active'&&r.offline?'offline':r.status;
const composed=(id,html)=>{let e=$(id);if(e._last!==html){e._last=html;e.innerHTML=html;return true}return false};
const empty=s=>'<p class="emptyText">'+esc(s)+'</p>';
const duration=n=>[Math.floor(n/3600),Math.floor(n/60)%60,n%60].map(pad).join(':');
function clock(){
  const d=state.data;if(!d)return;
  const now=state.wall+((state.paused||state.offline)?0:Date.now()-state.stamp);
  txt('elapsed',d.mode==='running'&&d.started?duration(Math.max(0,Math.floor((now-Date.parse(d.started))/1000))):'');
  txt('lastActivity',d.activity?'最近活動 '+time(d.activity):'');
}
function connection(){
  const d=state.data, lost=state.offline, pause=state.paused;
  const lanes=d?.lanes||[], ordinary=lanes.filter(a=>a.mode==='running'&&!a.errors.length).length;
  const q=d?.quota;
  if(q?.last){
    const remain=100-q.last.usedPercent;
    const rule=q.closed?'已重置 · 只完成現有角色':q.error?'暫停派工 · 待確認':q.paused?'等待重置 · 續做原角色':'重置後只完成現有角色';
    txt('quotaLeft','剩 '+remain+'%');txt('quotaRule',rule);
    const desc='上次查詢 '+q.updated.slice(5,19).replace('T',' ')+' · 已用 '+q.last.usedPercent+'% · '+rule;
    txt('quotaDetails',desc);$('quotaMeter').dataset.tip=desc;
  }
  const flag=lost?'重新連線中':pause?'更新已暫停':d?.errors.length?'製作異常':!ordinary&&lanes.length?(lanes.some(x=>x.mode==='queued')?'等待配額':'排程結束'):ordinary+' 個執行中';
  $('connection').lastElementChild.textContent=flag;
  $('connection').style.color=(lost||d?.errors.length)?'var(--red)':pause?'var(--amber)':'var(--green)';
  $('pause').innerHTML=icon(pause?'play':'pause');label('pause',pause?'恢復每 3 秒更新':'暫停網頁更新，不影響製作');
  const errors=[...(d?.errors||[])];
  if(d?.issue)errors.push(d.issue);
  if(lost) errors.unshift('無法取得最新資料，保留上次畫面');
  if(pause) errors.unshift('網頁更新已暫停，畫面停留在 '+time(d?.server));
  $('warning').hidden=!errors.length;txt('warning',errors.join('　·　'));
}
async function update(force=false){
  if((state.paused||state.loading)&&!force)return;
  const n=++state.req;
  state.loading=true;
  if(force)$('refresh').classList.add('busy');
  try{
    const resp=await fetch('/api/board'+(state.pinned?'?role='+encodeURIComponent(state.pinned):'?lane='+state.lane),{cache:'no-store',signal:AbortSignal.timeout(12000)});
    if(!resp.ok)throw new Error(resp.status);
    const d=await resp.json();
    if(n!==state.req)return;
    const activated=state.data?.selected===d.selected && currentRow()?.status==='waiting' && d.rows.find(r=>r.role===d.selected)?.status==='active';
    const changed=activated || state.data?.selected!==d.selected;
    state.offline=false;state.data=d;state.stamp=Date.now();state.wall=Date.parse(d.server);
    if(changed){
      state.tab=currentRow().status==='waiting'?'sources':'renders';
      state.pick='';state.autoLog=true;state.closed.delete(group(d.selected));reset();
    }
    if(d.scanning)setTimeout(()=>{if(state.req===n)update(force)},900);
    txt('sync',time(d.server));connection();clock();agents();details();gallery(changed);renderQueue(changed);activity(changed);
  }catch(e){
    if(n===state.req){state.offline=true;connection();console.warn('Snapshot unavailable',e)}
  }finally{if(n===state.req){state.loading=false;$('refresh').classList.remove('busy')}}
}
// Schedule only visible thumbnails. Full-size inspection has priority over the filmstrip.
function loadVisible(id){
  const parent=$(id);
  if(!parent.observer)parent.observer=new IntersectionObserver(entries=>{
    for(const e of entries)if(e.isIntersecting){
      parent.observer.unobserve(e.target);
      e.target.src=e.target.dataset.src
    }
  },{root:parent,rootMargin:'45px'});
  parent.observer.disconnect();
  for(let img of parent.querySelectorAll('img[data-src]'))parent.observer.observe(img)
}
const rigLabels={rebinding:'換骨複查',source:'核對中',binding:'綁定中',animation:'動作檢查',verify:'讀回中',ready:'雨森 428',failed:'換骨異常'};
$('rigProgress').onclick=()=>{
  const d=state.data;
  const next=d.rows.find(r=>r.rig?.status==='failed')||d.rows.find(r=>r.role===d.rigService?.role)||d.rows.filter(r=>r.rig).sort((a,b)=>b.rig.updated.localeCompare(a.rig.updated))[0];
  if(next){state.log='roleLog';state.autoLog=true;selectRole(next.role)}
};
function renderQueue(reveal=false){
  const d=state.data;if(!d)return;
  const tally=(k,rows=d.rows)=>rows.filter(r=>r.status===k).length;
  const checked=tally('checked'), total=d.rows.length;
  const rig=$('rigProgress'), ready=d.rows.filter(r=>r.rig?.status==='ready').length;
  const failures=d.rows.filter(r=>r.rig?.status==='failed').length;
  rig.hidden=!d.rigService?.mode;
  rig.classList.toggle('warn',!!failures);
  rig.lastElementChild.textContent=ready+' / '+(checked+tally('review'))+' 已替換';
  rig.dataset.tip=failures?failures+' 位替換異常，點擊查看':d.rigService?.role?'正在處理 '+roleTitle(d.rigService.role)+'，點擊查看':'已封存角色的骨架替換進度，點擊查看最新交付';
  composed('ratio','<b>'+checked+'</b> / '+total);
  $('bar').firstChild.style.width=(checked/total*100)+'%';$('bar').dataset.tip='已複驗 '+(checked/total*100).toFixed(1)+'%';
  const keys=['checked','active','waiting','review','failed'];
  composed('totals',keys.filter((k,i)=>i<3||tally(k)).map(k=>'<span data-state="'+k+'"><i class="light"></i>'+statuses[k]+' <b>'+tally(k)+'</b></span>').join(''));
  composed('filters',['all',...keys].map(k=>'<button data-filter="'+k+'" aria-pressed="'+(state.filter===k)+'">'+(statuses[k]||'所有狀態')+'<span>'+(k==='all'?total:tally(k))+'</span></button>').join(''));
  $('filter').classList.toggle('on',state.filter!=='all');
  const q=$('search').value.toLowerCase().trim();
  let out='';
  for(const [k,name] of Object.entries(groups)){
    const rows=d.rows.filter(r=>group(r.role)===k);
    const list=rows.filter(r=>(state.filter==='all'||r.status===state.filter)&&[name,roleTitle(r.role),r.role,pad(d.rows.indexOf(r)+1)].join(' ').toLowerCase().includes(q));
    if(!list.length)continue;
    const expanded=!state.closed.has(k);
    out+='<button class="group" data-group="'+k+'" aria-expanded="'+expanded+'">'+icon('down')+name+'<span class="groupCount">'+tally('checked',rows)+' / '+rows.length+'</span></button>';
    if(!expanded)continue;
    for(const r of list){
      let id=r.role, status=uiStatus(r),selected=d.selected===id;
      out+='<button class="role'+(selected?' selected':'')+'" data-role="'+esc(id)+'" data-state="'+status+'" aria-current="'+selected+'" data-tip="'+esc(id)+'"><span class="portrait"><img fetchpriority="low" decoding="async" data-src="'+media(id,'@front','face')+'" alt=""></span><span class="roleText"><span class="roleName">'+esc(roleTitle(id))+'</span><span class="roleSub"><span class="index">#'+pad(d.rows.indexOf(r)+1)+'</span> · '+statuses[status]+(status==='active'?' · '+r.lane:'')+(r.rig?'<span class="rigShort">· '+rigLabels[r.rig.status]+'</span>':'')+'</span></span><span class="mark">'+icon(status)+'</span></button>';
    }
  }
  if(composed('roles',out||empty('沒有符合條件的角色')))loadVisible('roles');
  if(reveal)document.querySelector('.role.selected')?.scrollIntoView({block:'nearest'});
}
function details(){
  const d=state.data,r=currentRow(),status=uiStatus(r);
  txt('name',roleTitle(r.role));
  $('viewNote').hidden=!r.hasNote;
  $('viewNote').href='/api/note/'+encodeURIComponent(d.selected);
  $('inspectModel').hidden=r.rig?.status!=='ready';
  $('status').dataset.state=status;composed('status','<i class="light"></i>'+statuses[status]);
  const timing=r.ended?' · '+time(r.ended)+' 結束':r.started?' · '+time(r.started)+' 開始':'';
  composed('identity',groups[group(r.role)]+' · #'+pad(d.rows.indexOf(r)+1)+timing+'<span class="mono">'+esc(r.role)+'</span>');
  $('identity').dataset.tip=r.role+(r.notes?' · '+r.notes:'');
  $('drive').href='https://drive.google.com/drive/folders/'+encodeURIComponent(r.folder);
  toggle('track',!state.pinned);label('track',state.pinned?'跟隨目前製作的角色':'已跟隨製作中角色，點選以固定');
}
function selectRole(id){
  if(id){state.lane=state.data.rows.find(r=>r.role===id)?.lane||state.lane}
  state.pinned=id;
  if(!id){state.tab='renders';state.pick='';reset();state.filter='all';$('search').value='';state.closed.clear()}
  mobile(false);update(true)
}
$('roles').onclick=e=>{
  const b=e.target.closest('button');if(!b)return;
  if(b.dataset.role)return selectRole(b.dataset.role);
  let g=b.dataset.group;
  if(state.closed.has(g))state.closed.delete(g);else state.closed.add(g);
  renderQueue()
};
$('search').oninput=()=>{state.closed.clear();renderQueue()};
function menu(open){$('filters').hidden=!open;$('filter').setAttribute('aria-expanded',open)}
$('filter').onclick=()=>menu($('filters').hidden);
$('filters').onclick=e=>{let b=e.target.closest('button');if(!b)return;state.filter=b.dataset.filter;state.closed.clear();menu(false);renderQueue()};
document.addEventListener('pointerdown',e=>{if(!e.target.closest('.searchRow'))menu(false)});
$('track').onclick=()=>selectRole(state.pinned?'':state.data?.selected);
$('refresh').onclick=()=>update(true);
$('pause').onclick=()=>{
  state.paused=!state.paused;state.loading=false;state.req++;$('refresh').classList.remove('busy');
  connection();if(!state.paused)update(true)
};
function mobile(open){$('queue').classList.toggle('show',open);$('shade').hidden=!open}
$('showQueue').onclick=()=>{mobile(true);$('search').focus()};
$('shade').onclick=()=>mobile(false);
let zoom=1, dx=0,dy=0, drag=null, pending='', displayed='', selectedFile='', files=[], at=0;
const display=$('display');
function transform(){
  const img=$('canvas').firstElementChild;
  if(img){
    const maxX=display.clientWidth*zoom*.47, maxY=display.clientHeight*zoom*.47;
    dx=Math.max(-maxX,Math.min(dx,maxX));dy=Math.max(-maxY,Math.min(dy,maxY));
    img.style.transform='translate('+dx+'px,'+dy+'px) scale('+zoom+')';
  }
  display.style.cursor=zoom>1?(drag?'grabbing':'grab'):'zoom-in';
  txt('zoomValue',Math.round(zoom*100)+'%');$('minus').disabled=zoom<=1;$('plus').disabled=zoom>=8;
}
function reset(){zoom=1;dx=dy=0;drag=null;transform()}
function setZoom(n,x=0,y=0){
  if(!files.length)return;
  n=Math.min(8,Math.max(1,n));
  if(n===1)return reset();
  if(!state.pick&&state.tab==='renders'){state.pick=files[at][0];updateLabel()}
  dx=x-(x-dx)*n/zoom;dy=y-(y-dy)*n/zoom;zoom=n;transform()
}
display.addEventListener('wheel',e=>{
  if(!files.length)return;
  e.preventDefault();const b=display.getBoundingClientRect();
  setZoom(zoom*Math.exp(-Math.sign(e.deltaY)*.17),e.clientX-b.left-b.width/2,e.clientY-b.top-b.height/2)
},{passive:false});
display.onpointerdown=e=>{
  if(e.target.closest('button,a,.zoom')||zoom<=1||e.button!==0)return;
  drag={x:e.clientX-dx,y:e.clientY-dy};display.setPointerCapture(e.pointerId);transform()
};
let calm;
display.addEventListener('pointermove',()=>{display.classList.add('showArrows');clearTimeout(calm);calm=setTimeout(()=>display.classList.remove('showArrows'),1800)});
display.onpointermove=e=>{if(drag){dx=e.clientX-drag.x;dy=e.clientY-drag.y;transform()}};
display.onlostpointercapture=display.onpointerup=()=>{drag=null;transform()};
display.ondblclick=e=>{if(!e.target.closest('button,a,.zoom'))reset()};
$('plus').onclick=()=>setZoom(zoom*1.3);$('minus').onclick=()=>setZoom(zoom/1.3);
$('fit').onclick=$('zoomValue').onclick=reset;
function full(){
  if(document.fullscreenElement)document.exitFullscreen();
  else document.querySelector('.viewer').requestFullscreen().catch(()=>window.open($('open').href,'_blank','noopener'))
}
$('exitFull').onclick=$('full').onclick=full;document.onfullscreenchange=()=>{reset();if(document.fullscreenElement)display.focus()};
// Use the actual neutral studio backdrop around the uncropped image. Transparent art stays on the dark stage.
function backdrop(img){
  const c=document.createElement('canvas');c.width=c.height=6;
  const ctx=c.getContext('2d',{willReadFrequently:true});
  const w=img.naturalWidth,h=img.naturalHeight;
  const points=[[0,0],[0,h-2],[w-2,0],[w-2,h-2]].map(([x,y])=>{
    ctx.clearRect(0,0,1,1);ctx.drawImage(img,x,y,2,2,0,0,1,1);
    return ctx.getImageData(0,0,1,1).data
  });
  if(points.some(p=>p[3]<248)||points.some(p=>p.slice(0,3).some((v,i)=>Math.abs(v-points[0][i])>32)))return '';
  const color=p=>'rgb('+p[0]+','+p[1]+','+p[2]+')';
  return 'linear-gradient('+color(points[0])+','+color(points[1])+')'
}
function stripControls(){
  const f=$('film');
  $('prevStrip').disabled=f.scrollLeft<2;$('nextStrip').disabled=f.scrollLeft+f.clientWidth>=f.scrollWidth-2;
}
function updateLabel(){
  const src=state.tab==='sources',latest=$('latest');
  latest.classList.toggle('browse',!!state.pick||src);
  latest.lastElementChild.textContent=src?(files[at]?.[3]||'原始視圖'):state.pick?'回到最新':'最新渲染';
  label('latest',src?'查看最新產出':state.pick?'恢復跟隨最新圖片':'自動顯示最新渲染，點選以固定此圖');
  latest.hidden=!files.length;latest.disabled=src&&!state.data.images.length;
}
function pick(index){
  if(!files[index])return;
  if(drag)return;
  state.pick=files[index][0];reset();gallery(true)
}
function gallery(reveal=false){
  let d=state.data,src=state.tab==='sources';
  if(currentRow().status==='waiting')src=true;
  files=src?views:d.images;
  if(state.pick&&!files.some(x=>x[0]===state.pick))state.pick='';
  at=Math.max(0,files.findIndex(x=>x[0]===state.pick));
  const item=files[at],path=item?imgURL(item):'';
  toggle('renders',!src);toggle('sources',src);txt('nRenders',d.images.length);
  $('renders').disabled=!d.images.length;$('renders').dataset.tip=d.images.length?'':'此角色還沒有渲染圖';
  txt('position',files.length?(at+1)+' / '+files.length:'');
  $('older').disabled=at>=files.length-1;$('newer').disabled=at<=0;
  for(let k of ['open','newer','older','dimensions'])$(k).hidden=!item;
  document.querySelector('.zoom').hidden=!item;
  updateLabel();
  const html=files.map((x,i)=>'<button class="shot" data-idx="'+i+'" aria-label="'+esc(x[3]||x[0])+'"><img alt="" fetchpriority="low" decoding="async" data-src="'+imgURL(x,'thumb')+'"></button>').join('');
  const film=$('film');
  const oldPos=film.scrollLeft;
  const oldIndex=Number(film.querySelector('.current')?.dataset.idx??-1);
  const step=film.firstElementChild?.offsetWidth+8;
  const changed=composed('film',html||empty('等待 Agent 輸出第一張圖'));
  if(changed)loadVisible('film');
  const active=film.children[at];
  if(item&&active){
    film.querySelector('.current')?.classList.remove('current');active.classList.add('current');
    if(reveal||(changed&&!state.pick))film.scrollLeft=active.offsetLeft-film.offsetLeft-(film.clientWidth-active.clientWidth)/2;
    else if(changed&&oldIndex>=0&&step)film.scrollLeft=oldPos+(at-oldIndex)*step;
  }
  stripControls();
  if(!item){
    txt('empty',d.issue||(d.scanning?'正在載入渲染紀錄…':'正在等待第一張渲染圖'));$('empty').hidden=false;
    selectedFile=pending=displayed='';$('canvas').replaceChildren();$('canvas').style.background='';
    txt('file','暫無圖片');txt('fileTime','');return
  }
  if(path===pending||path===displayed&&pending==='')return;
  const key=d.selected+'/'+item[0];
  if(key!==selectedFile)reset();
  if(!displayed||!displayed.startsWith('/media/'+d.selected+'/')){
    $('canvas').replaceChildren();displayed='';txt('empty','讀取圖片中…');$('empty').hidden=false;
    txt('file','載入中…');txt('fileTime','');txt('dimensions','');$('open').removeAttribute('href')
  }
  selectedFile=key;pending=path;
  const img=new Image();img.fetchPriority='high';img.draggable=false;img.alt=roleTitle(d.selected)+' · '+(item[3]||item[0]);
  img.onload=()=>{
    if(pending!==path)return;
    $('canvas').style.background=backdrop(img);
    $('canvas').replaceChildren(img);$('empty').hidden=true;
    displayed=path;pending='';transform();$('open').href=path;
    txt('file',item[3]?item[3]+' · 原始設計圖':item[0]);$('file').dataset.tip=item[0];
    txt('dimensions',img.naturalWidth+' × '+img.naturalHeight);
    txt('fileTime',src?'':new Date(item[1]).toLocaleTimeString('zh-TW',{timeZone:'Asia/Taipei',hourCycle:'h23'}))
  };
  img.onerror=()=>{if(pending!==path)return;pending='';displayed='';txt('empty','圖片暫時無法讀取，更新時重試');$('empty').hidden=false};
  img.src=path
}
$('film').addEventListener('load',e=>{if(e.target.tagName==='IMG')e.target.style.background=backdrop(e.target)},true);
$('film').onclick=e=>{const b=e.target.closest('.shot');if(b)pick(+b.dataset.idx)};
$('film').onscroll=stripControls;
$('film').addEventListener('wheel',e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)&&$('film').scrollWidth>$('film').clientWidth){e.preventDefault();$('film').scrollLeft+=e.deltaY}},{passive:false});
function stripMove(k){$('film').scrollBy({left:k*$('film').clientWidth*.8,behavior:'smooth'})}
$('prevStrip').onclick=()=>stripMove(-1);$('nextStrip').onclick=()=>stripMove(1);
$('older').onclick=()=>pick(at+1);$('newer').onclick=()=>pick(at-1);
function changeTab(tab){if(!state.data)return;state.tab=tab;state.pick='';reset();gallery(true)}
$('renders').onclick=()=>changeTab('renders');$('sources').onclick=()=>changeTab('sources');
$('latest').onclick=()=>{if(state.pick||state.tab==='sources')changeTab('renders');else pick(at)};
const modes={queued:'排程中',running:'製作中',interrupted:'已中斷',failed:'排程失敗',finished:'批次結束',stopped:'已停止'};
const types={usage:'交件用量',rig:'雨森 428 · 換骨',rigOK:'雨森 428 · 已替換',checked:'複驗通過',review:'待複查',start:'接手角色',stage:'製作',worker:'背景程序',alert:'警示',system:'排程'};
function actionName(text){
  for(const [pattern,title] of [
    [/reopen|re-import|reimport|roundtrip|verif|seal(ed|ing)|checks?sum/i,'檔案複驗'],
    [/export|deliver|handoff|packag/i,'匯出交付'],[/performance|profiling|benchmark/i,'效能測試'],
    [/dynamics|physics|pendulum|spring|secondary|simulat/i,'物理動態'],
    [/\b(walk|run|bow|jump|roll|idle|motions?|animation|actions?|clips?|gait|crouch)\b/i,'動作測試'],
    [/rigging|skeleton|weights|armature|skinning|\brig\b/i,'骨架蒙皮'],[/expression|blink|smile|disdain|shape keys|mood/i,'表情'],
    [/lapel|garment|clothing|coat|tailor|seam|boot|jacket|dress|trouser|mantle|cuff|collar|hem|skirt|uniform|armhole|sleeve/i,'服裝'],
    [/insignia|pendant|slings?|strap|emblem|accessor|harness|equipment|attachments?|hardware/i,'配件'],
    [/hair|scalp|crown|\blocs\b/i,'髮型'],[/face|facial|eyes?|nose|jaw|ear\b/i,'臉部'],
    [/anatomy|body|hand|finger|palm|torso/i,'體型'],
    [/reference|imagegen|design sheet/i,'角色參考圖'],[/rendering|render\b/i,'渲染']
  ]) if(pattern.test(text))return title;
  return '製作';
}
function parseLine(line,kind){
  const m=line.match(/^(\d{1,3}[a-z]?)(?:\s+resume\d+)?(?:\s*\|\s*|\s+)(.*)$/i);
  const body=m?m[2]:line;
  const tag=kind==='stage'?actionName(body):types[kind];
  return {tag:(m?m[1]+' · ':'')+tag,body:body.replaceAll(' | ',' · ')}
}
function agents(){
  const d=state.data;
  if(!d.lanes)return;
  composed('agents',d.lanes.map(a=>{
    const running=a.mode==='running', bad=a.errors.length>0;
    const name=a.role?.startsWith('chr_')?roleTitle(a.role):'Agent '+a.lane;
    const stage=bad?'製作異常':a.mode==='queued'?'配額確認中':running?parseLine(a.stage||'','stage').tag:(modes[a.mode]||'已停止');
    const info='Agent '+a.lane+' · '+name+' · '+(a.stage||'')+' · '+time(a.activity);
    const zh={Cave:'洞窟',Tower:'雷塔',Volcano:'火山',Temple:'光殿',Rainforest:'雨林',Icecap:'冰原',Deepsea:'深海',Lab:'實驗室',Labyrinth:'迷宮',Space:'空間'};
    const shortName=innerWidth<=560?(zh[name.split(' ')[0]]||name):name;
    return '<button class="lane '+(bad?'unhealthy':running?'':'stopped')+'" data-lane="'+a.lane+'" aria-pressed="'+(d.lane===a.lane&&!state.pinned)+'" data-tip="'+esc(info)+'" aria-label="'+esc(info)+'"><strong>'+a.lane+'<i class="light"></i></strong><span><b>'+esc(shortName)+'</b><small>'+esc(stage)+'</small></span></button>'
  }).join(''))
}
$('agents').onclick=e=>{
  const b=e.target.closest('.lane');if(!b)return;
  const lane=state.data.lanes.find(a=>a.lane===b.dataset.lane);
  state.lane=lane.lane;state.autoLog=true;state.log='roleLog';
  if(lane.mode==='queued'&&lane.role.startsWith('chr_'))return selectRole(lane.role);
  if(lane.mode!=='running'){
    const latest=state.data.rows.filter(r=>r.lane===lane.lane).sort((a,b)=>b.started.localeCompare(a.started))[0];
    if(latest)return selectRole(latest.role)
  }
  selectRole('')
};
function activity(changed=false){
  const d=state.data, row=currentRow(),running=d.mode==='running',root=$('logs');
  const stage=d.stage||d.stageFile||'等待排程更新';
  $('working').classList.toggle('live',running&&!d.lanes.find(a=>a.lane===d.lane)?.errors.length&&!state.paused&&!state.offline);
  txt('current','Agent '+d.lane+' · '+((running||d.mode==='queued')&&d.role.startsWith('chr_')?roleTitle(d.role):running?d.role:modes[d.mode]||d.mode));
  txt('headline',stage.replaceAll(' | ',' · '));
  const child=d.health.child;
  txt('pid',running&&child.pid?'PID '+child.pid+(child.live?'':' · 離線'):modes[d.mode]||d.mode);
  $('activeBox').dataset.tip='目前排程 · '+(d.role||'')+' · '+(d.event||'');
  txt('diagnostics','Agent '+(child.pid||'—')+'   /   排程 '+(d.health.controller.pid||'—')+'   /   監看 '+(d.health.watchdog.pid||'—')+'\n排程紀錄 '+time(d.updated)+'   監看心跳 '+time(d.watch));
  for(const tab of ['allLog','roleLog','jobs'])toggle(tab,state.log===tab);
  const logs=state.log==='jobs'?d.workers:d.logs.filter(x=>state.log==='allLog'||x[1]===d.selected);
  let list=logs.slice().reverse();
  let out='';
  if(state.log==='roleLog'&&row.notes){
    out='<article class="entry '+row.status+'"><div class="entryTop"><time>'+time(row.ended)+'</time><em>交付備註</em></div><p>'+esc(row.notes)+'</p></article>';
  }
  if(state.log==='roleLog'&&row.rig){
    const a=row.rig;
    const msg=a.status==='ready'?a.core+' 根主骨架 · 共 '+a.bones+' 骨 · '+a.clips+' 段動作 · '+a.frames+' 幀 · GLB '+a.samples+' 次姿勢比對'+(a.surface_points?' · 切換動作後比對 '+a.surface_points.toLocaleString()+' 個頂點樣本':'')+'<br>'+esc(a.folder):esc(a.stage);
    out='<article class="entry rigOK"><div class="entryTop"><time>'+time(a.updated)+'</time><em>雨森 428 · '+(a.status==='ready'?'雙格式已驗證':rigLabels[a.status])+'</em></div><p>'+msg+'</p></article>'+out;
  }
  out+=list.map(([ts,r,kind,line])=>{
    const l=parseLine(line,kind);
    const tag=state.log==='allLog'&&r?roleTitle(r)+' · '+l.tag:l.tag;
    return '<article class="entry '+kind+'"><div class="entryTop"><time>'+esc(time(ts))+'</time><em>'+esc(tag)+'</em></div><p>'+esc(l.body)+'</p></article>'
  }).join('');
  const before=root.scrollHeight,top=root.scrollTop;
  const diff=composed('logs',out||empty(state.log==='jobs'?'此角色尚無背景程序起訖紀錄':row.status==='waiting'?'角色尚未開始製作':'等待新的工作紀錄'));
  if(changed||state.autoLog)root.scrollTop=0;
  else if(diff)root.scrollTop=top+root.scrollHeight-before;
  toggle('followLog',state.autoLog);
  const health=(key,name,symbol)=>{
    const h=d.health[key],stale=d.lanes.find(a=>a.lane===d.lane).errors.some(x=>x.includes(key==='watchdog'?'監看':'排程'));
    return '<span class="'+(running&&(!h.live||stale)?'error':'')+'" data-tip="PID '+esc(h.pid||'—')+' · '+esc(time(key==='watchdog'?d.watch:d.updated))+'">'+icon(symbol)+name+(!running?'已停止':!h.live?'離線':stale?'逾時':'正常')+'</span>'
  };
  composed('health',health('controller','排程','cpu')+health('watchdog','監看','shield'))
}
for(const tab of ['allLog','roleLog','jobs'])$(tab).onclick=()=>{state.log=tab;state.autoLog=true;if(state.data)activity(true)};
$('logs').onscroll=()=>{state.autoLog=$('logs').scrollTop<5;toggle('followLog',state.autoLog)};
$('followLog').onclick=()=>{state.autoLog=true;$('logs').scrollTop=0;toggle('followLog',true)};
$('info').onclick=()=>$('help').showModal();$('close').onclick=()=>$('help').close();
document.addEventListener('keydown',e=>{
  if($('help').open||$('modelReview').open)return;
  if(e.key==='Escape'){mobile(false);menu(false)}
  if(e.target.matches('input'))return;
  if(e.key==='ArrowRight')pick(at+1);
  if(e.key==='ArrowLeft')pick(at-1);
  if(e.key.toLowerCase()==='f'&&!e.ctrlKey&&!e.metaKey)full()
});
let grip=null;
for(const id of ['leftGrip','rightGrip']){
  const el=$(id);
  el.onpointerdown=e=>{if(innerWidth<=1050)return;el.setPointerCapture(e.pointerId);grip=id;el.classList.add('resizing');document.body.style.userSelect='none'};
  el.onpointermove=e=>{
    if(grip!==id)return;
    const left=id==='leftGrip',other=left?document.querySelector('.activity'):document.querySelector('.queue');
    const w=Math.max(left?240:295,Math.min(left?e.clientX:innerWidth-e.clientX,innerWidth-other.clientWidth-400,520));
    document.documentElement.style.setProperty(left?'--left':'--right',w+'px')
  };
  el.onlostpointercapture=()=>{grip=null;el.classList.remove('resizing');document.body.style.userSelect=''};
  el.ondblclick=()=>document.documentElement.style.removeProperty(id==='leftGrip'?'--left':'--right');
}
const tip=$('tip');let timer;
function hide(){clearTimeout(timer);tip.hidden=true}
function show(e){
  const t=e.target.closest('[data-tip],button[aria-label],a[aria-label]');
  if(!t||t.contains(e.relatedTarget))return;
  hide();const message=t.dataset.tip||t.getAttribute('aria-label');
  if(!message)return;
  timer=setTimeout(()=>{
    if(!t.isConnected)return;
    const b=t.getBoundingClientRect();
    (document.fullscreenElement||document.body).append(tip);
    tip.textContent=message;tip.hidden=false;
    tip.style.left=Math.max(6,Math.min(innerWidth-tip.offsetWidth-6,b.left+b.width/2-tip.offsetWidth/2))+'px';
    tip.style.top=(b.bottom+tip.offsetHeight+10<innerHeight?b.bottom+7:b.top-tip.offsetHeight-7)+'px';
  },380)
}
document.addEventListener('pointerover',show);document.addEventListener('focusin',show);
for(const e of ['pointerout','focusout','pointerdown','scroll'])document.addEventListener(e,hide,true);
window.onresize=()=>{if(state.data)agents();stripControls();if(innerWidth>1050)mobile(false)};
document.addEventListener('visibilitychange',()=>{if(!document.hidden)update()});
update();setInterval(update,3000);setInterval(clock,1000);
