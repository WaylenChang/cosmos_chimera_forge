// Fixed 120 Hz planning. No wall-clock state affects a seek or a replay.
const clip01=x=>Math.max(0,Math.min(1,x));
const smooth=x=>(x=clip01(x),x*x*(3-2*x));
const lerp=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
function sample(v,u,times){
 let i=0;
 if(times){
  while(i<times.length-2 && times[i+1]<u)i++;
  return lerp(v[i],v[i+1],clip01((u-times[i])/(times[i+1]-times[i])));
 }
 u=clip01(u)*(v.length-1);i=Math.min(v.length-2,Math.floor(u));
 return lerp(v[i],v[i+1],u-i);
}
const terms={idle:'待機',attack:'攻擊',follow:'追擊',guard:'警戒',block:'格擋',parry:'彈反',evade:'閃避',hit:'受擊',run:'奔跑',jab:'刺拳',cross:'後手直拳',miss:'落空'};
function plan(a,b,strategy,gap,offset,boxing=false,inputs=[]){
 const sequence=boxing&&a.stem==='unarmed'?['jab','cross']:['attack','follow'];
 const ev=a.clips[sequence[0]].event,shot=ev.mode==='shot';
 const distance=Math.max(.56,(shot?3.85:a.stem==='sling_whirl'?2.96:ev.reach+.04)+gap);
 const A=-distance/2,B=-A,turns=[],moves=[[],[]],flags=[];
 const wishes={manual:['idle','idle'],mixed:['block','evade'],steady:['block','block'],counter:['parry','block'],roll:['evade','guard'],open:['idle','idle']}[strategy];
 function add(side,role,start){
  const list=moves[side],prev=list.at(-1),c=(side?b:a).clips[role];
  const origin=prev?prev.origin+prev.c.travel:0;
  const m={role,c,start,end:start+c.duration,origin};
  list.push(m);return m;
 }
 // Shorten only the approach translation. Move all joints, the working end and the prop together.
 function cut(m,t){
  if(!m.shortening)return 0;
  const u=t-m.start;
  const dz=sample(m.c.hips,u,m.c.event.times)[2];
  return m.shortening*smooth(dz/m.c.travel);
 }
 function pose(side,t){
  const idle=side&&!['open','manual'].includes(strategy)?'guard':'idle',c=(side?b:a).clips;
  const base=side?B+(turns[0]?.push||0)*smooth((t-(turns[0]?.time||0))/.32):A,sign=side?-1:1;
  let z=0;
  for(const m of moves[side]){
   if(t<m.start)break;
   if(t<=m.end){
    const u=t-m.start,r=m.c.duration;
    const w=smooth(Math.min(u,r-u)/Math.min(.125,r*.18));
    const after=u>r/2?m.c.travel:0;
    const hips=lerp(c[idle].hips[0],m.c.event.times?sample(m.c.hips,u,m.c.event.times):sample(m.c.hips,u/r),w);
    z=m.origin+(1-w)*after-cut(m,t);
    return {x:base+sign*z,root:base+sign*(z+hips[2]),h:hips[1],z:-sign*hips[0],role:m.role,t:u,w,idle};
   }
   z=m.origin+m.c.travel-(m.shortening||0);
  }
  return {x:base+sign*z,root:base+sign*z,h:c[idle].hips[0][1],z:0,role:idle,t:t%c[idle].duration,w:1,idle};
 }
 let next=.36;
 for(const [idx,role] of sequence.entries()){
  const m=add(0,role,next),e=m.c.event,release=m.start+e.at;
  const origin=A+m.origin;
  if(role==='follow'&&e.mode==='melee'&&m.c.travel>.25){
   const furthest=Math.max(...m.c.hips.map(v=>v[2]));
   const room=pose(1,m.start).root-origin;
   const near=Math.min(e.base[e.tick][2],e.reach-.12);
   m.shortening=Math.min(m.c.travel*.85,Math.max(0,furthest+.48-room,near+.09-room));
  }
  const world=(q,t=release)=>[origin+q[2]-cut(m,t),q[1],-q[0]];
  const muzzle=world(e.trajectory[e.tick]),arc=a.stem.includes('arc');
  const flight=shot?Math.max(.12,(B-muzzle[0])/(arc?5.8:13)):0;
  const at=release+flight;
  const cmd=strategy==='manual'?inputs[idx]:null;
  let desired=cmd?.role||wishes[idx],response;
  const def=()=>moves[1].at(-1);
  if(['block','parry','evade'].includes(desired)){
   const lead={block:.52,parry:.49,evade:.60}[desired];
   response=add(1,desired,Math.max(0,def()?.end||0,cmd?.t??(at-lead+offset)));
  }
  function path(t){
   if(shot){
    if(t<release || t>at+.15)return null;
    const q=(t-release)/flight;
    const p=lerp(muzzle,[B,1.025,0],q);
    if(arc)p[1]+=2.8*q*(1-q);
    return [p,p];
   }
   const u=t-m.start;
   if(u<0||u>m.c.duration||Math.abs(t-at)>.34)return null;
   return [world(sample(e.trajectory,u,e.times),t),world(sample(e.base,u,e.times),t)];
  }
  let outcome='miss',point=null,time=at,threat=false;
  // Capsule around moving pelvis and thorax. A blade has length. Throws use only the working end.
  const end=at+(shot?.15:.34);
  outer:for(let j=Math.floor((shot?release:at-.34)*120);j<=end*120;j++){
   const t=j/120,p=path(t);
   if(!p)continue;
   const d=pose(1,t);
   const elapsed=response?t-response.start:-1;
   const ready=elapsed>=.16&&elapsed<=.88;
   for(let f=0;f<=16;f++){
    const v=lerp(p[0],p[1],f/16);
    const r=(ready&&['parry','block'].includes(desired))?.46:.305;
    if(Math.hypot(v[0]-B,v[2],Math.max(0,.32-v[1],v[1]-1.39))<.305)threat=true;
    const dy=Math.max(0,d.h-.47-v[1],v[1]-d.h-.59);
    if(Math.hypot(v[0]-d.root,v[2]-d.z,dy)>r)continue;
    outcome=ready&&desired==='block'?'block':desired==='parry'&&elapsed>=.285&&elapsed<=.605?'parry':
     (d.role==='evade'&&d.t>.18&&d.t<1.07)?'evade':'hit';
    time=t;point=v;break outer;
   }
  }
  if(!point&&threat&&pose(1,at).role==='evade'&&pose(1,at).t>.18)outcome='evade';
  if(outcome==='hit'){
   if(response)moves[1].pop();
   if(def()&&def().end>time)def().end=time;
   add(1,'hit',time);
  }
  const freeze={miss:0,evade:0,block:.065,parry:.10,hit:.08}[outcome];
  const push=idx===0&&e.mode==='melee'&&!boxing?({hit:.32,block:.20,parry:.09}[outcome]||0):0;
  turns.push({role,at,release,path,time,outcome,point,freeze,shot,push});
  flags.push({t:m.start,name:terms[role]},{t:time,name:terms[outcome]});
  next=Math.max(m.end+.10,(def()?.end||0)+.05);
 }
 const end=Math.max(...moves.flat().map(m=>m.end))+.34;
 let pause=0;
 const wall=t=>t+turns.reduce((n,v)=>n+(v.time<t?v.freeze:0),0);
 for(const f of flags)f.t=wall(f.t);
 for(const v of turns){v.wall=v.time+pause;pause+=v.freeze}
 function tick(w){
  const t=w-turns.reduce((n,v)=>n+Math.min(v.freeze,Math.max(0,w-v.wall)),0);
  return {t,left:pose(0,t),right:pose(1,t)};
 }
 return {tick,flags,turns,distance,moves,duration:end+pause};
}
if(typeof module!=='undefined')module.exports={plan};

