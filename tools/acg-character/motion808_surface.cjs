// Evaluate the same dressed, skinned sleeve walls and cameras after each arm sweep.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const tag=process.env.ROOM808||'808b';
const port=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/motion'+tag+'/stage.json'))).port;
let src=fs.readFileSync(path.join(__dirname,'motion806_check.cjs'),'utf8');
function edit(a,b){assert.equal(src.split(a).length,2,a);src=src.replace(a,()=>b)}
edit('motion797/room806','motion797/room'+tag);
edit('19617:19618','19617:'+port);
edit('actualClips.size===694','actualClips.size===774');
function surface(preset,ticks){
 const e=playback96;
 e.stop();cancelAnimationFrame(frame);
 $('roomTab2').click();document.querySelector('[data-preset="'+preset+'"]').click();$('comboPlay').click();
 const v=views[0],rows=[],shots=[],geometry=[],point=new THREE.Vector3();
 const encode=a=>{
  const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);
  let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(s);
 };
 let meshes,start;
 for(let i=0;i<=ticks;i++){
  e.pump(1000+1000*i/30);
  if(e.due()||Math.abs(clock-i/30)>1e-6||views[0]!==v)throw Error('Lost tick '+i);
  e.render();updatePlayback();
  const lanes=Object.values(window.live415);
  start??=lanes.map(s=>s.done);
  if(lanes.some((s,j)=>s.done!==i+start[j]||s.sent!==s.done||s.errors))throw Error('Lane mismatch');
  if(i<207)continue;
  if(!meshes){
   meshes=v.meshes.map(x=>x.mesh).filter(m=>m.visible&&m.isSkinnedMesh&&m.geometry.attributes.position.count===4674);
   if(!meshes.length)throw Error('No sleeve walls');
   for(const m of meshes)geometry.push({name:m.name,tri:encode(Uint32Array.from(m.geometry.index.array))});
  }
  const hip=v.bones.get('Hips').getWorldPosition(new THREE.Vector3());
  const body=encode(Float64Array.from(Array.from(v.bones.values(),b=>b.matrixWorld.toArray()).flat()));
  const surfaces=meshes.map(m=>{
   const p=m.geometry.attributes.position,xyz=new Float32Array(p.count*3);
   for(let j=0;j<p.count;j++){
    point.fromBufferAttribute(p,j);
    (m.applyBoneTransform||m.boneTransform).call(m,j,point);
    point.applyMatrix4(m.matrixWorld).sub(hip).toArray(xyz,3*j);
   }
   return encode(xyz);
  });
  rows.push({i,t:clock,clip:v.clip.name,hip:hip.toArray(),body,surfaces,events:lanes.map(s=>[s.resets808,s.sweeps808??0])});
  if(![210,211,212,215,223,233].includes(i))continue;
  const canvas=renderer.domElement;
  for(const yaw of [0,65,110,180]){
   const camera=v.camera.clone();
   const theta=yaw*Math.PI/180;
   const target=hip.clone();target.y+=.055;
   const radius=1.47/Math.tan(camera.fov*Math.PI/360)/Math.min(1,camera.aspect);
   camera.position.copy(target).add(new THREE.Vector3(Math.sin(theta)*radius,.08,Math.cos(theta)*radius));
   camera.lookAt(target);camera.updateMatrixWorld(true);
   renderer.clear();renderer.render(v.scene,camera);
   shots.push({i,yaw,data:canvas.toDataURL('image/jpeg',.95).split(',')[1]});
  }
 }
 return {rows,geometry,shots};
}
const begin=src.indexOf("   const rows=await ev('('+audit.toString()");
const end=src.indexOf("  }else if(mode==='custom')",begin);
assert(begin>0&&end>begin);
src=src.slice(0,begin)+`
   const result=await ev('('+surface.toString()+')("雙持連斬",236)');
   const {shots,...mesh}=result;
   for(const s of shots)fs.writeFileSync(path.join(out,s.i+'-'+s.yaw+'.jpg'),Buffer.from(s.data,'base64'));
   save('walls',mesh);
   console.log(mesh.geometry.map(q=>q.name),mesh.rows.length,shots.length);
`+src.slice(end);
new Function('require','__dirname','process','surface',src)(require,__dirname,process,surface);
