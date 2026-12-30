// Probe a mounted motion with one complete fit per tick. No snapshots or
// collision diagnostics run in the separate live performance window.
(()=>{
 const {tree,pairs}=sweep1230;
 const require=(ok,msg)=>{if(!ok)throw Error(msg)};
 const list=f=>Array.from({length:f.length/3},(_,i)=>i*3);
 function prepare(s,first){
  if(first)s.prev.set(s.now);
  for(const group of s.groups)group.refit(first);
 }
 function allocate(f,n){return {now:new Float64Array(n),prev:new Float64Array(n),f,groups:[]}}
 function skin(m,g){
  const s=m.skeleton;
  s.update();
  const w=m.geometry.attributes.skinWeight.array,k=m.geometry.attributes.skinIndex.array;
  const p=m.geometry.attributes.position.array,M=s.boneMatrices;
  if(!m.bindMatrix.equals(new THREE.Matrix4()))throw Error('Unexpected bind '+m.name);
  const tmp=g.prev;g.prev=g.now;g.now=tmp;
  const P=g.now;
  for(let i=0,h=0;i<p.length;i+=3,h+=4){
   const x=p[i],y=p[i+1],z=p[i+2];let a=0,b=0,c=0;
   for(let j=h;j<h+4;j++){
    const t=w[j];if(!t)continue;const r=16*k[j];
    a+=t*(M[r]*x+M[r+4]*y+M[r+8]*z+M[r+12]);
    b+=t*(M[r+1]*x+M[r+5]*y+M[r+9]*z+M[r+13]);
    c+=t*(M[r+2]*x+M[r+6]*y+M[r+10]*z+M[r+14]);
   }
   if(!Number.isFinite(a+b+c))throw Error('Nonfinite skin');
   P[i]=a;P[i+1]=b;P[i+2]=c;
  }
 }
 function anatomy(v,expected){
  const body=v.knees.mesh,g=body.geometry,s=body.skeleton;
  const X=v.knees.source.attributes.position.array;
  window.fitCoverage(body,false,false);
  const F=g.index.array.slice();
  require(g.drawRange.count===expected*3&&F.length===expected*3,'Incomplete skin');
  applyVisibility();
  const k=g.attributes.skinIndex.array,w=g.attributes.skinWeight.array;
  const m=allocate(F,X.length);m.now.set(X);
  const groups=new Map();
  for(let t=0;t<F.length;t+=3){
   const i=F[t]*4;let b=i;
   for(let h=i+1;h<i+4;h++)if(w[h]>w[b])b=h;
   const n=s.bones[k[b]].name,part=n.replace(/^(Right|Left)/,'');
   const key=part===n?(/Head|Neck/.test(n)?'Head':'Body'):n[0]+(/Arm|Leg|Foot/.test(part)?part:'Hand');
   if(!groups.has(key))groups.set(key,[]);
   groups.get(key).push(t);
  }
  for(const [key,ids] of groups){
   const group=tree(m,ids);m.groups.push(group);groups.set(key,group);
  }
  const tests=[];
  for(const [a,u] of groups)for(const [b,w] of groups){
   if(a>=b||(a==='Body'&&b==='Head'))continue;
   if(a[0]===b[0]&&['HandLowerArm','LowerArmUpperArm','LowerLegUpperLeg','FootLowerLeg'].includes(a.slice(1)+b.slice(1)))continue;
   const key=a+'-'+b;
   const fold=/^Body-[LR]UpperLeg$/.test(key)?(i,j)=>X[i+1]<1.01&&X[j+1]>.70:
    /^Body-[LR]UpperArm$/.test(key)?(i,j)=>Math.abs(X[j])<.213&&X[i+1]>1.235:null;
   tests.push([u,w,key,fold]);
  }
  let visible;
  return {groups,get visible(){return visible},step(first){
   if(first){
    const count=g.drawRange.count;
    require(count>0&&count<expected*3&&count%3===0,'Invalid visible body coverage '+count);
    const exposed={f:g.index.array.slice(0,count),prev:m.prev,now:m.now};
    visible=tree(exposed,list(exposed.f));
   }
   require(body===v.knees.mesh,'Skin changed');
   skin(body,m);prepare(m,first);
   require(visible.m.f.length===g.drawRange.count,'Changed coverage');
   visible.m.now=m.now;visible.m.prev=m.prev;visible.refit(first);
   const out={};
   for(const [u,w,key,fold] of tests)pairs(u,w,key,out,first,fold);
   return out;
  }};
 }
 function rig(v,expected){
  const body=anatomy(v,expected),objects=new Map(),acc=new Map();
  let current,first;
  function item(id,name,faces,n,fill){
   let m=objects.get(id);
   if(!m){
    const f=faces();m=allocate(f,n);m.name=name;objects.set(id,m);
    fill(m);m.groups.push(tree(m,list(f)));
   }else{
    require(m.now.length===n&&m.name===name,'Topology mismatch '+id);
    fill(m);
   }
   prepare(m,first);return m.groups[0];
  }
  const checkHands=(target,key,out,own,exposed=true)=>{
   if(exposed)pairs(body.visible,target,key,current.surface,first);
   for(const side of ['LHand','RHand']){
    if(own===side)continue;
    const hand=body.groups.get(side);
    if(hand)pairs(hand,target,side+'/'+key,out,first);
   }
  };
  window.receiveWebbing1230=(bands,wear,inverse)=>{
   function convert(group,index,prefix){
    const {ps,faces}=group.geometry,point=new THREE.Vector3();
    const name=group.name||'unnamed';
    return item(prefix+index,name,()=>Uint32Array.from(faces.flatMap(f=>f.ids)),3*ps.length,m=>{
     const old=m.prev;m.prev=m.now;m.now=old;
     for(let i=0;i<ps.length;i++)point.copy(ps[i]).applyMatrix4(inverse).toArray(m.now,3*i);
    });
   }
   const straps=bands.map((b,i)=>convert(b,i,'strap'));
   for(const [i,w] of wear.entries()){
    const garment=convert(w,i,'garment');
    const name=garment.m.name+'#'+i;
    for(const [j,strap] of straps.entries())pairs(strap,garment,strap.m.name+'#'+j+'/'+name,current.web,first);
    checkHands(garment,name,current.worn);
   }
   for(const [i,strap] of straps.entries())checkHands(strap,strap.m.name+'#'+i,current.worn);
   current.wear=wear.length;
  };
  return initial=>{
   first=initial;
   current={body:body.step(first),web:{},worn:{},surface:{},extra:0,gloves:0,exposed:body.visible.m.f.length/3};
   const info=window.webbing1230(v);
   require(info.bandCount===2&&info.padCount===2&&current.wear===info.wearCount,'Missing webbing');
   current.tracks=info.tracks;
   current.webHits=Object.fromEntries(Object.entries(info.results).map(([k,value])=>[k,value[0]]));
   v.clone.traverseVisible(m=>{
    if(!m.isSkinnedMesh||!m.geometry.drawRange.count||m===v.knees.mesh)return;
    const slot=m.userData.wardrobeSlot||m.parent?.userData?.wardrobeSlot;
    const hair=m.userData.reviewLayer==='hair'||m.parent?.userData?.reviewLayer==='hair';
    if(!hair&&!['bottoms','footwear','hat','ear','pack','hands'].includes(slot))return;
    const g=m.geometry,name=m.userData.name||m.name||slot||'hair';
    if(slot==='pack'&&/^(Shoulder harness|Shoulder strap|Harness pad|Shoulder pad)([.]|$)/.test(name))return;
    if(!g.index)return;
    const id='aux'+current.extra++;
    const group=item(id,name,()=>g.index.array.slice(g.drawRange.start,g.drawRange.start+g.drawRange.count),
      g.attributes.position.array.length,t=>skin(m,t));
    let own;
    if(slot==='hands'){
     let weight=0;
     const {skinWeight:w,skinIndex:k}=g.attributes;
     for(let i=0;i<w.array.length;i++)if(w.array[i]){
      const part=m.skeleton.bones[k.array[i]].name;
      weight+=w.array[i]*(part.startsWith('Left')?1:part.startsWith('Right')?-1:0);
     }
     own=weight>0?'LHand':'RHand';current.gloves++;
    }
    checkHands(group,name+'#'+id,current.worn,own,!hair&&slot!=='hands'&&slot!=='hat'&&slot!=='ear');
   });
   return current;
  };
 }
 window.scan1230=(name,style,expected,limit)=>{
  const original=window.freeze;
  try{
   window.freeze=false;
   const [id,c]=[...asset.actualClips].find(([,clip])=>clip.name===name);
   selectMotion(id);
   const v=views[0];
   require(v.clip===c&&v.bones.size===276&&state.layer==='dressed','Wrong actor '+name);
   delete v.transition;delete v.leadIn;
   for(const option of $('wardrobeSlot').options){
    const slot=option.value;
    asset.outfit.set(slot,asset.defaultOutfit.get(slot)==='off'?'off':style);
   }
   applyVisibility();
   require(asset.outfit.get('pack')===style,'Missing pack');
   const probe=rig(v,expected);
   v.mixer.stopAllAction();const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
   action.clampWhenFinished=true;action.reset().play();
   const n=Math.round(c.duration*30),rows=[];
   require(n>0&&Math.abs(c.duration*30-n)<.0001,'Timing drift');
   const wrap=!asset.cycles||asset.cycles.has(name);
   const recovery=wrap?0:2*recoverySeconds;
   const after=1+Math.ceil(recovery*30),shots={};
   let bodySeen=false,handSeen=false;
   for(let i=0;i<=Math.min(n+after,limit??Infinity);i++){
    const elapsed=i===n?c.duration:i*c.duration/n,begin=performance.now();
    if(asset.cycles)sampleMotion(v,elapsed);
    else{
     action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,elapsed));
    }
    const time=action.time;
    v.clone.updateMatrixWorld(true);
    window.fitFrame(v,elapsed);v.clone.updateMatrixWorld(true);
    require(!v.studioProp&&!v.studioPropId&&v.clip===c&&v.knees.mesh.lining1229?.visible,'Scope or mount drift');
    const fitMs=performance.now()-begin;
    const row=probe(i===0);
    row.wrists=['LeftHand','RightHand'].map(k=>v.bones.get(k).getWorldPosition(new THREE.Vector3()).toArray());
    rows.push({...row,i,elapsed,time,fitMs,ms:performance.now()-begin});
    if(window.capture1230){
     const hit=items=>Object.values(items).some(v=>v.at||v.sweep);
     const kinds=new Set();
     if(!bodySeen&&hit(row.body)){bodySeen=true;kinds.add('full');kinds.add('profile')}
     if(!handSeen&&hit(row.worn)){handSeen=true;kinds.add('front');kinds.add('hip')}
     if(i===Math.floor(n/3)){kinds.add('full');kinds.add('front');kinds.add('rear')}
     if(name==='chr_run'&&i%4===0){kinds.add('front');kinds.add('rear')}
     for(const kind of kinds)shots[i+'-'+kind]=window.capture1230(v,kind);
    }
    if(i%8===0)console.debug('scan1230',style,name,(i+1)+'/'+(n+after+1));
   }
   let peak=0,frame=0;
   for(let i=1;i<rows.length;i++)for(let band=0;band<2;band++){
    const before=rows[i-1].tracks[band],now=rows[i].tracks[band];
    for(let j=0;j<now.length;j++)for(let k=0;k<2;k++){
     const step=Math.hypot(...now[j][k].map((v,h)=>v-before[j][k][h]));
     if(step>peak){peak=step;frame=i}
    }
   }
   for(const row of rows)delete row.tracks;
   return {id,name,style,n,wrap,after,peak,frame,views:shots,rows};
  }finally{delete window.receiveWebbing1230;window.freeze=original}
 };
})();
