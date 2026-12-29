/* Offline rig test. The mounted room remains authoritative for overlay order and cloth. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
global.THREE=require('../../vendor/three.min.js');
global.window=global.self=global;
require('../../vendor/GLTFLoader.js');
const root=path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/motion418');
const src=fs.readFileSync(process.argv[2]||path.join(root,'studio.js'),'utf8');
const code=src.slice(src.indexOf(' const rollClips417='),src.indexOf(' clipTime=(view,elapsed)=>'));
const prop={value:'auto'},state={layer:'dressed'};
const smooth=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
const {pose,align}=Function('prop','state','rawTime','smooth',code+';return {pose:gearPose417,align:alignRoll417}')(prop,state,(v,t)=>t,smooth);
const glb=fs.readFileSync(path.join(root,'amemori_sumiha.glb'));
const size=glb.readUInt32LE(12),data=JSON.parse(glb.subarray(20,20+size));
const nodes=data.nodes.map(n=>{
 const b=new THREE.Bone();b.name=n.name;
 if(n.translation)b.position.fromArray(n.translation);
 if(n.rotation)b.quaternion.fromArray(n.rotation);
 return b;
});
const clone=new THREE.Group(),scene=new THREE.Scene();
data.nodes.forEach((n,i)=>{for(const j of n.children||[])nodes[i].add(nodes[j])});
for(const b of nodes)if(!b.parent&&b.children.length)clone.add(b);
const bones=new Map(nodes.map(b=>[b.name,b]));
const v={clone,scene,bones};
function read(i){
 const a=data.accessors[i],buffer=data.bufferViews[a.bufferView];
 assert.equal(a.componentType,5126);assert(!buffer.byteStride);
 return new Float32Array(glb.buffer,glb.byteOffset+28+size+(buffer.byteOffset||0)+(a.byteOffset||0),a.count*({VEC3:3,VEC4:4,SCALAR:1})[a.type]).slice();
}
(async()=>{
 const results=[],warnings=[],wrists={};
 for(const clip of data.animations){
  const id=clip.name;
  const tracks=clip.channels.filter(c=>['translation','rotation'].includes(c.target.path)).map(c=>{
   const b=nodes[c.target.node],s=clip.samplers[c.sampler],rot=c.target.path==='rotation';
   const track=new (rot?THREE.QuaternionKeyframeTrack:THREE.VectorKeyframeTrack)(b.name+(rot?'.quaternion':'.position'),read(s.input),read(s.output));
   return {name:track.name,values:track.values,sampler:track.createInterpolant(),object:rot?b.quaternion:b.position,times:track.times};
  });
  v.clip={name:id,tracks,duration:Math.max(...tracks.map(t=>t.times.at(-1)))};
  align(v.clip);align(v.clip);
  const saved=new Map(),save=b=>{if(!saved.has(b))saved.set(b,[b.position.clone(),b.quaternion.clone()])};
  function reset(){
   for(const [b,[p,q]] of saved){b.position.copy(p);b.quaternion.copy(q)}
   saved.clear();
  }
  let jump=0,last=[],gap=1,error=0,peak=0,previous=[],step=0;
  for(let j=0;j<Math.round(v.clip.duration*30);j++){
   reset();
   for(const tr of tracks)tr.object.fromArray(tr.sampler.evaluate(j/30));
   clone.updateMatrixWorld(true);
   pose(v,j/30,save);
   if(!v.gear417)break;
   if(!j)await new Promise(resolve=>setImmediate(resolve));
   const gear=v.gear417;
   error=Math.max(error,...gear.gaps);
   for(const {side,obj,gun,station,target} of gear.contacts){
    const wrist=bones.get(side+'Hand'),fore=bones.get(side+'LowerArm');
    const at=b=>b.getWorldPosition(new THREE.Vector3());
    const dist=at(wrist).sub(at(fore)).normalize();
    const q=wrist.getWorldQuaternion(new THREE.Quaternion());
    const deg=dist.angleTo(new THREE.Vector3(0,1,0).applyQuaternion(q))*180/Math.PI;
    const key=obj.name+' '+side;
    const r=wrists[key]??={max:0,sum:0,count:0,worst:''};
    r.sum+=deg;r.count++;
    if(deg>r.max){r.max=deg;r.worst=id+' '+j}
    const expected=new THREE.Vector3(0,gun?0:station,gun?station:0);
    obj.updateMatrixWorld(true);
    assert(obj.localToWorld(expected).distanceTo(target)<.0001,id+' station '+obj.name);
    if(gun)assert(new THREE.Vector3(0,0,1).applyQuaternion(obj.quaternion).z>.8,id+' muzzle');
   }
   for(const m of gear.items){
    const tail={Greatsword:-.35,GreataxeHammer:-.18,MagicStaff:-.61,Spear:-.84,
     Scythe:-.76,WarBanner:-.88,HeavyCrossbow:-.16,HarpoonGun:-.182}[m.name];
    if(!tail)continue;
    const dir=new THREE.Vector3(0,1,0).applyQuaternion(m.quaternion);
    for(const [key,r] of [['Hips',.14],['Spine',.13],['Chest',.14],['UpperChest',.14],['Neck',.095],['Head',.13]]){
     const d=m.position.clone().sub(bones.get(key).getWorldPosition(new THREE.Vector3()));
     d.addScaledVector(dir,Math.max(tail,-d.dot(dir)));
     gap=Math.min(gap,d.length()-r);
    }
   }
   for(const m of gear.items)assert(m.children.length&&new THREE.Box3().setFromObject(m).isEmpty()===false,id);
   for(const [i,side] of ['Right','Left'].entries()){
    const hand=bones.get(side+'Hand');
    const pos=hand.getWorldPosition(new THREE.Vector3());
    if(last[i])jump=Math.max(jump,pos.distanceTo(last[i]));
    last[i]=pos;
    const q=hand.getWorldQuaternion(new THREE.Quaternion());
    const delta=previous[i]?.angleTo(q)||0;
    if(delta>1.4)console.log(id,i,j,delta);if(delta>peak){peak=delta;step=j}
    previous[i]=q;
    assert(Number.isFinite(q.w)&&Math.abs(q.length()-1)<.001,id);
   }
  }
  reset();
  if(v.gear417){
   results.push(id);
   assert(jump<.145,id+' jump '+jump);
   if(gap<0||error>.0005||peak>1.4)warnings.push([id,+(error*1000).toFixed(2),Math.round(peak*180/Math.PI),step,Math.round(gap*1000)]);
   prop.value='off';pose(v,0,save);assert(!v.gear417&&scene.children.length===0);prop.value='auto';
  }
 }
 for(const [k,r] of Object.entries(wrists))console.log(k,Math.round(r.sum/r.count),Math.round(r.max),r.worst);
 console.log('Equipped',results.length,'review [clip, mm, wrist degrees, tick, trunk margin mm]',warnings);
 assert.equal(results.length,88);assert.deepEqual(warnings,[]);
})().catch(e=>{console.error(e);process.exitCode=1});
