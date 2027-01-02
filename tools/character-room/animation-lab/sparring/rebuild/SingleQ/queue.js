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
