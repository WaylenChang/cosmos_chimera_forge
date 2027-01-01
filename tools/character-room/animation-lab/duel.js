// All timing is in simulation seconds. Hits resolve once, at the active frame.
function duelRound(mode,emit,random=Math.random){
 const actor=(x,face)=>({x,z:0,face,hp:100,state:'idle',age:0,length:0,serial:0,v:0});
 const hero=actor(-.92,1),enemy=actor(.92,-1);
 let delay=.85,buffer='',ttl=0,chain=0,grace=0,bonus=0,time=0,stop=0,over='';
 const distance=()=>Math.hypot(hero.x-enemy.x,hero.z-enemy.z);
 function enter(a,state,length=0){
  Object.assign(a,{state,length,age:0,serial:a.serial+1,resolved:false});
 }
 function move(a,x,z){
  a.x=Math.max(-3.6,Math.min(3.6,a.x+x));
  a.z=Math.max(-1.65,Math.min(1.65,a.z+z));
 }
 function attack(a,n){
  const [wind,length,damage,reach]=[[.18,.48,9,1.62],[.21,.53,12,1.7],[.34,.72,19,1.9],[.42,.84,24,1.96],[.13,.53,32,2.1],[.69,1.17,14,1.72],[.92,1.5,23,1.92]][n];
  enter(a,'strike',length);
  Object.assign(a,{n,wind,damage,reach,face:a===hero?1:-1});
  if(a===enemy)emit('warn',n===6?'重斬蓄力':'橫斬起手',a);
 }
 function impact(a,b){
  a.resolved=true;
  if(distance()>a.reach||Math.abs(a.z-b.z)>.78){emit('miss','落空',a);return}
  if(b.state==='roll'&&b.age>=.035&&b.age<.36){emit('evade','閃避成功',b);return}
  if(b.state==='parry'&&b.age<=.22){
   enter(a,'stun',1.16);enter(b,'idle');bonus=.95;stop=.105;
   emit('parry','完美彈反 · J 反擊',b);return;
  }
  b.hp=Math.max(0,b.hp-a.damage);
  b.v=a.face*(a.damage>=18?4.2:1.6);
  if(a===hero){chain=grace>0?chain+1:1;grace=1.02}
  else {chain=0;grace=0;buffer=''}
  enter(b,b.hp?'hurt':'down',b.hp?(a.damage>=18?.48:.29):1.4);
  stop=a.damage>=18?.095:.057;
  emit('hit',(a===hero?'命中 ':'受擊 ')+a.damage,b,a.damage);
  if(!b.hp)over=a===hero?'勝利':'落敗';
 }
 function step(dt,keys){
  if(stop>0){stop-=dt;return}
  if(over){for(const a of [hero,enemy])a.age=Math.min(a.age+dt,a.length);return}
  time+=dt;grace-=dt;bonus-=dt;ttl-=dt;
  if(ttl<=0)buffer='';
  for(const a of [hero,enemy]){
   a.age+=dt;move(a,a.v*dt,0);a.v*=Math.exp(-10*dt);
   if(a.length&&a.age>=a.length)enter(a,'idle');
  }
  const dx=+keys.has('KeyD')-keys.has('KeyA'),dz=+keys.has('KeyS')-keys.has('KeyW');
  const free=a=>a.state==='idle'||a.state==='run';
  const cancel=hero.state==='strike'&&hero.age>hero.wind+.065;
  if(buffer&&(free(hero)||cancel)){
   const k=buffer;
   if(k==='Space'){
    enter(hero,'roll',.55);
    const m=Math.hypot(dx,dz)||1;
    hero.dx=(dx||(!dz?-1:0))/m;hero.dz=dz/m;
   }else if(k==='KeyL')enter(hero,'parry',.52);
   else if(!cancel||hero.n<2||k==="KeyK"&&hero.n===2){
    attack(hero,bonus>0?4:k==='KeyK'?3:cancel?hero.n+1:0);bonus=0;
   }
   if(hero.age===0)buffer='';
  }
  if(free(hero)){
   const m=Math.hypot(dx,dz),next=m?'run':'idle';
   if(next!==hero.state)enter(hero,next);
   if(m)move(hero,dx/m*dt*2.65,dz/m*dt*2.65);
  }
  if(hero.state==='roll') {
   const speed=4.85*Math.sin(Math.PI*hero.age/.55);
   move(hero,hero.dx*dt*speed,hero.dz*dt*speed);
  }
  if(free(enemy)&&mode!=='dummy'){
   delay-=dt;
   const d=distance(),chase=d>1.43||Math.abs(hero.z-enemy.z)>.32;
   if(chase){
    if(enemy.state!=='run')enter(enemy,'run');
    move(enemy,(hero.x-enemy.x)/d*dt*1.6,(hero.z-enemy.z)/d*dt*1.6);
   }else if(delay<=0){
    attack(enemy,mode==='fight'&&random()<.4?6:5);
    delay=mode==='fight'?.27+random()*.62:1.1;
   }else if(enemy.state!=='idle')enter(enemy,'idle');
  }
  for(const a of [hero,enemy]){
   if(a.state!=='strike')continue;
   if(a.age<a.wind)move(a,a.face*dt*(a.n===3||a.n===4?.64:.38)/a.wind,0);
   if(!a.resolved&&a.age>=a.wind)impact(a,a===hero?enemy:hero);
  }
  if(enemy.x-hero.x<.64){
   const mid=Math.min(3.28,Math.max(-3.28,(hero.x+enemy.x)/2));
   hero.x=mid-.32;enemy.x=mid+.32;
  }
 }
 return {hero,enemy,step,distance,press(k){buffer=k;ttl=.27},
  get freeze(){return stop>0},get chain(){return grace>0?chain:0},get bonus(){return bonus},
  get over(){return over},get time(){return time}};
}
function createDuel(){
 const route=()=>{if(location.hash==='#duel')activate(4)};
 window.addEventListener('hashchange',route);
 queueMicrotask(route);
 const host=document.createElement('section');
 host.id='duel';host.hidden=true;document.body.append(host);
 host.innerHTML=`<style>
 #tabs39{grid-template-columns:repeat(5,minmax(0,1fr))!important}
 #duel{position:fixed;inset:0;z-index:99999;background:#0b1621;color:#edf7ff;font:14px system-ui;isolation:isolate;user-select:none}
 #duel *{box-sizing:border-box}#duel canvas{position:absolute;inset:0;width:100%;height:100%;z-index:-1}
 #duel button,#duel select{width:auto!important;height:auto!important;white-space:nowrap;cursor:pointer;background:#142635ed;border:1px solid #40576a;color:inherit;padding:8px 13px;border-radius:7px;font:inherit;touch-action:none}
 #duel button:hover,#duel button:active,#duel button.on{color:#10212c;background:#85f1d1}
 #duel header,#duel footer,#duel .duo{display:flex;align-items:center;gap:8px}
 #duel header{padding:12px 3%;background:#091623de;border-bottom:1px solid #354652}
 #duel header button,#duel footer button{display:inline-flex;align-items:center;justify-content:center}
 #duel header b{margin-right:auto;letter-spacing:.1em}
 #duel .duo{margin:14px 4%;justify-content:space-between}
 #duel .fighter{width:40%;font-weight:700;text-shadow:0 1px 4px black}
 #duel .fighter:last-child{text-align:right}
 #duel .life{height:11px;background:#462e37;border:1px solid #51616c;margin:6px 0;border-radius:2px}
 #duel .life i{display:block;height:100%;background:#76efd0}
 #duel .fighter:last-child i{background:#ff886e;margin-left:auto}
 #duel .fighter small{font-weight:500;color:#d3e4ef}
 #duel .timing{height:4px;background:#122735;overflow:hidden;margin:4px 0}
 #duel .timing i{display:block;height:100%;background:#ff9369}
 #duel .signal{position:absolute;top:27%;width:100%;text-align:center;font-weight:800;font-size:clamp(17px,2vw,32px);text-shadow:0 2px 6px #000;pointer-events:none}
 #duel .chain{position:absolute;left:5%;top:37%;font-size:25px;font-weight:bold;color:#88f7d6}
 #duel footer{position:absolute;bottom:0;width:100%;justify-content:center;flex-wrap:wrap;padding:14px 2%;background:linear-gradient(transparent,#071420 42%)}
 #duel footer small{flex-basis:100%;text-align:center;color:#c2d2e0}
 #duel .clock{font-variant-numeric:tabular-nums;text-align:center}
 #duel .burst{position:absolute;pointer-events:none;font:bold 32px system-ui;text-shadow:0 2px 5px #111}
 @media(max-width:800px),(max-height:580px){#duel{font-size:12px}#duel header,#duel footer{gap:4px;padding:5px}#duel button,#duel select{padding:6px}#duel .duo{margin:6px 3%}#duel .signal{top:23%}}
 </style>
 <header><b>對戰演練</b><select aria-label="對手模式"><option value="fight">自由對戰</option><option value="timing">彈反練習</option><option value="dummy">連段木樁</option></select>
 <button data-op="pause">暫停 P</button><button data-op="reset">重來 R</button><button data-op="exit">返回試裝台 ✕</button></header>
 <div class="duo"><div class="fighter">雨森　<span></span><div class="life"><i></i></div><small></small></div><div class="clock"></div><div class="fighter">赤影　<span></span><div class="life"><i></i></div><div class="timing"><i></i></div><small></small></div></div>
 <div class="signal"></div><div class="chain"></div>
 <footer><small>WASD 移動　·　連按 J 三連斬，接 K 重擊　·　敵人出手前亮金時按 L，再按 J 反擊</small>
 ${Object.entries({KeyA:'←',KeyW:'↑',KeyS:'↓',KeyD:'→',KeyJ:'J 輕斬',KeyK:'K 重擊',Space:'空白 閃避',KeyL:'L 彈反'}).map(([k,v])=>'<button data-key="'+k+'">'+v+'</button>').join('')}</footer>`;
 const q=s=>host.querySelector(s),keys=new Set(),mode=q('select'),signal=q('.signal');
 let ready=false,game,paused,oldFreeze,handle,prev,lag,world,paint,cam,actors,source,ac,notice='',until=0,shake=0,open=false,token=0,prior=0;
 let T,V;
 function sound(freq,seconds,vol=.08){
  if(!ac)return;
  const o=ac.createOscillator(),g=ac.createGain(),t=ac.currentTime;
  o.type='triangle';o.frequency.setValueAtTime(freq,t);o.frequency.exponentialRampToValueAtTime(freq*.35,t+seconds);
  g.gain.setValueAtTime(vol,t);g.gain.exponentialRampToValueAtTime(.0001,t+seconds);
  o.connect(g).connect(ac.destination);o.start();o.stop(t+seconds);
 }
 function event(type,text,target,power){
  const gold=type==='parry',hit=type==='hit';
  if(hit||gold){
   shake=gold?.075:power*.003;
   sound(gold?1450:135,.17,.22);sound(gold?2240:61,.28,.16);
   const pos=new V(target.x,1.26,target.z).project(cam);
   const node=document.createElement('div');node.className='burst';node.textContent=gold?'✦':'−'+power;
   node.style.cssText='left:'+((pos.x+1)*50)+'%;top:'+((1-pos.y)*50)+'%;color:'+(gold?'#ffdc6e':target===game.hero?'#ff927d':'#fff');
   host.append(node);node.animate([{transform:'scale(1.4)'},{transform:'translateY(-55px)',opacity:0}],{duration:550}).onfinish=()=>node.remove();
   for(let i=0;i<11;i++){
    const spark=document.createElement('i'),a=i*2.4;
    spark.style.cssText='position:absolute;width:3px;height:3px;background:#ffdc78;left:'+node.style.left+';top:'+node.style.top;
    host.append(spark);spark.animate([{transform:'none'},{transform:'translate('+Math.cos(a)*72+'px,'+Math.sin(a)*62+'px)',opacity:0}],{duration:240}).onfinish=()=>spark.remove();
   }
  }else if(type==='warn')sound(340,.14);
  notice=text;until=performance.now()+470;
 }
 function ring(r,w,color,opacity=1){
  const o=new T.Mesh(new T.RingGeometry(r-w,r,96),new T.MeshBasicMaterial({color,transparent:true,opacity,depthWrite:false}));
  o.rotation.x=-Math.PI/2;o.position.y=.006;world.add(o);return o;
 }
 function build(){
  world=new T.Scene();world.background=new T.Color(0x102232);world.fog=new T.FogExp2(0x132e40,.056);
  cam=new T.PerspectiveCamera(35,1,.05,60);
  paint=new T.WebGLRenderer({antialias:true,alpha:false});paint.outputEncoding=T.sRGBEncoding;
  host.append(paint.domElement);
  world.add(new T.HemisphereLight(0xfffaff,0x9db7d2,.95));
  const sun=new T.DirectionalLight(0xffecd7,.95);sun.position.set(3,6,4);world.add(sun);
  const rim=new T.DirectionalLight(0x90daff,1.16);rim.position.set(-2,3,-4);world.add(rim);
  const floor=new T.Mesh(new T.PlaneGeometry(70,70),new T.MeshStandardMaterial({color:0x08111b,roughness:.89}));
  floor.rotation.x=-Math.PI/2;world.add(floor);
  const grid=new T.GridHelper(32,32,0x60858f,0x34505e);grid.position.y=.002;world.add(grid);
  for(const r of [1.25,2.5,3.91,4])ring(r,.018,0x71989d,.65);
  for(let i=-10;i<=10;i++){
   const post=new T.Mesh(new T.BoxGeometry(.11,2.8,.11),new T.MeshStandardMaterial({color:0x284353}));
   post.position.set(i*1.2,1.4,-5.5);world.add(post);
   const strip=new T.Mesh(new T.BoxGeometry(.04,1.55,.04),new T.MeshBasicMaterial({color:i<0?0x49cdbb:0xef8059}));
   strip.position.set(i*1.2,1.6,-5.43);world.add(strip);
  }
 }
 function fighter(rival,blade,shield){
  const {clone,nodes}=cloneRig(asset.model,asset.meshInfo),body=new T.Group();
  body.add(clone);world.add(body);
  asset.meshInfo.forEach(({mesh},i)=>{
   const m=nodes.get(mesh),ref=views[0].meshes[i].mesh;
   for(let x=ref;x&&x!==views[0].clone;x=x.parent)if(!x.visible)m.visible=false;
   if(rival){
    m.material=m.material.clone();
    m.material.color.multiply(new T.Color(0xff7466));m.material.emissive?.setHex(0x300606);
   }
  });
  const mixer=new T.AnimationMixer(clone),clips=new Map([...asset.actualClips.values()].map(c=>[c.name.slice(4),c]));
  const foot=ring(.43,.028,rival?0xff7858:0x71efd3);
  const shadow=ring(.4,.4,0x07101b,.58);
  const mount=(model,size)=>{
   const group=new T.Group(),obj=model.clone(true),box=new T.Box3().setFromObject(obj),dim=box.getSize(new V());
   obj.position.sub(box.getCenter(new V()));group.scale.setScalar(size/Math.max(dim.x,dim.y,dim.z));group.add(obj);world.add(group);return group;
  };
  const sword=mount(blade,1.06),guard=mount(shield,.56);
  const bones=new Map();clone.traverse(o=>{if(o.isBone)bones.set(o.name,o)});
  const bone=name=>bones.get(name);
  const trailGeo=new T.BufferGeometry(),trailArray=new Float32Array(9*6);
  trailGeo.setAttribute('position',new T.BufferAttribute(trailArray,3));
  const faces=[];
  for(let i=0;i<16;i+=2)faces.push(i,i+1,i+2,i+2,i+1,i+3);
  trailGeo.setIndex(faces);
  const trail=new T.Mesh(trailGeo,new T.MeshBasicMaterial({color:rival?0xff6135:0x72ffd2,side:T.DoubleSide,transparent:true,opacity:.32,depthWrite:false,blending:T.AdditiveBlending}));
  trail.frustumCulled=false;world.add(trail);
  let samples=0;
  const point=name=>new V().setFromMatrixPosition(bone(name).matrixWorld);
  let last=-1,action;
  function draw(a,dt){
   const strike=a.state==='strike';
   if(last!==a.serial){
    const id=strike?['front','sweep','dash','dash','front','sweep','front'][a.n]:null;
    const name=strike?'atk_sword_1h_'+id:({idle:'wpn_sword_1h_idle',run:'adv_sword_1h_run',roll:'roll_dodge_backward',parry:'perfect_block',hurt:'hit_sword_1h_front',stun:'hit_sword_1h_front',down:'defeated'})[a.state];
    const next=mixer.clipAction(clips.get(name));
    if(action&&action!==next)action.fadeOut(.075);
    action=next.reset().setLoop(a.length?T.LoopOnce:T.LoopRepeat,Infinity);
    action.clampWhenFinished=true;action.timeScale=0;action.fadeIn(last<0?.001:.075).play();
    if(strike&&!rival)sound(410,.08,.035);
    last=a.serial;
   }
   const duration=action.getClip().duration;
   const phase=strike?(a.age<a.wind?.48*a.age/a.wind:.48+.52*(a.age-a.wind)/(a.length-a.wind)):a.age/a.length;
   action.time=a.length?Math.min(.9999,phase)*duration:a.age%duration;
   mixer.update(dt);
   body.rotation.y=a.face*Math.PI/2;
   const hips=bone('Hips');clone.position.set(-hips.position.x,0,-hips.position.z);
   body.position.set(a.x,0,a.z);body.updateMatrixWorld(true);
   const base=point('RightLittleProximal'),tip=point('RightIndexProximal'),axis=tip.clone().sub(base).normalize();
   sword.position.copy(base.lerp(tip,.5)).addScaledVector(axis,.37);
   sword.quaternion.setFromUnitVectors(new V(0,1,0),axis);
   trail.visible=strike&&Math.abs(a.age-a.wind)<.16;
   if(!trail.visible)samples=0;
   else if(dt>0){
    trailArray.copyWithin(6,0);
    sword.position.clone().addScaledVector(axis,.53).toArray(trailArray,0);
    sword.position.clone().addScaledVector(axis,-.06).toArray(trailArray,3);
    trailGeo.attributes.position.needsUpdate=true;
    samples=Math.min(9,samples+1);
    trailGeo.setDrawRange(0,6*(samples-1));
   }
   guard.position.copy(point('LeftMiddleProximal'));guard.position.x+=a.face*.08;
   guard.rotation.set(0,a.face*1.23,Math.PI/2);
   shadow.position.set(a.x,.005,a.z);foot.position.set(a.x,.009,a.z);
   foot.material.color.setHex(rival?(strike&&a.wind-a.age<.22&&a.age<a.wind?0xffdf57:0xff7858):a.state==='parry'?0xffdf57:0x71efd3);
  }
  draw.invalidate=()=>{last=-1;mixer.stopAllAction();action=null};
  return draw;
 }
 function frame(now){
  if(!open)return;
  const real=Math.min(.12,Math.max(0,(now-prev)/1000));prev=now;
  if(!paused&&!ready){
   lag+=real;
   while(lag>=1/120){game.step(1/120,keys);lag-=1/120}
  }
  const {hero:h,enemy:e}=game,w=host.clientWidth,height=host.clientHeight;
  if(paint.domElement.width!==w||paint.domElement.height!==height)paint.setSize(w,height,false);
  const center=(h.x+e.x)/2,depth=(h.z+e.z)/2;
  cam.aspect=w/height;cam.updateProjectionMatrix();
  const dist=Math.max(5.15,(game.distance()+2.5)/(.57*cam.aspect));
  cam.position.set(center+shake*(Math.random()-.5),1.1+dist*.28,depth+dist);
  cam.lookAt(center,.87,depth);shake*=Math.exp(-real*15);
  actors.forEach((draw,i)=>draw(i?e:h,paused||game.freeze?0:real));
  paint.render(world,cam);
  const states={idle:'待機',run:'移動',parry:'彈反',roll:'閃避',hurt:'受擊',stun:'破綻',down:'倒地'};
  host.querySelectorAll('.fighter').forEach((bar,i)=>{
   const a=i?e:h;
   bar.querySelector('span').textContent=a.hp+' / 100';
   bar.querySelector('i').style.width=a.hp+'%';
   bar.querySelector('small').textContent=states[a.state]||['起手斬','橫斬','突進終結','重斬','反擊','橫斬','重斬'][a.n];
  });
  const left=e.state==='strike'?e.wind-e.age:-1;
  const gauge=q('.timing i');
  gauge.style.width=(left>0?100*(1-left/e.wind):0)+'%';
  gauge.style.background=left>0&&left<=.22?'#ffdf57':'#ff8057';
  signal.style.color=left>0&&left<=.22||game.bonus>0?'#ffdf71':left>0?'#ff9b78':'#fff';
  signal.textContent=ready?'移動或出招開始':paused?'已暫停 · P 繼續':game.over?game.over+' · R 再戰':left>0?(left<=.22?'彈反！ L':'敵方蓄力　'+left.toFixed(2)):now<until?notice:game.bonus>0?'J 反擊':'';
  q('.clock').innerText=game.time.toFixed(1)+' s\n'+game.distance().toFixed(2)+' m';
  q('.chain').textContent=game.chain>1?game.chain+' 連擊':'';
  handle=requestAnimationFrame(frame);
 }
 function reset(){
  ready=true;game=duelRound(mode.value,event);keys.clear();lag=until=shake=0;prev=performance.now();paused=false;
  q('[data-op=pause]').textContent='開始 P';
  if(actors)actors.forEach(a=>a.invalidate());
 }
 function pause(){
  if(ready){ready=false;q('[data-op=pause]').textContent='暫停 P';return}
  paused=!paused;keys.clear();q('[data-op=pause]').textContent=paused?'繼續 P':'暫停 P';
 }
 function press(code){
  if(!actors||!game)return;
  if(code==='KeyR'){reset();return}
  if(code==='KeyP'){pause();return}
  if(paused||game.over)return;
  if(ready)q('[data-op=pause]').textContent='暫停 P';
  ready=false;keys.add(code);
  if(['Space','KeyJ','KeyK','KeyL'].includes(code))game.press(code);
 }
 function unlock(){
  if(!window.AudioContext)return;
  ac??=new AudioContext();if(ac.state==='suspended')ac.resume();
 }
 for(const b of host.querySelectorAll('[data-key]')){
  const k=b.dataset.key;
  b.onpointerdown=e=>{e.preventDefault();unlock();b.setPointerCapture(e.pointerId);press(k)};
  b.onlostpointercapture=()=>keys.delete(k);
 }
 function keyboard(e){
  if(!open||e.ctrlKey||e.metaKey||e.altKey)return;
  if(!/^(Key[WASDJKLPR]|Space|Escape)$/.test(e.code))return;
  if(e.target===mode&&e.code==='Space')return;
  e.preventDefault();e.stopImmediatePropagation();
  if(e.type==='keyup'){keys.delete(e.code);return}
  if(e.repeat)return;
  if(e.code==='Escape'){activate(prior);return}
  unlock();press(e.code);
 }
 window.addEventListener('keydown',keyboard,true);window.addEventListener('keyup',keyboard,true);
 window.addEventListener('blur',()=>{if(open&&actors&&game&&!paused&&!ready&&!game.over)pause()});
 q('[data-op=exit]').onclick=()=>activate(prior);
 q('[data-op=reset]').onclick=()=>{if(actors)reset()};
 q('[data-op=pause]').onclick=()=>{if(actors)pause()};
 mode.onchange=()=>{mode.blur();if(actors)reset()};
 return async index=>{
  if(index!==4){
   if(open){if(location.hash==='#duel')history.replaceState(null,'',location.pathname+location.search);open=false;token++;cancelAnimationFrame(handle);keys.clear();host.hidden=true;window.freeze=oldFreeze}
   prior=index;return;
  }
  if(open)return;
  open=true;const id=++token;host.hidden=false;oldFreeze=window.freeze;
  signal.textContent='準備雨森與對手…';
  try{
   const deadline=performance.now()+90000;
   while(open&&id===token&&(!asset?.actualClips?.size||!views[0]?.meshes?.length||typeof agLoader==='undefined')){
    if(performance.now()>deadline)throw Error('角色載入逾時，請返回確認模型');
    await new Promise(r=>setTimeout(r,100));
   }
   if(!open||id!==token)return;
   T=THREE;V=T.Vector3;
   if(!asset.model.getObjectByName('RightLittleProximal'))throw Error('此角色缺少對戰手部骨架');
   const gear=await Promise.all(['Sword','Shield'].map(name=>{
    if(!agCache.has(name))agCache.set(name,agLoader().loadAsync('/ag03/'+name+'.glb'));
    return agCache.get(name);
   }));

   if(!open||id!==token)return;
   window.freeze=true;
   if(!paint)build();
   else if(source!==asset){paint.dispose();paint.domElement.remove();build()}
   if(source!==asset){
    actors=[false,true].map(r=>fighter(r,gear[0].scene,gear[1].scene));source=asset;
   }
   reset();prev-=16;frame(performance.now());
  }catch(err){signal.textContent='無法啟動對戰 · '+err.message;console.error(err)}
 };
}
