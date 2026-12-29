// Paired sequence entries and forward history. Manual clocks never count as FPS.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const home=path.resolve(__dirname,'../../Art/_incoming');
let src=fs.readFileSync(path.join(__dirname,'motion806_check.cjs'),'utf8');
function change(old,next){assert.equal(src.split(old).length,2,old);src=src.replace(old,()=>next)}
change("motion797/room806","motion797/room808b");
change("19617:19618","19617:19625");
change("actualClips.size===694","actualClips.size===774");
function sample(preset,count,shift){
 const fixed=playback96;
 fixed.stop();cancelAnimationFrame(frame);
 $('roomTab2').click();
 document.querySelector('[data-preset="'+preset+'"]').click();
 $('comboPlay').click();
 const v=views[0],a=window.fitFrame;
 const rows=[],p=new THREE.Vector3();
 const fabric=()=>v.meshes.filter(({mesh:m})=>m.visible&&m.isSkinnedMesh&&
    (m.geometry.attributes.position.count===4674||m.geometry.attributes.position.count===570||m.userData?.studyPart==='Over skirt'));
 let before,states,prev,delta;
 const hash=array=>{
  const words=new Uint32Array(array.buffer,array.byteOffset,array.byteLength/4);
  let h=2166136261;
  for(let j=0;j<words.length;j++)h=Math.imul(h^words[j],16777619);
  return h;
 };
 window.fitFrame=function(view,t){
  delta=view.rebase808?.toArray()||[0,0,0];
  if(!shift)view.rebase808=null;
  return a(view,t);
 };
 try{
  for(let i=0;i<=count;i++){
   const now=1000+1000*i/30;
   fixed.pump(now);if(fixed.due())throw Error('Missing tick '+i);
   fixed.render();updatePlayback();
   if(views[0]!==v||Math.abs(clock-i/30)>1e-6)throw Error('Clock mismatch '+i);
   if(!i)states=fabric();
   if(!states.length)throw Error('No cloth');
   const entries=Object.values(window.live415);
   if(entries.length!==3||entries.some(r=>r.done!==r.sent||r.errors))throw Error('Stale input');
   before??=entries.map(x=>[x.resets808,x.rebases808,x.done]);
   const lanes=entries.map((r,k)=>[r.resets808-before[k][0],r.rebases808-before[k][1],r.done-before[k][2],r.work]);
   if(!lanes.every(x=>x[2]===i))throw Error('Unexpected ticket');
   const hip=v.bones.get('Hips').getWorldPosition(new THREE.Vector3());
   const travel=prev?hip.clone().sub(prev):new THREE.Vector3();prev=hip;
   const bones=hash(Float64Array.from(Array.from(v.bones.values(),b=>b.matrixWorld.toArray()).flat()));
   const load=hash(Float64Array.from(v.cloth86.sides.flatMap(s=>[...s.load.toArray(),...s.strap.nodes.flatMap(q=>[...q.x.toArray(),...q.v.toArray()])])));
   let max=0;
   const parts=states.map(({mesh:m})=>{
    const {position,normal}=m.geometry.attributes;
    for(let j=0;j<position.count;j+=17){
     p.fromBufferAttribute(position,j);
     (m.applyBoneTransform||m.boneTransform).call(m,j,p);
     p.applyMatrix4(m.matrixWorld).sub(hip);
     max=Math.max(max,p.length());
    }
    return [m.name,hash(position.array),hash(normal.array)];
   });
   if(!Number.isFinite(max)||max>3)throw Error('Displaced cloth at '+i);
   rows.push({i,clip:v.clip.name,lanes,delta,bones,load,parts,max,
     raw:travel.length(),relative:travel.sub(p.fromArray(delta)).length(),calls:renderer.info.render.calls,
     triangles:renderer.info.render.triangles,tool:v.studioProp?.matrixWorld.toArray()});
  }
 }finally{window.fitFrame=a}
 return rows;
}
const begin=src.indexOf("   const rows=await ev('('+audit.toString()");
const end=src.indexOf("  }else if(mode==='custom')",begin);
assert(begin>0&&end>begin);
src=src.slice(0,begin)+`
   const results=[];
   for(const [preset,count] of [['雙持連斬',137],['單手劍盾連斬',228]]){
    const pair=[];
    for(const shift of [false,true]){
     const rows=await ev('('+sample.toString()+')('+JSON.stringify(preset)+','+count+','+shift+')');
     save(preset+(shift?'-transport':'-control'),rows);
     pair.push(rows);
    }
    const [a,b]=pair;
    const first=b.findIndex(x=>x.lanes[0][1]>0);
    assert(first>0);
    const last=rows=>rows.at(-1).lanes.map(x=>x.slice(0,3));
    const peak=(rows,key)=>Math.max(...rows.map(x=>x[key]));
    for(let i=0;i<b.length;i++){
     for(const k of ['i','clip','delta','bones','calls','triangles','tool'])assert.deepEqual(a[i][k],b[i][k],k+' '+i);
     if(i<first)for(const k of ['parts','load'])assert.deepEqual(a[i][k],b[i][k],k+' '+i);
    }
    const result={preset,count,first,original:last(a),transport:last(b),peak:peak(b,'raw'),relative:peak(b,'relative'),
      originalRadius:peak(a,'max'),radius:peak(b,'max'),parts:b[0].parts.length};
    console.log(result);results.push(result);
   }
   save('paired',results);
`+src.slice(end);
new Function('require','__dirname','process','sample',src)(require,__dirname,process,sample);
