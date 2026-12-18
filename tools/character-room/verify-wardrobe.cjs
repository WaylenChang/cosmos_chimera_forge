// Reuse the existing isolated room session. Never start the browser here.
const fs=require('node:fs'),path=require('node:path');
const port=Number(process.env.ROOM_CDP_PORT);
if(!Number.isInteger(port)||port<1||port>65535)throw Error('Set ROOM_CDP_PORT');
process.chdir(path.resolve(__dirname,'../../Art/_incoming/astraArt18'));
if(!['bake','validate','body','detail'].includes(process.argv[2]))throw Error('Choose bake, body, detail or validate');
const roles=process.argv.slice(3);
if(!roles.length||roles.some(r=>!['roen','yeh_chengxi','amemori_sumiha'].includes(r)))throw Error('Expected fitting role(s)');
const api="http://127.0.0.1:"+port+"/json/";
(async()=>{
 const tab=await(await fetch(api+"new?about:blank",{method:"PUT"})).json();
 const ws=new WebSocket(tab.webSocketDebuggerUrl);
 await new Promise(r=>ws.onopen=r);
 const ops=new Map();let id=0,failure;
 ws.onmessage=e=>{const v=JSON.parse(e.data);if(v.id)ops.get(v.id)(v.result);if(v.id)ops.delete(v.id);if(v.method==='Runtime.exceptionThrown')failure??=new Error(v.params.exceptionDetails.exception?.description?.slice(0,350))};
 const send=(method,params={})=>new Promise(r=>{ops.set(++id,r);ws.send(JSON.stringify({id,method,params}))});
 const ev=async expression=>{if(failure)throw failure;const v=await send("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});if(v.exceptionDetails)throw Error(v.result.description);return v.result.value};
 try{
 await send('Runtime.enable');await send('Emulation.setDeviceMetricsOverride',{width:1160,height:820,deviceScaleFactor:1,mobile:false});
 for(const r of roles){
 await send("Page.navigate",{url:'http://127.0.0.1:18343/character-skill-demo.html?character=chr_protagonist_'+r+'&version=local:chr_protagonist_'+r+':astra_fit'});
 for(let retry=0;retry<120;retry++){
  await new Promise(resolve=>setTimeout(resolve,150));
  if(await ev("typeof asset!=='undefined' && asset?.actualClips.size===158 && currentKey.endsWith(':chr_protagonist_"+r+":astra_fit') && views[0]?.bones.size===276 && $('studioProp')?.options.length===15"))break;
  if(retry===119)throw Error('Fitting mount failed: '+r);
 }
 console.log(await ev("[$('modelMessage').hidden,currentKey,asset?.actualClips.size,views[0]?.bones?.size,$('wardrobeSlot').options.length,$('version').value]"));
 if(process.argv[2]==="detail"){
 for(const [clip,time,part,layer] of [['idle',.2,'head','dressed'],['jump',.167,'head','dressed'],['roll_dodge',.333,'head','dressed'],['run',.667,'head','dressed'],['block',.333,'head','dressed'],['pet_s',1.5,'head','dressed'],['block',.633,'head','body'],['idle',.2,'head','body'],['block',.633,'head','dressed'],['idle',.2,'hands','dressed'],['idle',.2,'hands','body'],['command_point',.6,'hands','dressed'],['command_point',.6,'hands','body']]){
 const info=await ev(`(()=>{window.freeze=true;$('studioProp').value='off';const c=$('clipSelect');c.value=[...asset.actualClips.keys()].find(x=>x.endsWith(':chr_${clip}'));c.dispatchEvent(new Event('change'));selectLayer('${layer}');selectPart('${part}');yaw=.6;pitch=-.1;clock=${time};zoom=.84;if('${part}'==='hands'){parts.hands[2]=['RightMiddleIntermediate'];zoom=2.3;yaw=-.8}return views[0].clip.name})()`);
 if(info!=='chr_'+clip)throw Error(info);
 await new Promise(resolve=>setTimeout(resolve,750));
 const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:92,clip:{x:290,y:95,width:600,height:620,scale:.8}});
 fs.writeFileSync('fitting/'+r+'-'+[clip==='block'&&time===.333?'block-early':clip,part,layer].join('-')+'.jpg',Buffer.from(shot.data,'base64'));
 }
 continue;
}
if(process.argv[2]==="body"){
 const result=await ev(fs.readFileSync(path.join(__dirname,'scan-fitting.js'),'utf8'));
 if(result.clips.length!==158)throw Error('Incomplete body scan');
 fs.writeFileSync('fitting/'+r+'-scan.json',JSON.stringify(result));
 continue;
}
if(process.argv[2]==="bake"){
await ev(`(()=>{window.freeze=true;selectLayer('dressed');$('studioProp').value='off';$('wardrobeTools').querySelectorAll('button')[1].click();return true})()`)
const f=fs.openSync('fitting/'+r+'-motion.bin','w'),ledger=[]
for(let start=0;start<158;start+=10){
 const [records,raw]=await ev(`(()=>{
 const v=views[0],mesh=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh,skin=mesh.skeleton
 const data=[],records=[]
 v.mixer.stopAllAction()
 for(const [id,c] of [...asset.actualClips].slice(${start},${start+10})){
 v.id=id;v.clip=c
 const a=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);a.clampWhenFinished=true;a.reset().play()
 const steps=Math.ceil(c.duration*12)
 for(let i=0;i<=steps;i++){
 const t=Math.min(i/12,c.duration);v.mixer.setTime(c.name.startsWith('chr_throw_')?clipTime(v,Math.min(t,c.duration-1e-7)):t);v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);skin.update()
 data.push(...skin.boneMatrices.subarray(0,skin.bones.length*16))
 const sleeves=v.studioSleeves||[]
 for(const side of ['L','R']) data.push(...(sleeves.find(e=>e.mesh.userData.drapeSide===side)?.mesh.morphTargetInfluences||[0,0,0]))
 }
 records.push([c.name,steps+1,c.duration]);a.stop()
 }
 let raw='',u=new Uint8Array(new Float32Array(data).buffer)
 for(let i=0;i<u.length;i+=16000)raw+=String.fromCharCode(...u.subarray(i,i+16000))
 return [records,btoa(raw)]})()`)
 fs.writeSync(f,Buffer.from(raw,'base64'));ledger.push(...records)
}
fs.closeSync(f);fs.writeFileSync('fitting/'+r+'-motion.json',JSON.stringify(ledger));console.log(r,ledger.length)
continue;
}
const world=await ev(`(async()=>{
 window.freeze=true;selectLayer('dressed');$('wardrobeTools').querySelectorAll('button')[1].click();
 const wait=()=>new Promise(r=>setTimeout(r,70));
 const pick=(id,val)=>{const e=$(id);e.value=val;e.dispatchEvent(new Event('change'))}
 const results=[]
 for(const suffix of ['bead','card','cube']){
 pick('clipSelect',[...asset.actualClips.keys()].find(x=>x.endsWith(':chr_throw_'+suffix)));clock=.08;
 const v=views[0];
 for(let i=0;i<60&&!v.studioProp;i++)await wait()
 await wait()
 const traces=[];for(const delta of [-.10,-.025,-.001,.02,.07]){clock=v.studioFlight.release+delta;await wait();const f=v.studioFlight,m=v.studioProp.children[0],geo=m.geometry, V=THREE.Vector3,mat=f.socket.matrixWorld.clone().invert().multiply(m.matrixWorld);
 const inv=v.meshes.find(e=>e.mesh.isSkinnedMesh).mesh.skeleton;
 mat.copy(m.matrixWorld);inv.update()
 const pts=Array.from({length:geo.attributes.position.count},(_,i)=>new V().fromBufferAttribute(geo.attributes.position,i).applyMatrix4(mat));
 const tris=[];for(let j=0;j<geo.index.count;j+=3)tris.push(new THREE.Triangle(...[0,1,2].map(k=>pts[geo.index.array[j+k]])))
 const stats={};
 for(const {mesh,draw} of v.gripDraws){
 if(!/Finger|fingertip|Thumb/.test(mesh.name))continue
 const p=draw.attributes.position,q=new V(),tmp=new V(),ray=new THREE.Ray(new V(),new V(.37,.74,.52).normalize())
 let gap=Infinity,depth=0
 for(let i=0;i<p.count;i++){
 q.fromBufferAttribute(p,i);mesh.boneTransform(i,q);q.applyMatrix4(mesh.matrixWorld);ray.origin.copy(q);let hits=0,best=1;
 for(const tri of tris){
 best=Math.min(best,tri.closestPointToPoint(q,tmp).distanceToSquared(q));
 if(ray.intersectTriangle(tri.a,tri.b,tri.c,false,tmp))hits++;
 }
 const d=Math.sqrt(best)*1000;gap=Math.min(gap,d);if(hits%2)depth=Math.max(depth,d)
 }
 stats[mesh.name]=[+gap.toFixed(2),+depth.toFixed(2)]
 }
 traces.push([delta,stats])}results.push([suffix,traces])
 }
 return results
})()`)
fs.writeFileSync('fitting/'+r+'-world.json',JSON.stringify(world,null,2));for(const [s,tr] of world)console.log(s,tr.map(([t,row])=>Math.max(...Object.values(row).map(v=>v[1]))))
const data=await ev(`(async()=>{
 window.freeze=true;selectLayer('dressed');$('wardrobeTools').querySelectorAll('button')[1].click();
 const wait=()=>new Promise(r=>setTimeout(r,70));
 const pick=(id,val)=>{const e=$(id);e.value=val;e.dispatchEvent(new Event('change'))}
 const results=[];
 for(const [suffix,frame] of [['bead',15],['card',12],['cube',18]]){
 pick('clipSelect',[...asset.actualClips.keys()].find(x=>x.endsWith(':chr_throw_'+suffix)));clock=0;
 const v=views[0];
 for(let i=0;i<40&&!v.studioProp;i++)await wait()
 if(!v.studioProp)throw Error('Missing prop')
 const t=frame/30,trace=[];
 for(const time of [0,t-.07,t-.001,t,t+.001,t+.09,t+.18,t-.07,t+.18]){
 clock=time;await wait();
 const obj=v.studioProp;
 trace.push({time,pos:obj.getWorldPosition(new THREE.Vector3()).toArray(),grip:v.gripWeight,parent:obj.parent===v.scene?'flight':obj.parent.name});
 }
 results.push({suffix,trace,velocity:v.studioFlight.velocity.toArray(),meshes:v.gripDraws.length})
 }
 return results
})()`)
fs.writeFileSync('fitting/'+r+'-flights.json',JSON.stringify(data,null,2))
for(const d of data)console.log(d.suffix,d.meshes,d.velocity)
for(const [suffix,seconds] of [['card',.27],['bead',.63],['cube',.72],['getup',.583],['jump',.067],['block',.367]]){
 await ev(`(()=>{const c=$('clipSelect');c.value=[...asset.actualClips.keys()].find(x=>x.endsWith(':'+(['getup','jump','block'].includes('${suffix}')?'chr_${suffix}':'chr_throw_${suffix}')));c.dispatchEvent(new Event('change'));yaw=.64;clock=${seconds};zoom=1.06})()`)
 await new Promise(resolve=>setTimeout(resolve,450))
 const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:90,clip:{x:310,y:90,width:550,height:650,scale:.72}})
 fs.writeFileSync('fitting/'+r+'-motion-'+suffix+'.jpg',Buffer.from(shot.data,'base64'))
}
console.log(await ev(`(async()=>{
 const pick=(id,val)=>{const e=$(id);e.value=val;e.dispatchEvent(new Event('change'))}
 pick('clipSelect',[...asset.actualClips.keys()].find(x=>x.endsWith(':chr_idle')));
 const names=[];
 for(const opt of [...$('studioProp').options].slice(2)){
 pick('studioProp',opt.value);
 for(let i=0;i<60&&views[0].studioProp?.name!==opt.value;i++)await new Promise(r=>setTimeout(r,60));
 if(views[0].studioProp?.name!==opt.value||!views[0].gripDraws?.length)throw Error(opt.value);
 names.push(opt.value)
 }
 pick('studioProp','off');await new Promise(r=>setTimeout(r,250));
 return [names.length,!!views[0].studioProp,!!views[0].gripDraws]
 })()`))
 }
 if(failure)throw failure;
 }finally{ws.close();await fetch(api+"close/"+tab.id)}
})().catch(e=>{console.error(e);process.exitCode=1})
