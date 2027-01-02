// The old application is independent and still available on its original origin.
(async()=>{
 const row=await Promise.all(['oldA','oldB'].map(async v=>[v,await fetch('/'+v+'/manifest.json').then(r=>r.json())]));
 while(!state.ready)await new Promise(resolve=>setTimeout(resolve,40));
 for(const [key,bank] of row)state.banks[key]=bank;
 // Keep the control banks intact. Mount the revision only for this weapon.
 // Only the visible pause and spark track the crossing. The original plan
 // still owns every outcome, command window, transition and freeze duration.
 const planCombat=plan;
 function bladeFaces(actor){
  const mesh=actor.root.children.find(o=>o.name.startsWith('Tool54_'));
  if(!mesh?.geometry)return null;
  const {index,attributes}=mesh.geometry,xyz=attributes.position;
  const points=Array.from({length:xyz.count},(_,i)=>new THREE.Vector3().fromBufferAttribute(xyz,i));
  const tris=[];
  for(let i=0;i<(index?.count||xyz.count);i+=3){
   const f=[i,i+1,i+2].map(j=>index?index.getX(j):j);
   if(f.some(j=>points[j].y>.225))tris.push(f);
  }
  return pose=>{
   actor.draw(pose);
   mesh.updateWorldMatrix(true,false);
   const verts=points.map(p=>p.clone().applyMatrix4(mesh.matrixWorld));
   return tris.map(ids=>{
    const v=ids.map(j=>verts[j]);
    return {v,box:new THREE.Box3().setFromPoints(v)};
   });
  };
 }
 function bladeCrossing(a,b){
  const ray=new THREE.Ray(),point=new THREE.Vector3(),dir=new THREE.Vector3();
  function cuts(u,v){
   for(let i=0;i<3;i++){
    const start=u[i];
    dir.subVectors(u[(i+1)%3],start);
    const span=dir.length();
    if(span<1e-8)continue;
    ray.set(start,dir.normalize());
    if(ray.intersectTriangle(...v,false,point)&&start.distanceTo(point)<=span+1e-7)return true;
   }
  }
  for(const u of a)for(const v of b){
   if(u.box.intersectsBox(v.box)&&(cuts(u.v,v.v)||cuts(v.v,u.v)))return point.toArray();
  }
  return null;
 }
 plan=(a,b,...args)=>{
  const sim=planCombat(a,b,...args);
  if(![a,b].every((r,i)=>r.revision===25&&r.stem==='sword_2h'&&state.actors[i]?.row===r))return sim;
  for(const turn of sim.turns){
   if(turn.outcome!=='parry')continue;
   const [left,right]=state.actors.map(bladeFaces);
   if(!left||!right)continue;
   const local=sim.tick(turn.wall).right.t;
   const flag=sim.flags.find(f=>f.t===turn.wall&&f.name===terms.parry);
   const start=Math.ceil(local*240-1e-7);
   // Sample the unstopped action for up to three native frames. Keep the
   // original hold if the blades do not meet, including all misses.
   for(let i=-1;i<6;i++){
    const dt=i<0?0:(start+i)/240-local;
    if(dt<0)continue;
    const pose=sim.tick(turn.wall+(dt?turn.freeze+dt:0));
    if(pose.right.role!=='parry')break;
    const hit=bladeCrossing(left(pose.left),right(pose.right));
    if(!hit)continue;
    turn.decision=turn.time;
    turn.point=hit;
    turn.time+=dt;
    turn.wall+=dt;
    if(flag)flag.t=turn.wall;
    break;
   }
  }
  return sim;
 };

 const loadAsset=actor;
 for(const v of ['A','B','R3','R4','R5','R6','R7','R8','R9','R10']){
  const revision=v==='R10'?10:v==='R9'?9:v==='R8'?8:v==='R7'?7:v==='R6'?6:v==='R5'?5:v==='R4'?4:v==='R3'?3:2,disk=revision>2?'B':v;
  const bank=revision>2?state.banks.priorB:state.banks[v];
  if(revision===2)state.banks['prior'+v]=bank;
  const res=await fetch('/'+disk+'/sword_2h_r'+revision+'.glb');
  if(!res.ok)throw Error('無法載入大劍 '+v);
  const bytes=await res.arrayBuffer(),len=new DataView(bytes).getUint32(12,true);
  const json=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,len)));
  const original=bank.rows.find(r=>r.stem==='sword_2h');
  if(json.asset.extras.control!==original.sha256||json.asset.extras.revision!==revision)throw Error('大劍版本不符');
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
  const updated={...original,label:'大劍 R'+revision,revision,gripDepth:json.asset.extras.gripDepth??.026,sha256:digest,clips:Object.fromEntries(json.animations.map(a=>[a.name,a.extras]))};
  if(revision>=7){
   updated.transitions=json.asset.extras.transitions;
   updated.combinations=json.asset.extras.combinations;
   for(const [k,c] of Object.entries(updated.clips))if(c.transition){
    terms[k]=c.label;
    // The single-take picker lists only public IDs.
    Object.defineProperty(updated.clips,k,{enumerable:false});
   }
  }
  state.banks[v]={...bank,rows:bank.rows.map(r=>r===original?updated:r)};
 }
 // The follow-up has a separate, wider two-hand grip. Constrain the blend only.
 function bindFollow(a){
  const draw=a.draw,V=THREE.Vector3,Q=THREE.Quaternion;
  const weapon=a.root.getObjectByName('Tool54_Kit499sword');
  const position=b=>b.getWorldPosition(new V());
  const rotation=b=>b.getWorldQuaternion(new Q());
  const local=(b,q)=>b.quaternion.copy(rotation(b.parent).invert().multiply(q));
  const forearms=['Left','Right'].map((name,i)=>{
   const hand=a.root.getObjectByName(name+'Hand'),fore=hand.parent,arm=fore.parent;
   return {arm,fore,hand,offset:new V(i?-.052:.052,-.026,0)};
  });
  // Measure both holds in sword space from the loaded takes, including the wrist rotation.
  for(const role of ['idle','follow']){
   draw({x:0,t:0,w:1,role,idle:'idle'});
   for(const link of forearms){
    const offset=link.offset.clone();
    if(role==='idle'||a.row.revision===6)offset.y=-a.row.gripDepth;
    const grip=weapon.worldToLocal(link.hand.localToWorld(offset.clone()));
    const twist=rotation(weapon).invert().multiply(rotation(link.hand));
    link[role]={grip,twist,offset};
   }
  }
  const rest=[];
  function aimAt(b,child,goal){
   const base=position(b),from=position(child).sub(base).normalize(),to=goal.clone().sub(base).normalize();
   local(b,new Q().setFromUnitVectors(from,to).multiply(rotation(b)));
   b.updateMatrixWorld(true);
  }
  a.draw=p=>{
   // Restore the mixer pose first. Three.js can skip unchanged track values during scrubbing.
   for(const [bone,q] of rest)bone.quaternion.copy(q);
   rest.length=0;
   if(p.role!=='follow'||p.idle!=='idle'||p.w>=1)return draw(p);
   // Read the moving wrist roll at this exact follow-up time, including its return.
   draw({...p,w:1});
   for(const link of forearms){
    link.follow.twist=rotation(weapon).invert().multiply(rotation(link.hand));
   }
   draw(p);
   for(const {arm,fore,hand,idle,follow} of forearms){
    for(const bone of [arm,fore,hand])rest.push([bone,bone.quaternion.clone()]);
    const q=rotation(weapon).multiply(idle.twist.clone().slerp(follow.twist,p.w));
    const wrist=weapon.localToWorld(idle.grip.clone().lerp(follow.grip,p.w)).sub(idle.offset.clone().lerp(follow.offset,p.w).applyQuaternion(q));
    const base=position(arm),hint=position(fore).sub(base),axis=wrist.clone().sub(base);
    const l=hint.length(),r=hand.position.length(),d=Math.max(1e-5,Math.min(l+r,axis.length()));
    axis.normalize();
    const along=(l*l-r*r+d*d)/(2*d);
    const pole=hint.addScaledVector(axis,-hint.dot(axis)).normalize();
    const elbow=base.clone().addScaledVector(axis,along).addScaledVector(pole,Math.sqrt(Math.max(0,l*l-along*along)));
    aimAt(arm,fore,elbow);aimAt(fore,hand,wrist);local(hand,q);hand.updateMatrixWorld(true);
   }
  };
 }
 const poles=new Set(['axe_2h','axe_hammer_2h','spear_2h','banner_2h','staff_2h','scythe']);
 for(const version of ['PL','PK','PJ','PI','PH','PA','PB','PC','PD','PE','PF','PG']){
  const bank=state.banks.R10;
  state.banks[version]={...bank,rows:bank.rows.map(r=>{
   if(['PL','PK','PJ','PI','PH'].includes(version)&&r.stem==='sword_2h'){
    const base=state.banks.priorB.rows.find(v=>v.stem===r.stem);
    return {...base,label:'大劍 · '+version[1],pole:version};
   }
   if(!poles.has(r.stem))return r;
   const pole=['PD','PE','PF','PG'].includes(version)&&!reachStems.has(r.stem)?'PC':version;
   return {...r,label:r.label+' · '+pole[1],pole};
  })};
 }
 actor=async(row,version,side)=>{
  if(['Q0','QD','QQ','QT','QU','QV','QW','QX','QY','QZ','QAA','QAB','QAC','QAD','QAE','QAF'].includes(version)){
   if(!singleSet.has(row.stem))return loadAsset(row,'B',side);
   const stem=row.stem+'_sq'+version.slice(1),url='/B/'+stem+'.glb';
   const head=await fetch(url,{headers:{Range:'bytes=0-19'}});
   if(!head.ok)throw Error(url);
   const len=new DataView(await head.arrayBuffer()).getUint32(12,true);
   const data=await fetch(url,{headers:{Range:'bytes=20-'+(19+len)}}).then(r=>r.json());
   if(data.asset.extras.control!==row.sha256||data.asset.extras.stage!=='SQ'+version.slice(1))throw Error('單手版本不符');
   const clips=Object.fromEntries(data.animations.map(x=>[x.name,x.extras]));
   const a=await loadAsset({...row,stem},'B',side);
   a.row={...row,clips};
   if(!side&&state.mode==='single')setOptions('take',Object.entries(clips).map(([k,c])=>[k,c.label]),$('take').value);
   return a;
  }
  const pole=!!row.pole;
  if(version==='PL'||version==='PK'||version==='PJ'||version==='PI'||version==='PH'||version==='PA'||version==='PB'||version==='PC'||version==='PD'||version==='PE'||version==='PF'||version==='PG')version='R10';
  if(pole){
   const file=row.stem+'_p'+row.pole[1];
   const resp=await fetch('/B/'+file+'.glb',{headers:{Range:'bytes=0-19'}});
   if(!resp.ok)throw Error('無法載入 '+file);
   const n=new DataView(await resp.arrayBuffer()).getUint32(12,true);
   const json=await fetch('/B/'+file+'.glb',{headers:{Range:'bytes=20-'+(19+n)}}).then(r=>r.json());
   const m=json.asset.extras;
   if(m.stage!==row.pole[1]||m.control!==row.sha256||row.stem!==m.stem)throw Error('武器版本不符');
   row={...row,sha256:undefined,clips:Object.fromEntries(json.animations.map(a=>[a.name,a.extras])),revision:m.revision,
    transitions:m.transitions,combinations:m.combinations};
   for(const [k,c] of Object.entries(row.clips))if(c.transition){
    terms[k]=c.label;
    Object.defineProperty(row.clips,k,{enumerable:false});
   }
   if(state.mode==='single'&&!side)setOptions('take',Object.entries(row.clips).map(([k,c])=>[k,c.label]),$('take').value);
  }
  const disk=(version==='R3'||version==='R4'||version==='R5'||version==='R6'||version==='R7'||version==='R8'||version==='R9'||version==='R10')?'B':version.startsWith('prior')?version.slice(-1):version;
  if(!pole&&![2,3,4,5,6,7,8,9,10].includes(row.revision))return loadAsset(row,disk,side);
  const a=await loadAsset({...row,stem:row.stem+(pole?'_p'+row.pole[1]:'_r'+row.revision)},disk,side);
  a.row=row;
  if(row.revision>=7&&row.transitions){
   const original=a.draw;
   const fx=poleElements(THREE,a.root,[21,22,23,24,25].includes(row.revision)?{...row,revision:20}:row);
   const draw=fx?p=>{original(p);fx.update(p.role,p.t)}:original;
   if(state.mode==='duel'){
    a.draw=p=>{a.root.position.z=p.lateral||0;draw({...p,role:p.take||p.role})};
   }else{
    const clips={};
    for(const [id,c] of Object.entries(row.clips)){
     const path=[id,...row.transitions[c.end][c.start]];
     const duration=path.reduce((s,k)=>s+row.clips[k].duration,0);
     const delta=[0,1,2].map(i=>path.reduce((s,k)=>s+row.clips[k].delta[i],0));
     clips[id]={...c,path,duration,delta,end:c.start,frames:Math.round(duration*120)+1};
    }
    a.row={...row,clips};
    let previous=null,baseX=0,baseZ=0;
    a.draw=p=>{
     const c=clips[p.role];
     if(previous?.role!==p.role){baseX=baseZ=0}
     else if(state.playing&&previous.t>c.duration-.18&&p.t<.18&&$('loop').classList.contains('on')){
      baseX+=c.delta[0];baseZ+=c.delta[2];
     }
     previous=p;
     let x=baseX,z=baseZ,t=p.t;
     for(const k of clips[p.role].path){
      const c=row.clips[k];
      if(t<=c.duration+1e-7){
       a.root.position.z=z;draw({...p,x,t,role:k});return;
      }
      t-=c.duration;x+=c.delta[0];z+=c.delta[2];
     }
    };
   }
  }else if(!pole&&row.revision>=3&&!side)bindFollow(a);
  return a;
 };
 const singleSet=new Set(['dual','sword_1h','sword_shield_guard','axe_1h','dagger_wand_1h']);
 for(const id of ['Q0','QD','QQ','QT','QU','QV','QW','QX','QY','QZ','QAA','QAB','QAC','QAD','QAE','QAF'])state.banks[id]=state.banks.priorB;
 const items=[['priorA','前版大劍 A'],['priorB','前版大劍 B'],['oldA','舊 A 原型'],['oldB','舊 B 精修'],['A','新 A 重製']];
 if(state.banks.B)items.push(['B','R2 B 精修'],['R3','R3 原版重製'],['R4','R4 全身協調'],['R5','R5 雙手握持'],['R6','R6 大劍全套'],['R7','R7 慣性銜接'],['R8','R8 順勢連招'],['R9','R9 支撐腳與重心'],['R10','R10 起跳與落地']);
 items.push(['PL','雙手近戰 L · 發力與彈反'],['PK','雙手近戰 K · 收招與換腳'],['PJ','雙手近戰 J · 握持與落腳'],['PI','雙手近戰 I · 控距與重擊'],['PH','雙手近戰 H · 順勢連段與終擊'],['PA','雙手近戰 A · 握持'],['PB','雙手近戰 B · 連招'],['PC','雙手近戰 C · 握持與回收'],['PD','雙手近戰 D · 長距離與術式（長斧、斧錘沿用 C）'],['PE','雙手近戰 E · 獨立骨架（長斧、斧錘沿用 C）'],['PG','雙手近戰 G · 滑握連刺與狂野亂舞（長斧、斧錘沿用 C）'],['PF','雙手近戰 F · 長刺、掌法與收割（長斧、斧錘沿用 C）']);
 items.push(['Q0','單手 · 828C 轉移'],['QD','單手 · D 雛型'],['QQ','單手 · Q 精修'],['QT','單手 · T 握持與盾位'],['QU','單手 · U 支撐與反擊'],['QV','單手 · V 連招與反擊'],['QW','單手 · W 支撐與換握'],['QX','單手 · X 刺擊與直劈'],['QY','單手 · Y 輪斬與重心'],['QZ','單手 · Z 換握與盾衝'],['QAA','單手 · AA 握柄與直立迴旋'],['QAB','單手 · AB 蹬轉與承重'],['QAC','單手 · AC 原地起跳與一圈斬'],['QAD','單手 · AD 空中平衡與踏轉'],['QAE','單手 · AE 進動與全圈橫斬'],['QAF','單手 · AF 動態平衡與原姿迴旋']);
 setOptions('ver',items,$('ver').value);
 const q=new URLSearchParams(location.search);
 const stem=q.get('weapon'),rev=q.get('version');
 if(state.banks[rev]&&items.some(r=>r[0]===rev))$('ver').value=rev;
 if(state.banks.A.rows.some(r=>r.stem===stem))$('one').value=stem;
 if(state.banks.A.rows.some(r=>r.stem===q.get('opponent')))$('two').value=q.get('opponent');
 for(const id of ['policy','gap','offset']){
  if(q.has(id)&&Array.from($(id).options).some(o=>o.value===q.get(id)))$(id).value=q.get(id);
 }
 await load();
 if(q.get('at')==='contact'&&state.mode==='duel'&&state.sim?.turns.length){
  state.play(false);
  state.seek(state.sim.turns[0].wall);
 }
 $('together').onclick=e=>{
  e.preventDefault();
  const s=state.mode==='single'?$('take').value:'attack';
  if(singleSet.has($('one').value)&&$('ver').value.startsWith('Q')){
   location.href='/compare?weapon='+$('one').value+'&role='+s+'&view='+($('ver').value==='QD'?'draftQ':$('ver').value==='QT'?'linkT':$('ver').value==='QU'?'linkU':$('ver').value==='QV'?'linkV':$('ver').value==='QW'?'linkW':$('ver').value==='QX'?'linkX':$('ver').value==='QY'?'linkY':$('ver').value==='QZ'?'linkZ':$('ver').value==='QAA'?'linkAA':$('ver').value==='QAB'?'linkAB':$('ver').value==='QAC'?'linkAC':$('ver').value==='QAD'?'linkAD':$('ver').value==='QAE'?'linkAE':$('ver').value==='QAF'?'linkAF':'linkQ');return;
  }
  location.href='/compare?weapon='+encodeURIComponent($('one').value)+'&role='+encodeURIComponent(s)+(['PL','PK','PJ','PI','PH'].includes($('ver').value)&&(poles.has($('one').value)||$('one').value==='sword_2h')?'&view=link'+$('ver').value[1]:poles.has($('one').value)&&$('ver').value==='PG'?(reachStems.has($('one').value)?'&view=linkG':'&view=polish'):poles.has($('one').value)&&$('ver').value==='PF'?(reachStems.has($('one').value)?'&view=linkF':'&view=polish'):poles.has($('one').value)&&$('ver').value==='PE'?(reachStems.has($('one').value)?'&view=linkE':'&view=polish'):poles.has($('one').value)&&$('ver').value==='PD'?(reachStems.has($('one').value)?'&view=linkD':'&view=polish'):poles.has($('one').value)&&$('ver').value==='PC'?'&view=polish':poles.has($('one').value)&&$('ver').value==='PB'?'&view=chain':poles.has($('one').value)&&$('ver').value==='PA'?'&view=proto':$('ver').value==='R10'&&$('one').value==='sword_2h'?'&view=landing':$('ver').value==='R9'&&$('one').value==='sword_2h'?'&view=stance':$('ver').value==='R8'&&$('one').value==='sword_2h'?'&view=drive':$('ver').value==='R7'&&$('one').value==='sword_2h'?'&view=flow':$('ver').value==='R6'?'&view=library':$('ver').value==='R5'?'&view=grip':$('ver').value==='R4'?'&view=sequence':$('ver').value==='R3'?'&view=three':'');
 };
 // Retain each original event time and click handler. Separate coincident labels vertically.
 const ruler=$('ruler');
 function arrangeEvents(){
  if(!['PL','PK','PJ','PI','PH','PA','PB','PC','PD','PE','PF','PG'].includes($('ver').value)||state.mode!=='duel'){
   ruler.style.height='';
   return;
  }
  const right=[];
  const labels={low:'待機',run:'奔跑',walk:'步行',sneak:'潛行',crouch:'蹲姿',guard:'防禦'};
  for(const button of [...ruler.children].sort((a,b)=>parseFloat(a.style.left)-parseFloat(b.style.left))){
   const title=button.textContent.replace(/\b(low|run|walk|sneak|crouch|guard)\b/g,k=>labels[k]);
   if(title!==button.textContent)button.textContent=title;
   button.style.whiteSpace='nowrap';
   const w=button.offsetWidth,anchor=ruler.clientWidth*parseFloat(button.style.left)/100;
   const x=Math.min(Math.max(anchor-w/2,0),Math.max(0,ruler.clientWidth-w));
   let line=0;
   while(line<right.length&&right[line]+4>x)line++;
   right[line]=x+w;
   button.style.marginLeft=(x+w/2-anchor)+'px';
   button.style.top=20*line+'px';
  }
  ruler.style.height=Math.max(21,right.length*20+2)+'px';
 }
 new MutationObserver(arrangeEvents).observe(ruler,{childList:true});
 new ResizeObserver(arrangeEvents).observe(ruler);
 arrangeEvents();
 state.versions=true;
})().catch(fail);




