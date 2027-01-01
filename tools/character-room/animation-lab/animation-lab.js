"use strict";
function createAnimationLab(){
 const css=document.createElement('link');
 css.rel='stylesheet';css.href='/animation-lab.css';document.head.append(css);
 const root=document.createElement('section');
 root.id='poseLab';root.hidden=true;document.body.append(root);
 let comparisonLayers={},preferredModel='B';
 let rows=[],selected,active,ui,video,track,open=false,epoch=0,zoom=1,dx=0,dy=0;
 let cutIn=0,cutOut=0,movieURL,library={},picks={},noteTimer,callback;
 let bones={},classes={videos:{},skeletons:{}};
 let localYouTube={},filmDates={};
 const stateKey='cosmos.animationLab.v3';
 let browsing=false,currentFilm,films;
 function recoverMarks(db){
  const receipt=stateKey+'.recovery1';
  const read=key=>JSON.parse(db.getItem(key)||'null');
  const current=read(stateKey);
  if(current&&db.getItem(receipt))return current;
  const v2=read('cosmos.animationLab.v2');
  const v1={videos:read(storage),skeletons:read(storage+'.bones')};
  if(!v2&&!v1.videos&&!v1.skeletons)return current;
  const result=current?structuredClone(current):snapshot({}, {}, {videos:{},skeletons:{}});
  if(result.schema!==3||!result.videos||!result.skeletons||!result.classification)throw Error('Unknown mark format');
  let videos=0,rigs=0,skipped=0;
  for(const group of ['videos','skeletons']){
   const changes=result.classification[group];
   for(const [id,items] of Object.entries(v2?.classification?.[group]||{})){
    const active=group==='videos'?result.videos[id]||[]:[result.skeletons[id]];
    for(const [key,value] of Object.entries(items)){
     if(active.some(x=>x?.key===key))continue;
     const target=changes[id]??={};
     target[key]??=value;
    }
   }
   for(const old of [v2,v1]){
    for(const [id,clip] of Object.entries(old?.[group]||{})){
     if(!clip?.key)throw Error('Invalid legacy clip');
     if(changes[id]?.[clip.key]===false){skipped++;continue}
     if(group==='videos'){
      const list=result.videos[id]??=[];
      if(list.some(x=>x.key===clip.key))continue;
      list.push(clip);videos++;
     }else if(!result.skeletons[id]){
      result.skeletons[id]=clip;rigs++;
     }else if(result.skeletons[id].key!==clip.key||result.skeletons[id].variant!==clip.variant)skipped++;
    }
   }
  }
  const backup=stateKey+'.beforeRecovery1';
  if(!db.getItem(backup))db.setItem(backup,JSON.stringify({current,v2,v1}));
  if(JSON.stringify(read(stateKey))!==JSON.stringify(current))throw Error('Marks changed during recovery');
  const encoded=JSON.stringify(result);
  db.setItem(stateKey,encoded);
  if(db.getItem(stateKey)!==encoded)throw Error('Recovery verification failed');
  db.setItem(receipt,'舊標記已合併　影片 +'+videos+'　骨架 +'+rigs+(skipped?'　衝突保留新版 '+skipped+' 筆':''));
  return result;
 }
 function picked(id,key){return picks[id]?.find(item=>item.key===key)}
 function setVideo(map,id,key,item){
  const rest=(map[id]||[]).filter(x=>x.key!==key);
  if(item)rest.unshift(item);
  if(rest.length)map[id]=rest;else delete map[id];
 }
 function toggleVideo(row,film,range={}){
  const next={...picks},key=film.key,remove=picked(row.id,key);
  setVideo(next,row.id,key,remove?null:{markedAt:Date.now(),action:row.name,weapon:row.weapon,key,title:film.title,source:sourceURL(key),cutIn:0,cutOut:0,time:0,...range});
  const classification={...classes,videos:{...classes.videos}};
  if(!remove)classification.videos[row.id]={...classes.videos[row.id],[key]:{title:film.title}};
  try{localStorage.setItem(stateKey,JSON.stringify(snapshot(next,bones,classification)))}
  catch{alert('無法儲存，原有標記已保留');return}
  picks=next;classes=classification;
  list();mark();
  if(browsing)paintFilms();
 }
 function snapshot(videos=picks,skeletons=bones,classification=classes){
  return {schema:3,videos,skeletons,classification};
 }
 // Reviewed framing exclusions. Keep the original records intact for export and recovery.
 const croppedFilms=new Set([
  'refn141','refn142','refn144','soloBlast','soloShot','soloSide',
  'refn135','refn136','dd11','e7','e14','e31','e34','e35',
  '@Vn1T2kBkMuI','@kCmtSWA6ARM','@qtJqRAqmZTs'
 ]);
 const fullBody=key=>!croppedFilms.has(key);
 const visiblePicks=id=>(picks[id]||[]).filter(c=>fullBody(c.key));
 const visibleRig=id=>fullBody(bones[id]?.key)?bones[id]:undefined;
 function allowed(rig,key){
  return !!key&&fullBody(key)&&!(rig&&(library[key]?.[6]?.partialAction||library[key]?.[6]?.videoOnly))&&!(rig&&key.startsWith('@')&&!localYouTube[key])&&classes[rig?'skeletons':'videos'][selected.id]?.[key]!==false;
 }
 const storage='cosmos.animationLab.v1';
 const extras={weapons:false,hands:true};
 const paths={
  sword:'M9 14 18 3l4-1-1 5-11 9M5 11l8 8M3 21l6-6M2 19l3 3',
  palm:'M7 13V5a1.5 1.5 0 0 1 3 0v6-8a1.5 1.5 0 0 1 3 0v8-7a1.5 1.5 0 0 1 3 0v8-5a1.5 1.5 0 0 1 3 0v9q0 6-6 6h-1q-4 0-6-4l-4-6q0-3 3-1l2 2Z',
  begin:'M10 3H5v18h5M13 8l5 4-5 4Z',end:'M14 3h5v18h-5M6 8l5 4-5 4Z',
  play:'M6 4L20 12 6 20Z',pause:'M8 5v14M16 5v14',
  back:'M5 5v14M19 5 8 12l11 7Z',next:'M19 5v14M5 5l11 7-11 7Z',
  remap:'M3 7h17l-4-4m4 4-4 4M21 17H4l4-4m-4 4 4 4',
  diamond:'M12 2L22 12 12 22 2 12Z',
  star:'M12 2l3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1Z',
  layers:'M2 8l10-5 10 5-10 5ZM2 12l10 5 10-5M2 16l10 5 10-5',
  reset:'M3 4v6h6M3 10a9 9 0 1 1 2 8',
  save:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
  link:'M10 4H4v16h16v-6M13 3h8v8M21 3 10 14',
  loop:'M4 10V8q0-3 3-3h12l-3-3m3 3-3 3M20 14v2q0 3-3 3H5l3 3m-3-3 3-3',
  forward:'M5 12h14m-6-6 6 6-6 6',clear:'M6 6l12 12M6 18 18 6'
 };
 function icon(name){
  return '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+paths[name]+'"/></svg>';
 }
 function btn(id,name,title){
  return '<button type="button" id="pl-'+id+'" title="'+title+'" aria-label="'+title+'">'+icon(name)+'</button>';
 }
 function el(id){return document.getElementById('pl-'+id)}
 function option(value,text){return new Option(text,value)}
 function sourceURL(key){
  return library[key]?.[1]||'https://www.youtube.com/watch?v='+key.slice(1);
 }
 function game(key){
  return library[key][6]?.game||(key.startsWith('m')?'魔物獵人 荒野':'艾爾登法環');
 }
 function detailTitle(k){
  const d=library[k]?.[6]?.details;
  return d?[d.fingers&&'五指',d.blades&&'刀劍',d.shield&&'盾牌'].filter(Boolean).join('＋'):'';
 }
 const reviewedByAction=new Map(),partialByAction=new Map(),batchByAction=new Map();
 const reviewRoutes=new Map([['#animation-lab/references','suggested'],['#animation-lab/partial','partial'],['#animation-lab/staff-shotgun','batch']]);
 function suggestions(id,index=reviewedByAction){
  if(visiblePicks(id).length)return [];
  return (index.get(id)||[]).filter(item=>fullBody(item.key)&&classes.videos[id]?.[item.key]!==false);
 }
 function links(row){
  const {refs,extra}=motionReferences(row);
  const order=[...new Set(refs.values())];
  const ranked=Array.from(refs).sort(([a],[b])=>{
   if(row.id.includes('dual_flurry'))return 0;
   const score=k=>library[k][3]-(library[k][5]?15:0);
   return (score(a)<30)-(score(b)<30) || order.indexOf(refs.get(a))-order.indexOf(refs.get(b))
    || Math.floor(score(b)/20)-Math.floor(score(a)/20);
  });
    const partial=el('filter').value==='partial'?suggestions(row.id,partialByAction):[];
  return [...partial,...suggestions(row.id),...Array.from(ranked,([key,reason])=>({key,reason,title:library[key]?.[0],game:game(key)})),
   ...extra.map(x=>({key:'@'+x.code,reason:localYouTube['@'+x.code]?'本機影片':'外部影片',title:x.title,game:'YouTube'}))];
 }
 function report(msg){
  el('notice').textContent=msg;clearTimeout(noteTimer);
  noteTimer=setTimeout(()=>el('notice').textContent='',4000);
 }
 function save(rig=false){
  try{localStorage.setItem(stateKey,JSON.stringify(snapshot()));report('已儲存在此瀏覽器')}
  catch{report('無法儲存，請匯出清單保留本次選擇')}
 }
 function progress(){
  const total=rows.filter(r=>visiblePicks(r.id).length).length;
  el('progress').textContent=browsing&&!actionMode?'★ '+rows.filter(r=>picked(r.id,currentFilm.key)).length+' 個動作':'★ '+total+'　◆ '+rows.filter(r=>visibleRig(r.id)).length+' / '+rows.length;
  el('bar').value=total;el('bar').max=rows.length||1;
 }
 function motionSide(row){
  // Some legacy roll IDs omit direction. Use the mounted action wording.
  const side=row.name.match(/([左右])起/)?.[1]||row.name.match(/([左右])(?=翻滾|肩|跳|橫掃)/)?.[1]
   ||row.name.match(/([左右])(?=曲射|直射|散射)/)?.[1];
  return side==='左'?'L':side==='右'?'R':'';
 }
 function matches(){
  const q=el('search').value.toLowerCase().trim(), w=el('weapon').value, k=el('kind').value, s=el('filter').value;
  return rows.filter(r=>(!w||r.weapon===w)&&(!k||r.kind===k)&&(browsing||!s||(s==='batch'?suggestions(r.id,batchByAction).length>0:s==='partial'?suggestions(r.id,partialByAction).length>0:s==='suggested'?suggestions(r.id).length>0:!!(s.startsWith('bone')?visibleRig(r.id):visiblePicks(r.id).length)===s.endsWith('picked')))
   && (r.weapon+r.name+r.id).toLowerCase().includes(q));
 }
 const foldsKey=storage+'.folds';
 let folds={},cuts={},buttons=new Map(),segments=[],defaults,treeDirty=true;
 function buildTree(){
  const container=el('rows'),entries=new Map(rows.map(r=>[r.id,r]));
  buttons.clear();
  const sections=new Map();
  function section(parent,key,title,cls){
   if(sections.has(key))return sections.get(key);
   const box=document.createElement('details'),heading=document.createElement('summary');
   box.className='motionFold '+cls;box.dataset.labFold=key;box.open=!!folds[key];
   box.ontoggle=()=>{
    if(!box.isConnected||browsing)return;
    folds[key]=box.open;
    try{localStorage.setItem(foldsKey,JSON.stringify(folds))}catch{}
   };
   heading.textContent=title;
   box.append(heading);parent.append(box);sections.set(key,box);
   return box;
  }
  container.replaceChildren();
  // Reuse mounted grouping, order and artwork. Keep the original button handlers in the player.
  for(const source of document.querySelectorAll('#clipButtons39 button[data-clip],#comboPicker button[data-combo-clip="chr_roll_dodge"]')){
   const id=source.dataset.clip||source.dataset.comboClip,row=entries.get(id);
   if(!row||buttons.has(id))continue;
   let parent=container,key='';
   const ancestors=[];
   for(let n=source.parentElement;n&&n.id!=='clipButtons39'&&n.id!=='comboPicker';n=n.parentElement){
    if(n.matches('details,.weaponRow'))ancestors.unshift(n);
   }
   for(const n of ancestors){
    if(n.tagName==='DETAILS'){
     key=n.dataset.fold?.replace(/^combo\//,'motion/')||key+'/'+n.firstElementChild.textContent;
     parent=section(parent,key,n.firstElementChild.textContent.split(' · ')[0],n.classList.contains('weaponGrip')?'weaponGrip':'');
    }else{
     key+='/'+n.dataset.kind;
     if(!sections.has(key)){
      const line=n.cloneNode(false);
      line.append(n.firstElementChild.cloneNode(true));parent.append(line);sections.set(key,line);
     }
     parent=sections.get(key);
    }
   }
   const b=document.createElement('button');
   b.type='button';b.dataset.motion=id;
   const side=motionSide(row);
   if(side)b.dataset.side=side;
   b.append(source.querySelector('svg').cloneNode(true));
   bindMotion(b,row);
   b.dataset.name=side?side+' · '+row.name:source.getAttribute('aria-label')||row.name;
   parent.append(b);buttons.set(id,b);
  }
  treeDirty=buttons.size!==rows.length;
 }
 function list(){
  progress();
  if(treeDirty)buildTree();
  const found=matches(),visible=new Set(found.map(r=>r.id));
  el('count').textContent=found.length+' 項';
  for(const [id,b] of buttons){
   b.hidden=!visible.has(id);
   const pick=browsing&&!actionMode?picked(id,currentFilm.key):visiblePicks(id)[0];
   const rig=visibleRig(id);
   b.classList.toggle('hasBone',!browsing&&!!rig);
   b.classList.toggle('chosen',!!pick);
   b.setAttribute('aria-pressed',String(actionMode?id===focusRow?.id:browsing?!!pick:id===selected?.id));
   const label=browsing?b.dataset.name+(pick?'　已標記':''):b.dataset.name+(rig?'　◆ '+rig.title+' '+rig.variant:'')+(pick?'　★ 已選 '+pick.title+(pick.cutOut?'　'+pick.cutIn.toFixed(2)+' – '+pick.cutOut.toFixed(2)+' s':''):'');
   b.title=label;b.setAttribute('aria-label',label);
  }
  for(const n of el('rows').querySelectorAll('.weaponRow,details')){
   const shown=n.querySelectorAll('button:not([hidden])');
   n.hidden=!shown.length;
   if(!n.hidden&&n.tagName==='DETAILS'){
    const count=n.querySelectorAll('button.chosen:not([hidden])').length;
    const rigs=n.querySelectorAll('button.hasBone:not([hidden])').length;
    n.firstElementChild.dataset.total='★ '+count+' ◆ '+rigs+' / '+shown.length;
   }
  }
  el('empty').hidden=!!found.length;
 }
 function choose(row,preferred){
  buttons.get(selected?.id)?.setAttribute('aria-pressed','false');
  selected=row;
  buttons.get(row.id)?.setAttribute('aria-pressed','true');
  reveal();
  el('title').dataset.side=motionSide(row);
  el('title').textContent=row.name;
  el('title').title=row.id;
  el('group').textContent=row.weapon+'　/　'+row.kind;
  const rig=el('category').selectedIndex===1;
  const changes=classes[rig?'skeletons':'videos'][row.id]||{};
  const pick=rig?visibleRig(row.id):visiblePicks(row.id)[0];
  const filter=el('filter').value;
  const review=filter==='suggested'||filter==='partial'||filter==='batch';
  const source=filter==='batch'?suggestions(row.id,batchByAction):review?[...suggestions(row.id),...(filter==='partial'?suggestions(row.id,partialByAction):[])]:links(row);
  const choices=source.filter(item=>allowed(rig,item.key));
  if(!review)for(const [key,value] of Object.entries(changes)){
   if(!value||!fullBody(key))continue;
   const index=choices.findIndex(x=>x.key===key);
   if(index>=0)choices.splice(index,1);
   choices.unshift({key,title:value.title,game:library[key]?game(key):'YouTube',reason:'手動改配'});
  }
  for(const item of (rig?(pick?[pick]:[]):picks[row.id]||[]).slice().reverse()){
   if(!allowed(rig,item.key))continue;
   const i=choices.findIndex(x=>x.key===item.key);
   if(i>=0)choices.splice(i,1);
   choices.unshift({...item,game:library[item.key]?game(item.key):'YouTube',reason:'已選定'});
  }
  const keys=new Set(choices.map(x=>x.key));
  const others=Object.keys(library).filter(k=>allowed(rig,k)&&!keys.has(k)).sort((a,b)=>library[b][3]-library[a][3]);
  el('more').replaceChildren(option('','其他片段…'),...others.filter(k=>!detailTitle(k)&&!library[k][6]?.trial).map(k=>option(k,game(k)+' · '+library[k][0]+' · '+library[k][3]+'%')));
  const trials=document.createElement('optgroup');
  trials.label='非商用模型對照';
  for(const [key,entry] of Object.entries(library)){
   if(allowed(rig,key)&&entry[6]?.trial)trials.append(option(key,game(key)+' · '+entry[0]));
  }
  const detailed=document.createElement('optgroup');
  detailed.label='含手部或裝備標記';
  for(const k of Object.keys(library).filter(k=>allowed(rig,k)&&detailTitle(k))){
   detailed.append(option(k,detailTitle(k)+' · '+game(k)+' · '+library[k][0]));
  }
  el('more').firstChild.after(trials,detailed);
  function custom(key){
   return {key,title:library[key][0],game:game(key),reason:'自選片段'};
  }
  el('more').onchange=()=>{
   const k=el('more').value;
   if(k)load(choices.find(x=>x.key===k)||custom(k));
  };
  const saved=choices.find(x=>x.key===(preferred||pick?.key));
  el('cards').replaceChildren(...choices.map((item,i)=>{
   const card=document.createElement('label');
   const radio=document.createElement('input');
   radio.type='radio';radio.name='pose-source';radio.value=item.key;
   radio.onchange=()=>load(item);
   const tag=document.createElement('small'),title=document.createElement('strong'),desc=document.createElement('span');
   tag.textContent=String(i+1).padStart(2,'0')+'　'+item.game;
   title.textContent=item.title;
   if(library[item.key]?.[6]?.trial)tag.textContent+=' · 對照';
   else if(detailTitle(item.key))tag.textContent+=' · '+detailTitle(item.key);
   const info=library[item.key];
   desc.textContent=info?item.reason+' · '+info[3]+'% 可讀':item.reason;
   const stats=info?.[6]?.hits;
   const rating=stats?Math.round(100*stats[0]/stats[1]):info?.[3];
   if(stats)desc.textContent=item.reason+' · 攻擊 '+rating+'%';
   if(rating<50)desc.className='weak';
   card.append(radio,tag,title,desc);
   card.title=[item.title,item.reason,info?.[6]?.note].filter(Boolean).join(' · ');
   return card;
  }));
  load(saved||choices[0]);
  el('cards').scrollLeft=0;
  const checked=el('cards').querySelector('input:checked')?.parentElement;
  if(checked&&checked.offsetLeft+checked.offsetWidth>el('cards').clientWidth)el('cards').scrollLeft=checked.offsetLeft-el('cards').offsetLeft;
 }
 function variant(){
  const model=el('original').getAttribute('aria-pressed')==='true'?'scene':el('estimator').value||'A';
  return [model,spatial&&poseLayer?(poseLayer===lifted?'mb':method3):'2D',el('gear').value].join('/');
 }
 function sameBone(){
  const rig=bones[selected.id];
  return !!track&&rig?.key===active.key&&rig.variant===variant();
 }
 function mark(){
  for(const input of el('cards').querySelectorAll('input')){
   input.checked=input.value===active.key;
   input.parentElement.classList.toggle('hasBone',input.value===bones[selected.id]?.key);
   input.parentElement.classList.toggle('chosen',!!picked(selected.id,input.value));
  }
  el('star').setAttribute('aria-pressed',String(!!picked(selected.id,active.key)));
  el('star').disabled=!allowed(false,active.key);
  el('bone').disabled=!track||!allowed(true,active.key);
  el('remap').disabled=!active.key;
  el('bone').setAttribute('aria-pressed',String(sameBone()));
  const rig=visibleRig(selected.id),count=visiblePicks(selected.id).length;
  el('picked').textContent='★ '+(count?('影片 '+count+' 部'):'未選影片')+'　◆ '+(rig?rig.title+' '+rig.variant:'未選骨架');
 }
 function valid(points){return points.filter(p=>p[2]>=.45).length>=8}
 function nearest(ms){
  let a=0,b=track.frames.length-1;
  while(a<b){
   const i=(a+b)>>1;
   if((track.frames[i][0]+track.frames[i+1][0])/2<ms)a=i+1;else b=i;
  }
  return a;
 }
 function drawReference(ctx,i,w,h){
  const marks=track.comparison?.marks[i];
  if(!marks||!el('marks').checked)return;
  ctx.save();
  for(const [x,y] of marks.flat()){
   ctx.beginPath();
   ctx.arc(x*w/400,y*h/225,12*w/400,0,2*Math.PI);
   ctx.strokeStyle='#ffe486';ctx.lineWidth=w/530;ctx.setLineDash([w/120,w/190]);ctx.stroke();
   ctx.beginPath();ctx.arc(x*w/400,y*h/225,w/260,0,2*Math.PI);
   ctx.fillStyle='#fff7b2';ctx.fill();
  }
  ctx.restore();
 }
 function rangeCounts(){
  for(const [code,layer] of Object.entries(comparisonLayers)){
   const segment=layer.frames.filter(([ms])=>ms>=cutIn*1000&&ms<(cutOut||video.duration)*1000);
   const hits=segment.filter(([,p])=>valid(p)).length;
   const label=hits+'/'+segment.length;
   el('quick').querySelector('[data-method="'+code+'"] small').textContent=label;
   const cell=el('numbers').querySelector('[data-cut="'+code+'"]');
   if(cell)cell.textContent=label;
  }
 }
 function makeComparison(data,baseline){
  const comparison=data.comparison;
  const layers=data.trial?{A:baseline,B:data.trial,...comparison?.layers}:{};
  const labels=comparison?.labels||{A:'原版',B:'RTMW'};
  const stats=comparison?.stats;
  el('quick').replaceChildren();
  el('numbers').replaceChildren();
  el('estimator').replaceChildren();
  el('stats').hidden=!stats;
  el('compare').hidden=true;
  el('stats').open=false;
  el('marks').checked=false;
  const marked=Object.keys(comparison?.marks||{}).map(Number);
  el('markTools').hidden=!marked.length;
  el('marks').onchange=()=>draw(video.currentTime);
  const jump=indices=>{
   if(!indices.length)return;
   video.pause();
   const i=indices.find(i=>data.frames[i][0]>video.currentTime*1000+15)??indices[0];
   video.currentTime=data.frames[i][0]/1000;
   draw(video.currentTime);
  };
  el('nextMark').onclick=()=>{el('marks').checked=true;jump(marked)};
  el('jump').onclick=()=>jump(stats[el('estimator').value].inspect);
  el('flow').onclick=()=>jump(Object.keys(layers.F.repairs).map(Number));
  for(const [code,layer] of Object.entries(layers)){
   const label=code+'　'+labels[code];
   el('estimator').append(option(code,label));
   const pick=document.createElement('button');
   pick.type='button';pick.dataset.method=code;
   pick.title=label+' · 圈選區間可讀格數 / 總格數';
   pick.setAttribute('aria-label',label);
   pick.append(code,document.createElement('small'));
   pick.onclick=()=>{
    el('estimator').value=code;el('estimator').onchange();
   };
   el('quick').append(pick);
   if(!stats)continue;
   const s=stats[code],row=el('numbers').insertRow();
   row.dataset.method=code;
   const format=([n,d])=>d?n+'/'+d:'—';
   const first=row.insertCell();
   const chooseModel=document.createElement('button');
   chooseModel.type='button';chooseModel.textContent=label;chooseModel.onclick=pick.onclick;
   first.append(chooseModel);
   row.insertCell().dataset.cut=code;
   for(const value of [format(s.whole),format(s.marks),format(s.grip),s.hands,format(s.jumps)])
    row.insertCell().textContent=value;
  }
  comparisonLayers=layers;
 }
 function showComparison(data,raw){
  const code=el('estimator').value;
  const stats=data.comparison?.stats?.[code];
  for(const node of el('models').querySelectorAll('[data-method]')){
   const active=!raw&&node.dataset.method===code;
   if(node.tagName==='BUTTON')node.setAttribute('aria-pressed',String(active));
   else node.classList.toggle('active',active);
  }
  el('jump').hidden=raw||!stats?.inspect.length;
  if(stats)el('jump').textContent='跳動 '+stats.inspect.length+' 格 ›';
  const extra=data.comparison?.layers.F?.repairs;
  el('flow').hidden=!extra||code!=='F'||!Object.keys(extra).length;
  if(extra)el('flow').textContent='光流補點 '+Object.keys(extra).length+' 格 ›';
 }
 // Camera coordinates in the inference cache are right, down, away.
 // The viewer uses right, up, toward the viewer and keeps the pelvis fixed.
 let spatial=true,orbit,poseLayer,poseIndex=0;
 function createOrbit(){
  const T=THREE,scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.01,50);
  const renderer=new T.WebGLRenderer({canvas:el('space'),antialias:true,alpha:true});
  const group=new T.Group();
  scene.add(group,new T.HemisphereLight(0xffffff,0x8aa7be,.85));
  const light=new T.DirectionalLight(0xfff7eb,.88);
  light.position.set(-2,4,3);scene.add(light);
  const grid=new T.GridHelper(3.6,24,0x447288,0x254859);
  grid.position.y=-.54;grid.material.transparent=true;grid.material.opacity=.58;scene.add(grid);
  const ball=new T.SphereGeometry(1,20,14),rod=new T.CylinderGeometry(.68,1,1,12);
  const materials=[0xe1edf6,0xffa760,0x41d9bb].map(color=>new T.MeshPhongMaterial({color,shininess:32}));
  const parent=[0,0,1,2,0,4,5,0,7,8,9,8,11,12,8,14,15];
  const side=[0,1,1,1,2,2,2,0,0,0,0,2,2,2,1,1,1];
  const joints=[],bones=[],up=new T.Vector3(0,1,0),direction=new T.Vector3();
  const weak=new T.MeshPhongMaterial({color:0x8596a5});
  for(let i=0;i<17;i++){
   const joint=new T.Mesh(ball,materials[side[i]]);
   joint.scale.setScalar(i===10 ? .052 : i===0 ? .024 : .018);
   joints.push(joint);group.add(joint);
   const bone=new T.Mesh(rod,materials[side[i]]);
   bones.push(bone);if(i)group.add(bone);
  }
  let focus=null;
  const fingers=new Map();
  for(const wrist of [13,16]){
   const palm=new T.Group();
   const material=new T.MeshPhongMaterial({color:wrist===13?0x84f8d8:0xffca93});
   for(let i=1;i<=20;i++)palm.add(new T.Mesh(rod,material));
   palm.visible=false;group.add(palm);fingers.set(wrist,palm);
  }
  // Only image-plane axes are measured. Anchor them at wrist depth, never infer a swing through occlusion.
  const axes=[];
  function attachments(sample){
   for(const mesh of axes)mesh.visible=false;
   const hands=extras.hands?[...(sample[3]||[])]:[];
   const part=track.details?.[poseIndex];
   if(!part||track.frames[poseIndex][1].length<9)return hands;
   const points=track.frames[poseIndex][1],aspect=video.videoWidth/video.videoHeight;
   const length=([x,y],[u,v])=>Math.hypot((x-u)*aspect,y-v);
   const scales=[];
   for(const [a,b,c,d] of [[1,7,11,4],[2,8,14,1],[1,2,11,14]]){
    if(points[a][2]<.45||points[b][2]<.45)continue;
    const dist=length(points[a],points[b]);
    if(dist>.04)scales.push(joints[c].position.distanceTo(joints[d].position)/dist);
   }
   if(!scales.length)return hands;
   const scale=scales.sort((a,b)=>a-b)[Math.floor(scales.length/2)];
   const relative=([x,y],[u,v])=>[(x-u)*aspect*scale,(y-v)*scale,0];
   if(extras.hands)for(const [w,hand] of part.fingers||[]){
    const wrist=w===5?13:16;
    if(!hands.some(([j])=>j===wrist))hands.push([wrist,hand.flatMap(p=>relative(p,hand[0]))]);
   }
   if(!extras.weapons)return hands;
   let count=0;
   function axis([a,b],shield){
    const grip=shield?[(a[0]+b[0])/2,(a[1]+b[1])/2]:a;
    const wrist=[5,6].filter(w=>points[w][2]>=.45).sort((i,j)=>length(points[i],grip)-length(points[j],grip))[0];
    if(!wrist||length(points[wrist],grip)*scale>.32)return;
    if(!axes[count]){
     axes[count]=new T.Mesh(rod,new T.MeshBasicMaterial());
     group.add(axes[count]);
    }
    const mesh=axes[count++],delta=relative(b,a);
    mesh.visible=true;mesh.material.color.setHex(shield?0x90b3ff:part.estimatedAxis?0xffad68:0xffd86a);
    direction.set(delta[0],-delta[1],0);
    mesh.position.copy(joints[wrist===5?13:16].position).addScaledVector(direction,shield?0:.5);
    mesh.scale.set(.014,direction.length(),.014);
    mesh.quaternion.setFromUnitVectors(up,direction.normalize());
   }
   for(const blade of part.blades||[])axis(blade,false);
   if(part.shield)axis(part.shield,true);
   return hands;
  }
  function handGeometry(hands){
   for(const palm of fingers.values())palm.visible=false;
   for(const [wrist,coords] of hands){
    const palm=fingers.get(wrist);
    palm.visible=true;palm.position.copy(joints[wrist].position);
    const points=Array.from({length:21},(_,i)=>new T.Vector3(coords[i*3],-coords[i*3+1],-coords[i*3+2]));
    palm.children.forEach((mesh,i)=>{
     const a=points[i%4===0?0:i],b=points[i+1];
     direction.subVectors(b,a);
     mesh.position.lerpVectors(a,b,.5);
     mesh.scale.set(.003,direction.length(),.003);
     mesh.quaternion.setFromUnitVectors(up,direction.normalize());
    });
   }
  }
  function inspectHand(wrist){
   focus=wrist;magnify=6;render();
  }
  function centre(){
   if(focus){focus=null;magnify=1;render()}
  }
  let yaw=0,pitch=0,magnify=1;
  const presets={film:[0,0],angle:[-38,16],left:[-90,0],right:[90,0],back:[180,0],top:[0,90],bottom:[0,-90]};
  const box=el('right');
  let travelLayer,travelRadius=.62;
  const travelCentre=new T.Vector3();
  function render(){
   if(!spatial||!poseLayer||el('pair').hidden)return;
   const w=box.clientWidth,h=box.clientHeight;
   if(!w||!h)return;
   const scale=Math.min(2,window.devicePixelRatio||1.5);
   if(el('space').width!==Math.floor(w*scale)||el('space').height!==Math.floor(h*scale))
    renderer.setSize(Math.floor(w*scale),Math.floor(h*scale),false);
   const travel=poseLayer===track?.directPose?.layers.gvworld;
   if(travel&&travelLayer!==poseLayer){
    const bounds=new T.Box3();
    for(const p of poseLayer)if(p){
     const v=p[2];
     bounds.expandByPoint(new T.Vector3(v[0],-v[1],-v[2]));
    }
    bounds.getCenter(travelCentre);
    travelRadius=.7+bounds.getSize(new T.Vector3()).length()/2;
    travelLayer=poseLayer;
   }
   const size=(travel?travelRadius:.62)/Math.min(1,w/h)/magnify;
   cam.left=-size*w/h;cam.right=-cam.left;cam.top=size;cam.bottom=-size;
   cam.updateProjectionMatrix();
   const a=yaw*Math.PI/180,b=pitch*Math.PI/180;
   cam.position.set(4*Math.sin(a)*Math.cos(b),4*Math.sin(b),4*Math.cos(a)*Math.cos(b));
   cam.up.set(-Math.sin(a)*Math.sin(b),Math.cos(b),-Math.cos(a)*Math.sin(b));
   const pivot=focus?joints[focus].position:group.position;
   const target=travel?travelCentre:pivot;
   if(travel)cam.position.multiplyScalar(1+travelRadius/4);
   cam.position.add(target);cam.lookAt(target);
   renderer.render(scene,cam);
   el('angles').textContent=Math.round(yaw)+'° / '+Math.round(pitch)+'°　'+magnify.toFixed(1)+'×';
   const axis=el('axis').getContext('2d');
   axis.clearRect(0,0,144,144);
   axis.lineWidth=4;axis.lineCap='round';axis.font='bold 21px sans-serif';axis.textAlign='center';
   for(const [x,y,z,label,color] of [[1,0,0,'X','#ff9c78'],[0,1,0,'Y','#6ce8b9'],[0,0,1,'Z','#93bfff']]){
    const p=new T.Vector3(x,y,z).applyQuaternion(cam.quaternion.clone().invert());
    if(Math.hypot(p.x,p.y)<.12)continue;
    axis.strokeStyle=axis.fillStyle=color;axis.beginPath();axis.moveTo(72,72);
    axis.lineTo(72+p.x*43,72-p.y*43);axis.stroke();axis.fillText(label,72+p.x*59,79-p.y*59);
   }
  }
  function setPose(sample){
   if(focus&&(!extras.hands||!sample?.[3]?.some(([j])=>j===focus))){focus=null;magnify=1}
   group.visible=!!sample;
   el('gap').hidden=!!sample;
   if(!sample){
    el('strength').textContent='';
    el('findPose').hidden=!poseLayer.some(Boolean);
   }else{
    const [direct,mask,xyz]=sample;
    el('strength').textContent=direct?'17 關節 · 估算深度':'短暫失追 · 推估姿勢';
    el('strength').classList.toggle('weak',!direct);
    joints.forEach((joint,i)=>{
     joint.position.set(xyz[3*i],-xyz[3*i+1],-xyz[3*i+2]);
     joint.material=mask&(1<<i)?materials[side[i]]:weak;
     if(!i)return;
     const start=joints[parent[i]].position,end=joint.position,bone=bones[i];
     direction.subVectors(end,start);
     const r=(i===7||i===8) ? .024 : .014;
     bone.position.lerpVectors(start,end,.5);
     bone.scale.set(r,direction.length(),r);
     bone.quaternion.setFromUnitVectors(up,direction.normalize());
    });
    handGeometry(attachments(sample));
    if(extras.weapons&&track.details?.[poseIndex]?.estimatedAxis&&axes.some(m=>m.visible))
     el('strength').textContent+=' · 武器軸估算';
    if(extras.hands&&sample[3]?.length)el('strength').textContent='3D 五指推估 · '+sample[3].map(([j])=>j===13?'左手':'右手').join('、');
   }
   render();
  }
  function preset(id){
   focus=null;
   [yaw,pitch]=presets[id];magnify=1;el('camera').value=id;render();
  }
  function rotate(x,y){
   yaw=((yaw-x*.52+540)%360)-180;
   pitch=Math.max(-90,Math.min(90,pitch+y*.46));
   el('camera').value='free';render();
  }
  function zoomBy(d){
   magnify=Math.max(.55,Math.min(focus?9:4,magnify*Math.exp(-d*.0016)));render();
  }
  box.onkeydown=e=>{
   if(!spatial||e.target!==box)return;
   const delta={ArrowLeft:[15,0],ArrowRight:[-15,0],ArrowUp:[0,15],ArrowDown:[0,-15]}[e.key];
   if(delta)rotate(...delta);
   else if(e.key==='Home')preset('film');
   else if(['+','=','-'].includes(e.key))zoomBy(e.key==='-'?100:-100);
   else return;
   e.preventDefault();e.stopPropagation();
  };
  new ResizeObserver(render).observe(box);
  return {render,setPose,preset,rotate,zoomBy,inspectHand,centre};
 }
 function updateExtras(){
  const parts=Object.values(track?.details||{});
  for(const [name,label,available] of [
   ['weapons','附上武器與盾牌',parts.some(p=>p.blades?.length||p.shield)],
   ['hands','附上五指',parts.some(p=>p.fingers?.length)||(spatial&&poseLayer?.some(p=>p?.[3]?.length))]
  ]){
   const button=el(name);
   button.disabled=!available;
   button.title=label+(name==='weapons'&&parts.some(p=>p.estimatedAxis)?' · 自動估計軸線可能誤追背景':'')+(available?' · 僅顯示有資料的畫格，2D 標記以手腕深度投影':' · 目前模型無標記資料');
   button.setAttribute('aria-pressed',String(!!available&&extras[name]));
  }
 }
 function showSpace(){
  updateExtras();
  const show=spatial&&!!poseLayer;
  el('spaceMode').disabled=!poseLayer;
  el('spaceMode').setAttribute('aria-pressed',String(show));
  el('flatMode').setAttribute('aria-pressed',String(!show));
  el('flat').hidden=show;
  el('camera').hidden=el('spatialView').hidden=el('spatialHint').hidden=!show;
  el('right').classList.toggle('pl-grid',!show);
  el('right').tabIndex=show?0:-1;
  el('flatHint').hidden=show;
  el('spatialHint').textContent='右圖拖曳旋轉 · 滾輪縮放 · 雙擊重設　'+(poseLayer===track?.directPose?.layers.gvworld?'世界移動 · 單鏡頭推估':'骨盆定位 · 單鏡頭推估');
  el('right').title=show?'拖曳旋轉 · 滾輪縮放 · 雙擊重設。灰點代表該關節缺少定位。':'拖曳平移 · 滾輪縮放';
  if(show){
   if(!orbit){
    try{orbit=createOrbit()}
    catch(error){
     spatial=false;showSpace();if(active)mark();syncRange();el('notice').textContent='無法啟動 3D，請確認 WebGL 可用。';console.error(error);return;
    }
   }
   orbit.setPose(poseLayer[poseIndex]);
  }
 }
 const wheelKeys=['nio42','nio5','m59_6'];
 const gpuRevs={gvhmr:'07baa88d928103957f43689edb19abf5a8fba2f5',sam3d:'b5c765a0d89d789985e186d396315e7590887b94'};
 const gpuStorage=storage+'.wheel.gpu.v1';
 function checkGPU(record,key,data){
  const ensure=(v,m)=>{if(!v)throw Error('Colab 檔案不符 · '+m)};
  const vector=(v,n,max)=>Array.isArray(v)&&v.length===n&&v.every(x=>Number.isFinite(x)&&Math.abs(x)<max);
  ensure(record?.schema===1&&wheelKeys.includes(key)&&record.key===key&&record.sha256===data.sha256,'片源');
  const method=record.method;
  ensure(['sam3d','gvhmr'].includes(method)&&gpuRevs[method]===record.revision,'模型版本');
  ensure(Array.isArray(record.times)&&record.times.length===data.frames.length&&record.times.every((t,i)=>t===data.frames[i][0]),'時間軸');
  const ids=method==='gvhmr'?['gvhmr','gvworld']:['sam3d'];
  ensure(record.layers&&Object.keys(record.layers).length===ids.length,'圖層');
  for(const id of ids){
   const series=record.layers[id];
   ensure(Array.isArray(series)&&series.length===record.times.length,'取樣數');
   for(const row of series){
    if(row===null)continue;
    ensure(Array.isArray(row)&&[3,4].includes(row.length)&&row[0]===1&&row[1]===131071,'骨架格式');
    const xyz=row[2];
    ensure(vector(xyz,51,25)&&xyz.some((v,i)=>i%3===2&&Math.abs(v-xyz[2])>.0001),'XYZ');
    if(id!=='gvworld')ensure(xyz.slice(0,3).every(v=>v===0),'骨盆');
    if(row.length===4){
     ensure(id==='sam3d'&&Array.isArray(row[3])&&row[3].length<=2,'手部');
     for(const [j,hand] of row[3])ensure([13,16].includes(j)&&vector(hand,63,1)&&hand.slice(0,3).every(v=>v===0),'手指');
    }
   }
  }
  return record.layers;
 }
 function gpuRecords(){
  return JSON.parse(localStorage.getItem(gpuStorage)||'{}');
 }
 function attachGPU(data,key){
  if(!wheelKeys.includes(key)||!data.directPose)return;
  const records=gpuRecords();
  for(const method of Object.keys(gpuRevs)){
   const rec=records[key+'.'+method];
   if(rec)Object.assign(data.directPose.layers,checkGPU(rec,key,data));
  }
 }
 function bindGPU(){
  el('importGPU').onclick=()=>el('fileGPU').click();
  el('fileGPU').onchange=async()=>{
   const file=el('fileGPU').files[0];
   el('fileGPU').value='';
   if(!file)return;
   try{
    if(file.size>5000000)throw Error('檔案太大，請選取 WheelResults.json');
    const batch=JSON.parse(await file.text());
    if(batch.schema!==1||!Array.isArray(batch.results)||!batch.results.length||batch.results.length>6)throw Error('請選取 WheelResults.json');
    const pending={},sources=new Map();
    for(const rec of batch.results){
     if(!wheelKeys.includes(rec.key))throw Error('片源不在舞空輪斬測試組');
     if(!sources.has(rec.key))sources.set(rec.key,await (await fetch('/pairs/'+rec.key+'.json',{cache:'no-store'})).json());
     checkGPU(rec,rec.key,sources.get(rec.key));
     const id=rec.key+'.'+rec.method;
     if(pending[id])throw Error('重複的片源及方法');
     pending[id]=rec;
    }
    localStorage.setItem(gpuStorage,JSON.stringify({...gpuRecords(),...pending}));
    if(track&&active&&wheelKeys.includes(active.key)){
     attachGPU(track,active.key);
     const first=batch.results.find(r=>r.key===active.key);
     if(first)select3D(first.method);
    }
    report('已匯入 '+batch.results.length+' 組 Colab 結果，保存在此瀏覽器');
   }catch(error){report('匯入失敗 · '+error.message)}
  };
 }
 let method3='mb',lifted;
 function select3D(id){
  method3=id;
  spatial=true;
  orbit?.centre();
  poseLayer=id==='mb'?lifted:track.directPose.layers[id];
  showSpace();if(active)mark();syncRange();draw(video.currentTime);
 }
 function update3D(){
  const direct=track?.directPose;
  el('methods3').hidden=!direct;
  el('gpu').hidden=!direct||!wheelKeys.includes(active?.key);
  if(!direct||!lifted)return;
  const current=poseLayer===lifted?'mb':method3;
  for(const button of root.querySelectorAll('[data-solver]')){
   const id=button.dataset.solver;
   const series=id==='mb'?lifted:direct.layers[id];
   button.disabled=!series;
   if(!series){
    button.setAttribute('aria-pressed','false');
    button.querySelector('small').textContent='待匯入';
    button.title='尚無此影片的 Colab 推估結果';
    continue;
   }
   const selected=series.filter((p,i)=>track.frames[i][0]>=cutIn*1000&&track.frames[i][0]<(cutOut||video.duration)*1000);
   const count=selected.filter(Boolean).length;
   const gaps=selected.filter(p=>p&&!p[0]).length;
   button.querySelector('small').textContent=count+'/'+selected.length;
   button.setAttribute('aria-pressed',String(spatial&&current===id));
   if(id==='mb')button.querySelector('span').textContent='MotionBERT · '+(el('original').getAttribute('aria-pressed')==='true'?'全景':el('estimator').value);
   button.title='圈選內有 3D 姿勢的格數，含 '+gaps+' 格補估。'+(id==='mb'?'使用上方 2D 偵測。':'直接讀取畫面，與上方 2D 偵測無關。');
  }
  const handMethod=current==='sam3d'?'sam3d':'rtm';
  const fingers=direct.layers[handMethod].map((p,i)=>p?.[3]?.length?i:-1).filter(i=>i>=0);
  el('hand3').hidden=!fingers.length;
  el('hand3').title='跳到下一個 '+(handMethod==='sam3d'?'SAM 3D Body':'RTMW3D-X')+' 手部推估畫格';
  el('hand3').textContent='全片 3D 五指 '+fingers.length+' 格 ›';
  el('hand3').onclick=()=>{
   extras.hands=true;
   video.pause();
   select3D(handMethod);
   const i=fingers.find(i=>i>poseIndex)??fingers[0];
   video.currentTime=track.frames[i][0]/1000;
   draw(video.currentTime);orbit?.inspectHand(poseLayer[i][3][0][0]);
  };
 }
 function bindSpace(){
  for(const b of root.querySelectorAll('[data-solver]'))b.onclick=()=>select3D(b.dataset.solver);
  el('camera').onchange=()=>orbit?.preset(el('camera').value);
  el('spaceMode').onclick=()=>{spatial=true;showSpace();if(active)mark();syncRange()};
  el('flatMode').onclick=()=>{spatial=false;showSpace();if(active)mark();syncRange()};
  el('findPose').onclick=()=>{
   const eligible=poseLayer.map((v,i)=>v?i:-1).filter(i=>i>=0);
   const i=eligible.find(j=>j>poseIndex)??eligible[0];
   if(i===undefined)return;
   video.pause();video.currentTime=track.frames[i][0]/1000;draw(video.currentTime);
  };
 }
 function draw(t){
  if(!track)return;
  const i=nearest(t*1000),[,points]=track.frames[i];
  el('seek').value=t;
  el('time').textContent=t.toFixed(2)+' / '+video.duration.toFixed(2)+' s';
  const n=points.filter(p=>p[2]>=.45).length;
  el('joints').textContent=n?(n+' 個關節'+(n<8?' · 不完整':'')):'未追蹤到角色';
  el('joints').classList.toggle('weak',n<8);
  const canvas=el('skeleton'),ctx=canvas.getContext('2d');
  const w=canvas.width,h=canvas.height;
  ctx.clearRect(0,0,w,h);
  const ps=points.map(([x,y,v])=>v>=.45?[x*w,y*h]:null);
  const unit=w/580;
  function line(a,b,color){
   if(!a||!b)return;
   ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.lineCap='round';
   ctx.strokeStyle='#06131f';ctx.lineWidth=5*unit;ctx.stroke();
   ctx.strokeStyle=color;ctx.lineWidth=2.6*unit;ctx.stroke();
  }
  for(const [a,b] of [[1,2],[7,8],[1,7],[2,8],[1,3],[3,5],[2,4],[4,6],[7,9],[9,11],[8,10],[10,12],[11,13],[12,14]])
   line(ps[a],ps[b],a%2!==b%2?'#f8fbff':a%2?'#56e6c4':'#ffb274');
  if(ps[1]&&ps[2])line(ps[0],ps[1].map((v,j)=>(v+ps[2][j])/2),'#f8fbff');
  ps.forEach((p,i)=>{
   if(!p)return;
   ctx.beginPath();ctx.arc(...p,(i===0?5:2.8)*unit,0,Math.PI*2);
   ctx.fillStyle=i===0?'white':i%2?'#56e6c4':'#ffb274';ctx.fill();
   ctx.strokeStyle='#0a1823';ctx.lineWidth=unit;ctx.stroke();
  });
  const extra=track.details?.[i],pixel=([x,y])=>[x*w,y*h];
  if(extra){
   if(extras.weapons)for(const axis of extra.blades||[])line(...axis.map(pixel),extra.estimatedAxis?'#ffad68':'#ffd86a');
   if(extras.weapons&&extra.shield){
    const [a,b]=extra.shield.map(pixel);
    line(a,b,'#90b3ff');
    for(const [x,y] of [a,b])line([x-4*unit,y],[x+4*unit,y],'#90b3ff');
   }
   if(extras.hands)for(const [,hand] of extra.fingers||[]){
    const vertices=hand.map(pixel);
    for(let j=1;j<=20;j++){
     const a=vertices[j%4===1?0:j-1],b=vertices[j];
     ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.strokeStyle='#ff94e6';ctx.lineWidth=1.5;ctx.stroke();
    }
   }
  }
  drawReference(ctx,i,w,h);
  if(track.comparison?.layers.F&&el('estimator').value==='F'){
   for(const j of track.comparison.layers.F.repairs[i]||[]){
    if(!ps[j])continue;
    ctx.beginPath();ctx.arc(...ps[j],6*unit,0,2*Math.PI);
    ctx.strokeStyle='#cf99ff';ctx.lineWidth=1.6*unit;ctx.stroke();
   }
  }
  const over=el('overlay').getContext('2d');
  over.clearRect(0,0,w,h);
  if(!el('overlay').hidden)over.drawImage(canvas,0,0);
  poseIndex=i;
  if(spatial&&poseLayer)orbit?.setPose(poseLayer[i]);
 }
 function view(){
  const box=el('film').getBoundingClientRect();
  dx=Math.max(-box.width*(zoom-1)/2,Math.min(box.width*(zoom-1)/2,dx));
  dy=Math.max(-box.height*(zoom-1)/2,Math.min(box.height*(zoom-1)/2,dy));
  for(const layer of root.querySelectorAll('.pl-surface'))layer.style.transform='translate('+dx+'px,'+dy+'px) scale('+zoom+')';
  el('zoom').textContent=zoom.toFixed(1)+'×';
 }
 function reset(){zoom=1;dx=dy=0;view()}
 function playing(){
  el('play').innerHTML=icon(video.paused?'play':'pause');
  if(callback)video.cancelVideoFrameCallback(callback);
  if(!video.paused){
   const frame=(_,meta)=>{
    if(track&&(cutOut||cutIn)&&((meta.mediaTime>=(cutOut||video.duration)-.025)||(video.loop&&meta.mediaTime<cutIn-.075))){
     if(video.loop)video.currentTime=cutIn;
     else video.pause();
    }
    draw(meta.mediaTime);
    if(!video.paused)callback=video.requestVideoFrameCallback(frame);
   };
   callback=video.requestVideoFrameCallback(frame);
  }
 }
 function disable(state){
  for(const name of ['segments','in','out','default','begin','end','clear','play','back','next','seek','speed','loop','layers','reset'])el(name).disabled=state;
 }
 function intervalKey(){return selected.id+'/'+active.key}
 function suggest(data,meta){
  const id=selected.id,d=video.duration;
  const choices=[];
  function add(title,start,end){
   const a=Math.max(0,start),b=Math.min(d,end);
   if(b-a<.1)return;
   if(!choices.some(x=>Math.abs(x.a-a)<.045&&Math.abs(x.b-b)<.045))
    choices.push({title,a,b});
  }
  // Reviewed landmarks refer to the source movie. Only split phase-specific takes.
  if((meta?.reviewAction||meta?.partialAction)===id)add('核對片段',...meta.reviewRange);
  if(meta?.window){
   const [a,b]=meta.window;
   if(id.includes('dual_flurry')){
    if(id.endsWith('_start'))add('起跳',a-.32,a+.16);
    if(id.endsWith('_loop'))add('空中迴旋',a,b);
    if(id.endsWith('_finish'))add('落地收招',b-.23,b+.55);
    if(!/_(start|loop|finish)$/.test(id))add('完整動作',a-.32,b+.55);
   }
   add('攻擊標記',a,b);
  }
  const reviewed={
   e28:[['舉盾防禦',.08,1.52],['持盾待機',1.58,2.97],['再次舉盾',3.02,4.77]],
   nio38:[['第一斬',.64,1.92],['第二斬',1.88,2.92],['第三斬',2.9,4.46],['三連斬',.65,4.72]],
   nio17:[['起手揮槍',.47,1.87],['第二段橫掃',2.05,3.14],['末段突刺',3.32,4.41],['三段連擊',.48,4.5]],
   e8:[['起手斬',2.07,3.22],['接續橫斬',3.17,4.51],['落刀收勢',4.51,5.97],['連續斬擊',2.07,5.96]],
   m58_13:[['貼身斬擊',.04,1.27],['迴身斬',1.3,2.4],['追擊',2.51,3.79],['連續斬擊',.04,4.42]],
   m58_10:[['起手攻擊',.06,.97],['旋斬',.96,2.03],['後段連擊',2.05,3.82],['連續斬擊',.06,3.95]],
   e29:[['盾擊起手',.12,1.22],['向前盾擊',1.44,2.43],['盾擊收招',2.43,3.36]],
  }[active.key];
  if(reviewed){
   const best=active.key==='e28'?(/idle|watch/.test(id)?1:/block|parry/.test(id)?2:0)
    :active.key==='e29'?(/guard/.test(id)?0:/hit_/.test(id)?2:1)
    :/start|^chr_adv_/.test(id)?0:/finish|hit_|front/.test(id)?2:/sweep|spin/.test(id)?1:3;
   add(...reviewed[best]);
   reviewed.forEach(r=>add(...r));
  }
  const peaks=data.motionWindows||[];
  let best=peaks.reduce((a,b)=>!a||b[3]>a[3]?b:a,null);
  if(best){
   if(/_start$|^chr_adv_|_draw$/.test(id))best=peaks[0];
   if(/_finish$|_release$|^chr_hit_/.test(id))best=peaks.at(-1);
   const [start,end,peak]=best;
   if(!choices.length){
    if(/_start$|_draw$/.test(id))add('起手估算',start-.18,peak+.08);
    else if(/_finish$|^chr_hit_/.test(id))add('後段估算',peak-.12,end+.18);
    else if(/_loop$/.test(id))add('連續段估算',peaks[0][0],peaks.at(-1)[1]);
    else if(/_guard$|_watch$|_idle$/.test(id)&&start>.4)add('準備段估算',0,start+.15);
    else add('動作估算',start,end);
   }
   peaks.forEach(([a,b],i)=>add('自動估算 '+(i+1),a,b));
  }
  add('全段',0,d);
  return choices;
 }
 function syncRange(){
  const end=cutOut||video.duration;
  el('range').textContent=cutIn.toFixed(2)+' – '+end.toFixed(2)+' s';
  for(const [name,t] of [['in',cutIn],['out',end]]){
   el(name).max=video.duration;
   el(name).value=t;
   el(name).setAttribute('aria-valuetext',t.toFixed(2)+' 秒');
  }
  el('segments').value=String(segments.findIndex(x=>Math.abs(x.a-cutIn)<.005&&Math.abs(x.b-end)<.005));
  rangeCounts();update3D();
  const frames=track.frames;
  const span=frames.filter(([ms])=>ms>=cutIn*1000&&ms<end*1000);
  const good=span.filter(([,p])=>valid(p)).length;
  const space=spatial&&poseLayer;
  const selected3D=space?poseLayer.filter((p,i)=>p&&frames[i][0]>=cutIn*1000&&frames[i][0]<end*1000):[];
  const direct=selected3D.filter(p=>p[0]).length;
  const gaps=selected3D.length-direct;
  el('span').textContent=space?'3D 圈選 '+direct+' / '+span.length+' 格'+(gaps?' ＋ '+gaps+' 格補估':''):'2D 圈選 '+good+' / '+span.length+' 格可讀';
  el('span').title=space?'綠色為有足夠 2D 關節的推估，紫色為短暫失追時補估，橙色為缺失。所有深度均由模型估計。':'至少 8 個可見關節';
  el('seek').title=el('span').title;
  el('span').classList.toggle('weak',(space?direct:good)*2<span.length);
  timeline();
 }
 function remember(){
  if(browsing&&!focusedClip())return;
  cuts[intervalKey()]=[cutIn,cutOut];
  try{localStorage.setItem(storage+'.ranges',JSON.stringify(cuts))}catch{report('本機空間不足，區間暫存於本頁')}
  if((browsing||!el('category').selectedIndex)&&!!picked(selected.id,active.key)){
   Object.assign(picked(selected.id,active.key),{cutIn,cutOut,time:cutIn});save();list();
  }
 }
 function setCut(a,b,persist=true){
  const end=b||video.duration;
  if(end-a<.09999){report('區間至少需要 0.1 秒');return}
  cutIn=a;cutOut=b;syncRange();
  if(persist){
   remember();
   if(!video.paused&&(video.currentTime<cutIn||video.currentTime>=(cutOut||video.duration)))video.currentTime=cutIn;
  }
 }
 function initRange(data,meta){
  segments=suggest(data,meta);
  defaults=segments[0];
  el('segments').replaceChildren(option('-1','自訂範圍'),...segments.map((x,i)=>option(i,x.title+'　'+x.a.toFixed(2)+' – '+x.b.toFixed(2))));
  el('segments').firstChild.disabled=true;
  const saved=browsing?focusedClip():el('category').selectedIndex?bones[selected.id]:picked(selected.id,active.key);
  const range=saved?.key===active.key?[saved.cutIn||0,saved.cutOut||0]:cuts[intervalKey()];
  if(range&&range[0]>=0&&range[1]<=video.duration&&(range[1]||video.duration)-range[0]>=.09999)setCut(...range,false);
  else if(browsing)setCut(0,0,false);
  else setCut(defaults.a,defaults.b,false);
  const cue=Number(active.key.match(/&t=(\d+)s$/)?.[1]||0);
  video.currentTime=!cutIn&&!cutOut&&cue<video.duration?cue:cutIn;
  draw(video.currentTime);
 }
 function timeline(){
  const c=el('track'),ctx=c.getContext('2d');
  ctx.clearRect(0,0,c.width,c.height);
  track.frames.forEach(([ms,p],i)=>{
   ctx.fillStyle=spatial&&poseLayer?(poseLayer[i]?(poseLayer[i][0]?'#5cc6ae':'#bf89ee'):'#9d6244'):(valid(p)?'#5cc6ae':'#9d6244');
   const end=track.frames[i+1]?.[0]??video.duration*1000;
   ctx.fillRect(ms/video.duration,0,Math.ceil((end-ms)/video.duration),c.height);
  });
  ctx.fillStyle='#071421bf';
  ctx.fillRect(0,0,cutIn*1000/video.duration,c.height);
  if(cutOut)ctx.fillRect(cutOut*1000/video.duration,0,c.width,c.height);
  ctx.fillStyle='#ffda94';
  for(const t of [cutIn,cutOut])if(t)ctx.fillRect(t*1000/video.duration,0,3,c.height);
 }
 async function load(item){
  const token=++epoch;
  item??={key:'',title:'目前沒有候選，請從片庫選擇'};
  el('source').hidden=!item.key;
  el('more').value=item.reason==='自選片段'?el('more').value:'';
  el('gpu').hidden=true;poseLayer=lifted=null;el('methods3').hidden=true;orbit?.centre();
  if(item.reason!=='自選片段')el('more').value='';
  active=item;track=null;mark();reset();cutIn=0;cutOut=0;el('range').textContent='全段';
  video.pause();video.removeAttribute('src');video.load();
  if(movieURL){URL.revokeObjectURL(movieURL);movieURL=null}
  disable(true);
  el('review').hidden=true;el('original').hidden=true;el('original').setAttribute('aria-pressed','false');
  comparisonLayers={};
  el('models').hidden=true;el('compare').hidden=true;el('stats').open=false;
  el('detail').replaceChildren();el('segments').replaceChildren();el('span').textContent='';
  el('quality').textContent='';el('joints').textContent='';el('time').textContent='—';
  el('track').getContext('2d').clearRect(0,0,1000,8);el('seek').value=0;
  el('source').href=sourceURL(item.key);
  const info=library[item.key]?.[6];
  el('sourceName').textContent=item.game+'　/　'+item.title+(info?.partialAction?' · 僅局部參考　'+info.note:'');
  const message=el('message');
  message.hidden=false;el('pair').hidden=true;
  if(!item.key){message.textContent=item.title;return}
  if(item.key.startsWith('@')&&!localYouTube[item.key]){
   message.textContent='外部參考，尚無骨架。';
   const a=document.createElement('a');a.href=sourceURL(item.key);a.target='_blank';a.rel='noopener';a.textContent='在 YouTube 檢視 ↗';
   message.append(a);return;
  }
  message.textContent='正在讀取影片與關節…';
  try{
   const base='/pairs/'+(localYouTube[item.key]?.key||item.key);
   const response=await fetch(base+'.json');
   if(!response.ok)throw Error('此片段尚未完成擷取，可先檢視其他候選。');
   const data=await response.json();
   if(token!==epoch)return;
   // A complete local Blob permits frame seeking even on the original non-range room server.
   const media=await fetch(base+'.mp4');
   if(!media.ok)throw Error('影片讀取失敗');
   const blob=await media.blob();
   if(token!==epoch)return;
   movieURL=URL.createObjectURL(blob);
   video.src=movieURL;
   await new Promise((ok,fail)=>{
    video.onloadeddata=ok;video.onerror=()=>fail(Error('影片無法解碼，請改看其他候選。'));
   });
   if(token!==epoch)return;
   if(Math.abs(video.duration-data.duration)>.4)throw Error('影片與骨架長度不符，已停止比對。');
   const aspect=video.videoWidth/video.videoHeight;
   for(const canvas of [el('skeleton'),el('overlay')]){
    canvas.width=1440;canvas.height=Math.round(1440/aspect);
   }
   el('pair').style.setProperty('--ratio',aspect);
   try{attachGPU(data,item.key)}catch(error){report('請重新匯入 Colab 檔案 · '+error.message)}
   track=data;message.hidden=true;el('pair').hidden=false;
   el('pair').classList.toggle('portrait',aspect<1);
   const meta=library[item.key]?.[6];
   el('pair').classList.toggle('partialOnly',!!meta?.partialAction);
   const repair=data.focusRepair;
   if(repair?.frames){
    data.frames=repair.frames;
    data.pose3d.layers.A=repair.depth;
   }
   const baseline={frames:data.frames,valid:data.valid,details:data.details};
   const trial=data.trial;
   el('review').hidden=!meta?.note;
   el('note').textContent=meta?.note||'';
   el('phase').hidden=!meta?.window;
   el('original').hidden=!data.sceneFrames;
   el('models').hidden=!trial;
   el('gearLabel').hidden=!trial?.equipment;
   makeComparison(data,baseline);
   el('estimator').value=comparisonLayers[preferredModel]?preferredModel:'A';
   el('gear').value='manual';
   el('gear').options[0].textContent=item.key==='nio38'?'不顯示':'人工標記';
   el('original').onclick=()=>{
    method3='mb';
    const raw=el('original').getAttribute('aria-pressed')!=='true';
    el('original').setAttribute('aria-pressed',String(raw));
    if(raw)el('estimator').value='A';
    renderModel();
   };
   el('estimator').onchange=()=>{
    method3='mb';
    preferredModel=el('estimator').value;
    el('original').setAttribute('aria-pressed','false');
    renderModel();
   };
   el('gear').onchange=renderModel;
   el('seek').max=video.duration;video.playbackRate=Number(el('speed').value);
   function renderModel(){
    const raw=el('original').getAttribute('aria-pressed')==='true';
    const code=el('estimator').value;
    const body=comparisonLayers[code]||baseline;
    const alternative=body!==baseline;
    lifted=data.pose3d?.layers[raw?'scene':code||'A'];
    poseLayer=data.directPose?.layers[method3]||lifted;
    poseIndex=nearest(video.currentTime*1000);
    showSpace();
    mark();
    const useCT=trial?.equipment&&el('gear').value==='ct';
    el('note').textContent=raw?'舊版全畫面辨識可能誤追魔物，僅供比對。':alternative&&item.key.startsWith('m59_')?'高速翻轉且魔物遮擋，可能誤追。請開啟疊圖確認關節位置。':meta?.note||'';
    data.frames=raw?data.sceneFrames:body.frames;
    data.valid=data.frames.filter(([,p])=>valid(p)).length;
    data.details={};
    const gear=useCT?trial.equipment:baseline.details;
    for(const [i,part] of Object.entries(gear||{})){
     const {blades,shield}=part;
     if(blades||shield)data.details[i]={blades,shield};
    }
    for(const [i,part] of Object.entries(body.details||{})){
     if(part.fingers)(data.details[i]??={}).fingers=part.fingers;
    }
    // Retain selected model observations, then fill only missing wrists and axes.
    for(const [i,value] of Object.entries(repair?.details||{})){
     const existing=data.details[i]??={};
     if(value.blades&&!existing.blades)existing.blades=value.blades;
     if(value.fingers&&!existing.fingers)existing.fingers=value.fingers;
    }
    const automatic=data.autoDetailsV1||{};
    for(const i of new Set([...Object.keys(data.hands||{}),...Object.keys(automatic)])){
     const part=data.details[i]??={};
     const estimate=automatic[i];
     if(!part.blades?.length&&!part.shield&&estimate?.blades?.length){
      part.blades=estimate.blades;part.estimatedAxis=true;
     }
     const hands=[...(part.fingers||[])];
     for(const hand of [...(data.hands?.[i]||[]),...(estimate?.fingers||[])]){
      if(!hands.some(h=>h[0]===hand[0]))hands.push(hand);
     }
     if(hands.length)part.fingers=hands;
    }
    updateExtras();
    el('detail').replaceChildren();
    showComparison(data,raw);
    const pct=Math.round(data.valid/data.frames.length*100);
    el('quality').textContent=pct+'% 可讀　·　'+(data.jumps.length?data.jumps.length+' 處畫面突變':'未偵測到明顯突變');
    if(meta?.hits){
     const [from,to]=meta.window;
     const span=data.frames.filter(([ms])=>from*1000<=ms&&ms<to*1000);
     const hits=span.filter(([,p])=>valid(p)).length,total=span.length;
     el('quality').textContent='攻擊 '+hits+' / '+total+' 格可讀　·　全片 '+pct+'%';
     el('phase').title='循環攻擊區間 '+from+' – '+to+' 秒';
     el('phase').onclick=()=>{setCut(from,to,false);video.currentTime=from;video.loop=true;el('loop').setAttribute('aria-pressed','true');video.play().catch(()=>{})};
    }
    el('quality').textContent='2D · '+el('quality').textContent;
    el('quality').classList.toggle('weak',pct<50);

    for(const [type,label,color] of [['blades','刀劍','#ffd86a'],['shield','盾牌','#90b3ff'],['fingers','五指','#ff94e6']]){
     const frames=Object.keys(data.details||{}).filter(i=>data.details[i][type]).map(Number);
     if(!frames.length)continue;
     const button=document.createElement('button');
     const inferred=type==='blades'&&frames.some(i=>data.details[i].estimatedAxis);
     button.textContent=(type==='blades'&&meta?.axisLabel?meta.axisLabel:type==='blades'&&item.key==='m68_8'?'弓軸':inferred?'武器軸線（含估算）':type==='fingers'&&(meta?.axisLabel||item.key==='e34')?'五指估算':label)+' '+frames.length+' 格';button.type='button';button.style.color=color;
     button.title=inferred?'手腕附近的線段估算，可能誤追；跳到下一個取樣':(type==='fingers'?(alternative?body.model+' 手部估計，握拳和遮擋時可能出錯':'手部模型與短程光流估計，局部可見'):(useCT?'CoTracker3 追蹤人工指定端點，僅限非商用':'人工標記可見軸線'))+'，點擊跳到下一個有標記的取樣';
     button.onclick=()=>{
      video.pause();
      extras[type==='fingers'?'hands':'weapons']=true;updateExtras();
      if(spatial){el('overlay').hidden=false;el('layers').setAttribute('aria-pressed','true')}
      const index=frames.find(i=>data.frames[i][0]>video.currentTime*1000+15)??frames[0];
      video.currentTime=data.frames[index][0]/1000;
      if(type==='fingers'){
       const [x,y]=data.details[index].fingers[0][1][9];
       const box=el('film').getBoundingClientRect();
       zoom=5;dx=(.5-x)*zoom*box.width;dy=(.5-y)*zoom*box.height;view();
      }
     };
     el('detail').append(button);
    }

    syncRange();draw(video.currentTime);
   }
   disable(false);
   const saved=picked(selected.id,active.key);
   initRange(data,meta);
   renderModel();
   if(open&&(browsing||saved?.key!==item.key))video.play().catch(()=>{});
  }catch(err){if(token===epoch)message.textContent=err.message}
 }
 let actionMode=false,focusRow=null;
 function focusedClip(){return focusRow&&currentFilm&&picked(focusRow.id,currentFilm.key)}
 function writeClips(row,items){
  const next={...picks,[row.id]:items};
  try{localStorage.setItem(stateKey,JSON.stringify(snapshot(next)))}
  catch{alert('無法儲存，請確認瀏覽器空間');return}
  picks=next;
 }
 function highlight(){
  const clip=focusedClip();
  for(const [id,b] of buttons)b.classList.toggle('editing',browsing&&!!clip&&id===focusRow.id);
  el('tags').textContent=clip?focusRow.name:actionMode?'此動作尚無已標記的全身影片':'點動作標記或選取，長按取消';
  el('super').hidden=!clip;
  el('super').setAttribute('aria-pressed',String(!!clip?.super));
  el('tags').title=el('tags').textContent;
  el('bone').hidden=browsing&&!focusRow;
 }
 function syncClip(play=false){
  if(focusRow)selected=focusRow;
  highlight();mark();
  if(!track||currentFilm.key!==active.key)return;
  initRange(track,library[active.key]?.[6]);
  if(play)video.play().catch(()=>{});
 }
 function bindSettings(){
  const dialog=el('settings');
  el('tags').hidden=true;
  el('top').prepend(root.querySelector('.pl-heading'));
  const modes=root.querySelector('.pl-mode');
  el('displayOptions').append(modes);
  const caption=document.createElement('div');
  caption.className='pl-caption';caption.textContent='骨架';
  const controls=document.createElement('div');
  controls.id='pl-attachments';
  controls.innerHTML=btn('homeView','reset','回原視角')+btn('weapons','sword','附上武器與盾牌')+btn('hands','palm','附上五指');
  caption.append(controls);
  el('right').before(caption);
  el('homeView').onclick=()=>{reset();orbit?.preset('film')};
  for(const name of ['weapons','hands'])el(name).onclick=()=>{
   extras[name]=!extras[name];updateExtras();draw(video.currentTime);
  };
  for(const id of ['layers','reset','loop','speed','default','source','forward','remap']){
   const button=el(id);
   const node=id==='speed'?button.parentElement:button;
   if(id!=='speed')node.append(document.createTextNode(node.title));
   el('tools').append(node);
  }
  for(const id of ['review','models','compare','methods3','gpu','detail'])dialog.append(el(id));
  el('options').onclick=()=>dialog.showModal();
  el('closeSettings').onclick=()=>dialog.close();
  dialog.onclick=e=>{if(e.target===dialog){
   const r=dialog.getBoundingClientRect();
   if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
  }};
  for(const id of ['byFilm','simple','byAction','remap','forward'])el(id).addEventListener('click',()=>dialog.close());
  el('super').onclick=()=>{
   const clip=focusedClip();if(!clip)return;
   writeClips(focusRow,picks[focusRow.id].map(c=>({...c,super:c===clip&&!clip.super})));
   paintFilms();highlight();
  };
 }
 function bindMotion(b,row){
  let timer,held=false,x,y;
  function clear(){clearTimeout(timer)}
  b.onpointerdown=e=>{
   held=false;clear();
   if(!browsing||e.button!==0||!picked(row.id,currentFilm.key))return;
   x=e.clientX;y=e.clientY;
   const film=currentFilm;
   timer=setTimeout(()=>{
    if(!browsing||film!==currentFilm||!picked(row.id,film.key))return;
    held=true;
    toggleVideo(row,film);
    if(actionMode&&row.id===focusRow.id)showAction(row);
    else if(row.id===focusRow?.id){focusRow=null;highlight()}
   },650);
  };
  b.onpointermove=e=>{if(Math.hypot(e.clientX-x,e.clientY-y)>8)clear()};
  b.onpointerup=b.onpointerleave=b.onpointercancel=clear;
  b.oncontextmenu=e=>{if(browsing)e.preventDefault()};
  b.onclick=()=>{
   if(held){held=false;return}
   if(!browsing){choose(row);return}
   if(actionMode){showAction(row);return}
   if(!picked(row.id,currentFilm.key))toggleVideo(row,currentFilm,!focusRow&&track?{cutIn,cutOut,time:cutIn}:{});
   focusRow=row;syncClip(true);
  };
 }
 function showAction(row){
  focusRow=row;
  const clips=visiblePicks(row.id);
  const first=clips.find(c=>c.super)||clips[0];
  selectFilm(films.get(first?.key)||{key:'',title:row.name});
  if(currentFilm.button)el('filmList').scrollTop=0;
 }
 const filmNames=new Intl.Collator('zh-Hant-TW',{numeric:true,sensitivity:'base'});
 function compareFilms(a,b,field,descending){
  const x=a[field],y=b[field];
  if(field==="marked"&&x==null&&y==null)return Number(!a.count)-Number(!b.count)||a.original-b.original;
  if(x==null||y==null)return (x==null)-(y==null)||a.original-b.original;
  const diff=field==='name'?filmNames.compare(x,y):x-y;
  return (descending?-diff:diff)||a.original-b.original;
 }
 let descending=false;
 function orderFilms(tags){
  const field=el('sort').value,marked=new Map();
  for(const [id,clips] of Object.entries(picks)){
   if(actionMode&&id!==focusRow?.id)continue;
   for(const c of clips)if(Number.isFinite(c.markedAt))marked.set(c.key,Math.max(marked.get(c.key)||0,c.markedAt));
  }
  const entries=Array.from(films.values(),(item,original)=>{
   const key=item.key,local=localYouTube[key];
   return {original,name:item.title,button:item.button,marked:marked.get(key),
    download:filmDates[local?.key||key],count:tags.get(key)?.length||0,duration:local?.duration??library[key]?.[4]};
  });
  entries.sort((a,b)=>compareFilms(a,b,field,descending));
  const list=el('filmList'),hint=el('orderHint');
  hint.textContent=field==='download'?'依本機檔案建立時間估算':field==='marked'?'最近一次影片標記，舊紀錄無日期':'';
  hint.hidden=!hint.textContent;
  for(const [index,row] of entries.entries()){
   const value=row[field],label=row.button.firstChild;
   let detail='';
   if(field==='marked'||field==='download'){
    detail=value?new Date(value).toLocaleString('sv-SE',{year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'}):
     field==='marked'?(row.count?'日期未知':'未標記'):'無本機日期';
   }else if(field==='duration')detail=value==null?'片長未知':value.toFixed(1)+' 秒';
   label.dataset.detail=detail;
   if(list.children[index]!==row.button)list.insertBefore(row.button,list.children[index]||null);
  }
 }
 function paintFilms(){
  const tags=new Map();
  for(const row of rows)for(const clip of picks[row.id]||[]){
   if(!tags.has(clip.key))tags.set(clip.key,[]);
   tags.get(clip.key).push(row.name);
  }
  orderFilms(tags);
  const q=el('filmSearch').value.trim().toLowerCase();
  for(const item of films.values()){
   const names=tags.get(item.key)||[];
   const clip=focusRow&&picked(focusRow.id,item.key);
   item.button.hidden=actionMode?!clip:!item.search.includes(q);
   item.button.setAttribute('aria-pressed',String(currentFilm===item));
   item.button.lastChild.textContent=clip?.super?'👑':actionMode?'':names.length?'★ '+names.length:'';
  }
  highlight();
 }
 function selectFilm(item){
  currentFilm=item;
  if(!actionMode)focusRow=rows.find(r=>picked(r.id,item.key))||null;
  if(focusRow)selected=focusRow;
  list();paintFilms();
  load({...item,game:item.key.startsWith('@')?'YouTube':item.key?game(item.key):'',title:item.key?item.title:'此動作尚無已標記的全身影片'});
 }
 function filmPage(on,byAction=false){
  const prior=focusRow;
  actionMode=byAction;
  browsing=on;
  el('filmSearch').hidden=actionMode;
  el('simple').setAttribute('aria-pressed',String(actionMode));
  el('byFilm').setAttribute('aria-pressed',String(on&&!actionMode));

  root.classList.toggle('filmPage',on);
  ui.classList.toggle('tagging',on);
  el('catalog').hidden=!on;
  el('tags').hidden=!on;el('super').hidden=!on;
  if(!on)el('tags').textContent='';

  for(const id of ['star','bone'])el('top').insertBefore(el(id),el('options'));
  el('star').hidden=on;
  el('byAction').setAttribute('aria-pressed',String(!on));
  if(!on){
   video.pause();focusRow=null;el('bone').hidden=false;
   for(const box of el('rows').querySelectorAll('details'))box.open=!!folds[box.dataset.labFold];
   list();choose(prior||selected,currentFilm?.key);return;
  }
  video.pause();
  films=new Map();
  function add(key,title,origin){
   if(!fullBody(key)||films.has(key))return;
   const button=document.createElement('button'),label=document.createElement('span');
   label.textContent=title+(key.startsWith('@')?(localYouTube[key]?' · 本機':' · 外部'):'');button.append(label,document.createElement('small'));
   button.title=origin+' · '+key+' · '+title;
   const item={key,title,button,search:button.title.toLowerCase()};
   films.set(key,item);button.onclick=()=>selectFilm(item);
  }
  for(const [key,data] of Object.entries(library))add(key,data[0],game(key));
  for(const row of rows){
   for(const x of motionReferences(row).extra)add('@'+x.code,x.title,'YouTube');
   for(const clip of picks[row.id]||[])if(clip.key.startsWith('@'))add(clip.key,clip.title,'YouTube');
  }
  el('filmList').replaceChildren(...Array.from(films.values(),x=>x.button));
  el('filmSearch').value='';
  if(actionMode)showAction(prior||selected);
  else selectFilm(films.get(currentFilm?.key)||films.get(active?.key)||films.values().next().value);
  currentFilm.button?.scrollIntoView({block:'nearest'});
  for(const box of el('rows').querySelectorAll('details'))box.open=true;
  if(actionMode)buttons.get(focusRow.id)?.scrollIntoView({block:'nearest'});
 }
 function bind(panel){
  panel.innerHTML=`
   <div class="pl-line"><b>戰鬥動作</b><small id="pl-progress"></small></div>
   <progress id="pl-bar"></progress>
   <label>搜尋<input id="pl-search" type="search" placeholder="舞空輪斬、突刺、ID"></label>
   <label>武器<select id="pl-weapon"><option value="">全部武器</option></select></label>
   <label>類型<select id="pl-kind"><option value="">全部類型</option><option>攻擊</option><option>防禦</option><option>受擊</option><option>移動</option><option>切換</option><option>弓弩準備</option></select></label>
   <label>進度<select id="pl-filter"><option value="">全部</option><option value="batch">未標記・法杖、霰彈槍與回力鏢</option><option value="suggested">未標記・有新參考</option><option value="partial">未標記・原局部參考與補片</option><option value="todo">★ 未選影片</option><option value="picked">★ 已選影片</option><option value="bone-todo">◆ 未選骨架</option><option value="bone-picked">◆ 已選骨架</option></select></label>
   <div class="pl-line"><small id="pl-count"></small><button id="pl-collapse" type="button">全部收合</button>${btn('save','save','匯出已選清單 JSON')}</div>
   <small id="pl-empty" hidden>找不到符合的動作</small><div id="pl-rows"></div>`;
  root.innerHTML=`
   <header class="pl-line" id="pl-top"><strong id="pl-tags"></strong><button id="pl-super" hidden title="每個動作限一部">👑 超級標記</button><button id="pl-options" title="設定" aria-label="設定">⚙</button></header>
   <dialog id="pl-settings" aria-label="設定">
    <div class="pl-line"><strong>設定</strong><button id="pl-closeSettings" aria-label="關閉設定">✕</button></div>
    <nav id="pl-pages"><button id="pl-byFilm" aria-pressed="false" disabled>影片清單</button><button id="pl-simple" aria-pressed="false" disabled>依動作</button><button id="pl-byAction" aria-pressed="true">候選與改配</button></nav>
    <div id="pl-displayOptions"></div><div id="pl-tools"></div>
   </dialog>
   <section id="pl-catalog" hidden>
    <aside><input type="search" id="pl-filmSearch" placeholder="搜尋全身影片、遊戲或 ID" aria-label="搜尋影片"><div id="pl-order">
     <select id="pl-sort" aria-label="影片排序"><option value="original">原始順序</option><option value="name">名稱</option><option value="marked">標記日期</option><option value="download">下載日期</option><option value="count">標記數</option><option value="duration">片長</option></select>
     <button type="button" id="pl-direction"></button>
    </div><small id="pl-orderHint" hidden></small><div id="pl-filmList"></div></aside>
   </section>
   <div class="pl-line pl-heading"><div><small id="pl-group">動畫測試實驗室</small><h2 id="pl-title">正在讀取戰鬥動作…</h2></div>
   <div class="pl-line"><span id="pl-picked"></span>${btn('star','star','選定目前影片，再按一次取消')}${btn('bone','diamond','選定目前骨架與區間，再按一次取消')}${btn('remap','remap','改配動作')}${btn('forward','forward','下一個未選動作')}</div></div>
   <div class="pl-line pl-meta"><span id="pl-sourceName"></span><a id="pl-source" title="查看影片出處" aria-label="查看影片出處" target="_blank" rel="noopener">${icon('link')}</a><small id="pl-quality" title="可讀率為至少 8 個關節達到顯示門檻的取樣比例。畫面突變依亮度與色差初篩，仍需目視檢查剪接。"></small></div>
   <div id="pl-review" hidden><span id="pl-note"></span>${btn('phase','loop','循環攻擊區間')}${btn('original','layers','比對舊版全畫面偵測，可能追到魔物')}</div>
   <div class="pl-line" id="pl-models" hidden>
    <label>2D 偵測<select id="pl-estimator"></select></label>
    <label id="pl-gearLabel">裝備<select id="pl-gear"><option value="manual">人工標記</option><option value="ct">CoTracker3</option></select></label>
    <div id="pl-quick" aria-label="切換模型，比較圈選可讀格數"></div>
    <details id="pl-stats"><summary>比較數據</summary></details>
    <small id="pl-nc">非商用測試</small>
   </div>
   <div id="pl-compare">
    <table><thead><tr><th>方法</th><th>圈選可讀</th><th>全片可讀</th><th>標記吻合</th><th>握柄附近</th><th>手部格數</th><th>關節跳動</th></tr></thead>
    <tbody id="pl-numbers"></tbody></table>
    <div class="pl-line">
     <span id="pl-markTools"><label><input type="checkbox" id="pl-marks"> 標記位置</label><button type="button" id="pl-nextMark">下一標記 ›</button></span>
     <button type="button" id="pl-flow" hidden>光流補點 ›</button>
     <button type="button" id="pl-jump" hidden>下一跳動 ›</button>
     <small>可讀指至少 8 個關節有資料。僅圈選欄隨區間調整，— 表示無樣本。</small>
    </div>
    <small>手部格數只計有五指資料的畫格。標記吻合檢查頭、腕、踝。握柄附近檢查任一手腕。兩者以 400 × 225 畫面約 12 像素為限，不分左右。跳動為單一關節突移再返回的次數／可檢查次數，請對照原片確認。E 僅保留至少兩法位置相近的關節。F 再用雙向光流補短暫失追，紫圈標出補點。</small>
   </div>
   <div id="pl-methods3" hidden>
    <span>3D 方法</span>
    <button type="button" data-solver="mb"><span>MotionBERT</span><small></small></button>
    <button type="button" data-solver="rtm">RTMW3D-X<small></small></button>
    <button type="button" data-solver="mp">MediaPipe<small></small></button>
    <button type="button" id="pl-hand3" title="切換到 RTMW3D-X，跳到下一個有手指的畫格並放大手腕。雙擊恢復全身。"></button>
    <small>圈選覆蓋含補估 · 後兩法直接讀取影片</small>
   </div>
   <div id="pl-gpu" hidden>
    <span>Colab GPU</span>
    <button type="button" data-solver="gvhmr" disabled>GVHMR<small>待匯入</small></button>
    <button type="button" data-solver="gvworld" disabled>世界移動<small>待匯入</small></button>
    <button type="button" data-solver="sam3d" disabled>SAM 3D Body<small>待匯入</small></button>
    <button type="button" id="pl-importGPU" title="選取 Colab 輸出的 WheelResults.json，結果只存在此瀏覽器。">匯入結果</button>
    <input hidden id="pl-fileGPU" type="file" accept=".json,application/json">
    <a target="_blank" rel="noopener" href="https://smpl-x.is.tue.mpg.de/register.php">申請 SMPL-X ↗</a>
    <a target="_blank" rel="noopener" href="https://huggingface.co/facebook/sam-3d-body-dinov3">申請 SAM ↗</a>
   </div>
   <div id="pl-stage">
    <div id="pl-message">正在讀取資料…</div>
    <div id="pl-pair" hidden>
     <div><div class="pl-caption">實機影片 <small id="pl-joints"></small></div>
      <div class="pl-box" id="pl-film"><div class="pl-surface"><video muted playsinline loop></video><canvas id="pl-overlay" hidden></canvas></div></div>
     </div>
     <div><div class="pl-caption pl-mode">
      <div><button type="button" id="pl-spaceMode">3D 骨架</button><button type="button" id="pl-flatMode">2D 對照</button></div>
      <select id="pl-camera" aria-label="3D 相機角度">
       <option value="film">原視角</option><option value="angle">斜視</option>
       <option value="left">左側</option><option value="right">右側</option>
       <option value="back">背面</option><option value="top">俯視</option><option value="bottom">仰視</option>
       <option value="free" disabled>自由視角</option>
      </select>
     </div>
      <div class="pl-box" id="pl-right" aria-label="骨架視窗。方向鍵旋轉，加減鍵縮放，Home 重設">
       <div class="pl-surface" id="pl-flat" hidden><canvas id="pl-skeleton"></canvas></div>
       <div id="pl-spatialView" aria-label="以骨盆為原點的單鏡頭 3D 推估">
        <canvas id="pl-space"></canvas>
        <canvas id="pl-axis" width="144" height="144" aria-hidden="true"></canvas>
        <small id="pl-angles"></small><small id="pl-strength"></small>
        <div id="pl-gap" hidden>此格缺少足夠的關節資料<button type="button" id="pl-findPose">下一個可重建畫格 ›</button></div>
       </div>
      </div>
     </div>
    </div>
   </div>
   <div class="pl-line pl-legend"><span>L 左側　<i>R 右側</i></span><small id="pl-zoom">1.0×</small><small id="pl-flatHint">滾輪縮放 · 拖曳平移</small><small id="pl-spatialHint" title="單鏡頭推估，灰點為缺少直接定位的關節，深度可能反向。">右圖拖曳旋轉 · 滾輪縮放 · 雙擊重設　骨盆定位 · 單鏡頭推估</small><span id="pl-detail"></span><span id="pl-notice" role="status"></span></div>
   <div class="pl-line pl-window"><label>片段<select id="pl-segments" aria-label="選擇動作區間"></select></label>${btn('default','reset','還原此動作的建議區間')}<small id="pl-span"></small><small>拖曳金色標記調整起訖</small></div>
   <div id="pl-scrub"><input type="range" id="pl-in" class="bound" aria-label="片段起點" min="0" step="0.001"><input type="range" id="pl-out" class="bound" aria-label="片段終點" min="0" step="0.001"><canvas width="1000" height="8" id="pl-track"></canvas><input type="range" min="0" step="0.001" id="pl-seek" aria-label="影片時間" title="拖曳檢查時間。綠色可讀，橙色表示關節不足"></div>
   <div class="pl-line pl-controls">
    ${btn('back','back','上一個骨架取樣')}${btn('play','play','播放或暫停')}${btn('next','next','下一個骨架取樣')}
    <small id="pl-time"></small>
    <div class="pl-line pl-trim">${btn('begin','begin','以目前畫格為起點')}<small id="pl-range">全段</small>${btn('end','end','以目前畫格為終點')}${btn('clear','clear','還原全段')}</div>
    <label>速度<select id="pl-speed"><option value=".25">0.25×</option><option value=".5">0.5×</option><option value="1" selected>1×</option><option value="1.5">1.5×</option></select></label>
    ${btn('loop','loop','循環播放')}${btn('layers','layers','將骨架疊到左側影片')}${btn('reset','reset','重設縮放和平移')}
   </div>
   <div class="pl-line pl-foot"><select id="pl-category" aria-label="候選分類"><option>★ 影片候選</option><option>◆ 骨架候選</option></select><small>卡片顯示原版可讀率，方向及握法請對照片源</small><label>片庫<select id="pl-more" aria-label="其他片段"></select></label></div>
   <div id="pl-cards"></div>`;
  el('stats').ontoggle=()=>{el('compare').hidden=!el('stats').open};
  video=root.querySelector('#pl-film video');
  bindSpace();bindGPU();
  video.muted=true;
  video.onplay=video.onpause=playing;
  video.onseeked=()=>draw(video.currentTime);
  el('loop').setAttribute('aria-pressed','true');
  el('loop').onclick=()=>el('loop').setAttribute('aria-pressed',String(video.loop=!video.loop));
  el('layers').onclick=()=>{
   el('overlay').hidden=!el('overlay').hidden;
   el('layers').setAttribute('aria-pressed',String(!el('overlay').hidden));draw(video.currentTime);
  };
  function jumpToRange(segment){
   if(!segment)return;
   setCut(segment.a,segment.b);video.currentTime=cutIn;
  }
  el('segments').onchange=()=>jumpToRange(segments[Number(el('segments').value)]);
  el('default').onclick=()=>jumpToRange(defaults);
  for(const side of ['in','out']){
   const handle=el(side);
   handle.oninput=()=>{
    video.pause();
    const value=Number(handle.value);
    if(side==='in')setCut(Math.min(value,(cutOut||video.duration)-.1),cutOut,false);
    else setCut(cutIn,Math.max(value,cutIn+.1),false);
    video.currentTime=side==='in'?cutIn:Math.max(cutIn,cutOut-.025);
   };
   handle.onchange=()=>{if(track)remember()};
  }
  el('begin').onclick=()=>setCut(video.currentTime,cutOut);
  el('end').onclick=()=>setCut(cutIn,video.currentTime);
  el('clear').onclick=()=>setCut(0,0);
  el('play').onclick=()=>{
   if(!video.paused){video.pause();return}
   if(video.currentTime<cutIn||video.currentTime>=(cutOut||video.duration)-.02)video.currentTime=cutIn;
   video.play().catch(()=>report('無法播放'));
  };
  video.onended=()=>{if(track&&video.loop&&cutIn)video.currentTime=cutIn};
  for(const [id,d] of [['back',-1],['next',1]])el(id).onclick=()=>{
   video.pause();
   const idx=Math.min(track.frames.length-1,Math.max(0,nearest(video.currentTime*1000)+d));
   video.currentTime=track.frames[idx][0]/1000;
  };
  el('speed').onchange=()=>video.playbackRate=Number(el('speed').value);
  el('seek').oninput=()=>{video.pause();video.currentTime=Number(el('seek').value)};
  el('reset').onclick=()=>{reset();if(spatial)orbit?.preset('film')};
  for(const node of root.querySelectorAll('.pl-box')){
   const inSpace=()=>node===el('right')&&spatial&&poseLayer;
   node.onwheel=e=>{
    e.preventDefault();
    if(inSpace()){orbit.zoomBy(e.deltaY);return}
    const b=node.getBoundingClientRect(),old=zoom;
    zoom=Math.max(1,Math.min(5,zoom*Math.exp(-e.deltaY*.0015)));
    dx+=(e.clientX-b.left-b.width/2-dx)*(1-zoom/old);
    dy+=(e.clientY-b.top-b.height/2-dy)*(1-zoom/old);
    view();
   };
   node.onpointerdown=e=>{if(!e.target.closest('button'))node.setPointerCapture(e.pointerId)};
   node.onpointermove=e=>{if(node.hasPointerCapture(e.pointerId)){if(inSpace()){orbit.rotate(e.movementX,e.movementY);return}dx+=e.movementX;dy+=e.movementY;view()}};
   node.ondblclick=()=>inSpace()?orbit.preset('film'):reset();
  }
  window.addEventListener('resize',()=>{if(open){view();reveal()}});
  el('cards').addEventListener('wheel',e=>{
   const box=el('cards');
   if(box.scrollWidth>box.clientWidth&&Math.abs(e.deltaY)>Math.abs(e.deltaX)){
    box.scrollLeft+=e.deltaY;e.preventDefault();
   }
  },{passive:false});
  bindSettings();
  const workspace=document.createElement('div');
  workspace.id='pl-workspace';
  el('stage').before(workspace);
  workspace.append(el('catalog'),el('stage'));
  el('byFilm').onclick=()=>{if(!browsing||actionMode)filmPage(true)};
  el('simple').onclick=()=>{if(!actionMode)filmPage(true,true)};
  el('byAction').onclick=()=>{if(browsing)filmPage(false)};
  el('filmSearch').oninput=paintFilms;
  const sort=el('sort'),direction=el('direction'),orderKey='cosmos.animationLab.filmOrder';
  try{
   const pref=JSON.parse(localStorage.getItem(orderKey));
   if(pref&&Array.from(sort.options).some(o=>o.value===pref.field)){
    sort.value=pref.field;descending=pref.descending===true;
   }
  }catch{}
  function showDirection(){
   direction.textContent=descending?'↓ 反序':'↑ 正序';
   direction.title=descending?'目前反序，切換為正序':'目前正序，切換為反序';
   direction.setAttribute('aria-label',direction.title);
  }
  function changeOrder(){
   showDirection();
   try{localStorage.setItem(orderKey,JSON.stringify({field:sort.value,descending}))}catch{}
   paintFilms();el('filmList').scrollTop=0;
  }
  showDirection();
  sort.onchange=()=>{descending=['marked','download','count'].includes(sort.value);changeOrder()};
  direction.onclick=()=>{descending=!descending;changeOrder()};
  el('category').onchange=()=>{if(selected)choose(selected)};
  const dialog=document.createElement('dialog');
  dialog.id='pl-remapDialog';
  dialog.setAttribute('aria-labelledby','pl-remapHeading');
  dialog.innerHTML='<h3 id="pl-remapHeading">改配動作</h3><p></p><select aria-label="改配項目"><option>★ 目前影片</option><option>◆ 目前骨架</option></select><input type="search" placeholder="搜尋武器、動作或 ID" aria-label="搜尋目標動作" autofocus><select size="9" aria-label="目標動作"></select><output></output><footer><button type="button">取消</button><button type="button">確認改配</button></footer>';
  root.append(dialog);
  const [type,target]=dialog.querySelectorAll('select');
  const [cancel,apply]=dialog.querySelectorAll('button');
  const query=dialog.querySelector('input'),notice=dialog.querySelector('output');
  const destination=()=>rows.find(r=>r.id===target.value);
  function preview(){
   const row=destination(),rig=type.selectedIndex===1;
   const old=rig?bones[row?.id]:null;
   apply.disabled=!row;
   notice.textContent=!target.options.length?'找不到其他動作':!row?'請選擇目標動作':old?'將覆蓋「'+row.name+'」的'+(rig?'骨架':'影片')+'「'+old.title+'」':'改配至「'+row.weapon+' · '+row.name+'」';
   apply.textContent=old?'確認覆蓋':'確認改配';
  }
  function searchTargets(){
   const q=query.value.trim().toLowerCase();
   target.replaceChildren(...rows.filter(r=>r.id!==selected.id&&(r.weapon+r.kind+r.name+r.id).toLowerCase().includes(q))
    .map(r=>option(r.id,r.weapon+' · '+r.name+'  '+r.id)));
   target.selectedIndex=-1;preview();
  }
  query.oninput=searchTargets;
  type.onchange=target.onchange=preview;
  cancel.onclick=()=>dialog.close();
  el('remap').onclick=()=>{
   if(!active||!selected)return;
   if(browsing&&!focusRow){report('請先選擇動作');return}
   video.pause();
   dialog.querySelector('p').textContent=selected.name+' → '+active.title;
   type.options[0].disabled=!allowed(false,active.key);
   type.options[1].disabled=!allowed(true,active.key)||!track;
   type.selectedIndex=el('category').selectedIndex;
   if(type.options[type.selectedIndex].disabled)type.selectedIndex=1-type.selectedIndex;
   if(type.options[type.selectedIndex].disabled){report('請等候骨架載入');return}
   query.value='';searchTargets();dialog.showModal();
  };
  apply.onclick=()=>{
   const row=destination(),rig=type.selectedIndex===1;
   if(!row||row.id===selected.id||!allowed(rig,active.key)||(rig&&!track))return;
   const next={...(rig?bones:picks)};
   const previous=rig?next[selected.id]:picked(selected.id,active.key);
   const move=previous?.key===active.key;
   const clip=move?previous:{key:active.key,title:active.title,source:sourceURL(active.key),cutIn,cutOut,
    ...(rig?{variant:variant()}:{time:cutIn||video.currentTime||0})};
   const updated={...clip,markedAt:Date.now(),action:row.name,weapon:row.weapon};
   if(rig){
    if(move)delete next[selected.id];
    next[row.id]=updated;
   }else{
    setVideo(next,selected.id,clip.key,null);
    if(next[row.id]?.some(c=>c.super))delete updated.super;
    if(!picked(row.id,clip.key))setVideo(next,row.id,clip.key,updated);
   }
   const group=rig?'skeletons':'videos';
   const updates={...classes[group]};
   updates[selected.id]={...updates[selected.id],[clip.key]:false};
   updates[row.id]={...updates[row.id],[clip.key]:{title:clip.title}};
   const classification={...classes,[group]:updates};
   const state={...snapshot(),[group]:next,classification};
   try{localStorage.setItem(stateKey,JSON.stringify(state))}
   catch{notice.textContent='儲存失敗，原有對應已保留';return}
   classes=classification;
   if(rig)bones=next;else picks=next;
   el('category').selectedIndex=rig?1:0;
   dialog.close();
   for(const id of ['search','kind','weapon','filter'])el(id).value='';
   if(browsing){focusRow=row;filmPage(false)}
   list();choose(row,clip.key);report((rig?'骨架':'影片')+'已改配至 '+row.name);
  };
  el('bone').onclick=()=>{
   if(!track)return;
   if(sameBone())delete bones[selected.id];
   else bones[selected.id]={action:selected.name,weapon:selected.weapon,key:active.key,title:active.title,source:sourceURL(active.key),cutIn,cutOut,variant:variant()};
   save(true);list();mark();
  };
  el('star').onclick=()=>{
   if(!active||(!track&&!active.key.startsWith('@')))return;
   toggleVideo(selected,active,{cutIn,cutOut,time:track?(cutIn||cutOut?cutIn:video.currentTime):0});
  };
  el('forward').onclick=()=>{
   if(browsing)filmPage(false);
   const all=matches(),i=all.findIndex(x=>x.id===selected?.id);
   const row=[...all.slice(i+1),...all.slice(0,i)].find(x=>!(el('filter').value.startsWith('bone')?bones:picks)[x.id]&&x!==selected);
   if(row){choose(row);reveal()}else report('目前篩選下沒有其他未選動作');
  };
  el('collapse').onclick=()=>{
   for(const box of el('rows').querySelectorAll('details[open]'))box.open=false;
   el('rows').scrollTop=0;
  };
  el('save').onclick=()=>{
   const a=document.createElement('a');
   a.download='828C-animation-picks.json';
   a.href=URL.createObjectURL(new Blob([JSON.stringify(snapshot(),null,2)],{type:'application/json'}));
   a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
  };
  for(const id of ['weapon','kind','search','filter'])el(id).oninput=()=>{
   list();if(browsing)return;
   if(['suggested','partial','batch'].includes(el('filter').value)&&matches().length){
    el('category').selectedIndex=0;choose(matches()[0]);reveal();return;
   }
   const found=matches();
   if(found.length&&!found.includes(selected))choose(found[0]);
   if(found.length)reveal();
  };
  for(const area of [panel,root])area.addEventListener('keydown',e=>e.stopPropagation());
  try{
   folds=JSON.parse(localStorage.getItem(foldsKey)||'{}')||{};
   cuts=JSON.parse(localStorage.getItem(storage+'.ranges')||'{}')||{};
  }catch{report('無法載入區間偏好')}
  try{
   const state=recoverMarks(localStorage);
   if(state){
    picks=state.videos;bones=state.skeletons;classes=state.classification;
   }
   const receipt=localStorage.getItem(stateKey+'.recovery1');
   if(receipt){
    const note=document.createElement('small');
    note.id='pl-recovery';note.textContent=receipt;
    el('pages').append(note);
   }
  }catch(error){
   console.error(error);
   el('title').textContent='標記讀取或備份失敗，已停止寫入，請檢查瀏覽器儲存空間';
   return;
  }
  window.addEventListener('storage',event=>{
   if(event.key!==stateKey||!event.newValue)return;
   const state=JSON.parse(event.newValue);
   const id=selected?.id;
   const changed=id&&[picks[id],bones[id],classes.videos[id],classes.skeletons[id]]
    .some((value,i)=>JSON.stringify(value)!==JSON.stringify([state.videos[id],state.skeletons[id],state.classification.videos[id],state.classification.skeletons[id]][i]));
   picks=state.videos;bones=state.skeletons;classes=state.classification;
   if(!selected)return;
   list();
   if(browsing){
    if(actionMode&&!focusedClip())showAction(focusRow);
    else {paintFilms();syncClip()}
   }
   else if(changed)choose(selected,active?.key);
  });
  window.addEventListener('hashchange',()=>{
   if(!reviewRoutes.has(location.hash)||!selected)return;
   if(!open)document.getElementById('roomTab3')?.click();
   if(browsing)filmPage(false);
   for(const id of ['search','weapon','kind'])el(id).value='';
   el('filter').value=reviewRoutes.get(location.hash);
   el('filter').oninput();
  });
  disable(true);
  Promise.all([fetch('/animation-sources.json').then(r=>r.json()),
   fetch('/local-youtube.json').then(r=>r.ok?r.json():{}).catch(()=>({})),
   fetch('/film-dates.json').then(r=>r.ok?r.json():{}).catch(()=>({}))])
   .then(([data,local,dates])=>{library=data;localYouTube=local;filmDates=dates;
    for(const [key,[title,,,,,,meta]] of Object.entries(data)){
     if(meta?.partialAction){
      partialByAction.set(meta.partialAction,[{key,title,game:meta.game,reason:'僅局部 · '+meta.note}]);
     }
     if(!meta?.reviewAction)continue;
     const list=reviewedByAction.get(meta.reviewAction)||[];
     list.push({key,title,game:meta.game,reason:meta.axisLabel?'補片 · '+meta.note:'道場單人 · 片段骨架 '+meta.coverage+'%'});
     reviewedByAction.set(meta.reviewAction,list);
     if(meta.reviewBatch==='staff-shotgun'){
      const batch=batchByAction.get(meta.reviewAction)||[];
      batch.push(list.at(-1));
      batchByAction.set(meta.reviewAction,batch);
     }
    }
    refresh()})
   .catch(()=>el('message').textContent='無法讀取候選清單');
 }
 function reveal(){
  const b=buttons.get(selected?.id);
  if(!b||b.hidden||!open)return;
  for(let p=b.parentElement;p&&p!==ui;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;
  b.scrollIntoView({block:'nearest'});
 }
 function refresh(){
  if(!ui||!rows.length||!Object.keys(library).length)return;
  el('simple').disabled=el('byFilm').disabled=false;
  const w=el('weapon'),value=w.value;
  w.replaceChildren(option('','全部武器'),...Array.from(new Set(rows.map(r=>r.weapon)),x=>option(x,x)));
  w.value=value;list();
  if(!selected){
   if(reviewRoutes.has(location.hash)){
    el('filter').value=reviewRoutes.get(location.hash);list();
    const pending=matches();
    if(pending.length){choose(pending[0]);reveal();return}
    el('filter').value='';list();report('目前沒有待選的新參考');
   }
   const requested=rows.find(r=>r.id===location.hash.split('/')[1]);
   choose(requested||rows.find(r=>r.id==='chr_atk_sword_2h_sweep_r')||rows[0]);
   reveal();
   if(location.hash==='#animation-lab/films')filmPage(true);
   else if(!requested)filmPage(true,true);
  }
 }
 return {
  toggle(on,panel){
   open=on;
   document.body.classList.toggle('pose-active',on);
   root.hidden=!on;
   if(!on){video?.pause();return}
   if(!ui){ui=panel;bind(panel)}
   else if(track)video.play().catch(()=>{});
  },
  update(next){
   treeDirty=true;
   rows=next.filter(r=>r.mounted);
   for(const r of rows){
    if(/^chr_bow_/.test(r.id))r.kind='弓弩準備';
    if(/^chr_(roll_dodge|adv_)/.test(r.id))r.kind='移動';
    if(/^chr_(moveset|weapon_|reload_|sup_)/.test(r.id))r.kind='切換';
   }
   if(selected&&!rows.some(r=>r.id===selected.id))selected=null;
   refresh();
  }
 };
}
document.addEventListener('DOMContentLoaded',()=>{
 if(location.hash.split('/')[0]==='#animation-lab')document.getElementById('roomTab3')?.click();
});
