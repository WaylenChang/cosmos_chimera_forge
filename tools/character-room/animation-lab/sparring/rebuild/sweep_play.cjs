const withTab=require('../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const out='.local/rebuild40/',v=process.argv[2],file=/^R[345]$/.test(v)?'B/sword_2h_'+v.toLowerCase()+'.glb':v+'/sword_2h_r2.glb';
const digest=crypto.createHash('sha256').update(fs.readFileSync(out+file)).digest('hex');
async function inspect(file,version){
 const s=window.compare;s.play(false);
 const b=await (await fetch('/'+file)).arrayBuffer();
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b))).map(x=>x.toString(16).padStart(2,'0')).join('');
 const item=await new Promise((res,rej)=>new THREE.GLTFLoader().parse(b,'',res,rej));
 const ix=item.parser.json.animations.findIndex(c=>c.name==='attack');
 const meta=item.parser.json.animations[ix].extras,clip=item.animations[ix],obj=s.views[version==='A'?1:2];
 if(clip.name!=='attack'||(/^R[345]$/.test(version)?meta.revision!==Number(version[1])||meta.source!=='828C':meta.revision!==2||!meta.sourceFrame))throw Error('revision');
 obj.scene.remove(obj.root,obj.bones,...obj.shadows);
 obj.scene.add(item.scene);
 const mixer=new THREE.AnimationMixer(item.scene),act=mixer.clipAction(clip);
 act.reset().setLoop(THREE.LoopOnce,1);act.clampWhenFinished=true;act.play();act.paused=true;
 const tool=item.scene.children.find(o=>o.name.startsWith('Tool'));
 const hand=item.scene.getObjectByName('RightHand');
 const canvas=document.createElement('canvas'),w=320,h=262;
 canvas.width=w*5;canvas.height=h*3;
 const ctx=canvas.getContext('2d'),r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
 r.setSize(w,h);r.outputEncoding=THREE.sRGBEncoding;
 function draw(t,i=0){
  act.time=t;mixer.update(0);item.scene.updateMatrixWorld(true);
  const c=new THREE.OrthographicCamera(-2.08,2.08,1.70,-1.70,.01,50);if(/^R[345]$/.test(version)){c.zoom=i===2?.70:.84;c.updateProjectionMatrix()};
  const target=new THREE.Vector3(0,.98,/^R[345]$/.test(version)?.14:.45);
  c.position.set(...[[2.7,2.4,5.65],[6.2,1.55,.8],[0,7,.48]][i]);c.lookAt(target);
  r.render(obj.scene,c);
  return tool.localToWorld(new THREE.Vector3(0,/^R[345]$/.test(version)?1.496625:1.4966,0));
 }
 const start=performance.now();let frames=0;
 do{
  draw((performance.now()-start)/1000);frames++;
  await new Promise(requestAnimationFrame);
 }while(performance.now()-start<clip.duration*1000);
 const ms=performance.now()-start;
 let worst=0;
 for(let j=0;j<meta.frames;j++){
  const tip=draw(meta.event.times[j]);
  worst=Math.max(worst,tip.distanceTo(new THREE.Vector3(...meta.event.trajectory[j])));
  if(!hand.matrixWorld.elements.every(Number.isFinite))throw Error('invalid hand');
 }
 for(const [col,idx] of (/^R[345]$/.test(version)?[0,68,119,meta.event.tick,166]:[0,36,meta.event.tick,82,106]).entries()){
  const t=meta.event.times[idx];
  for(let i=0;i<3;i++){
   draw(t,i);ctx.drawImage(r.domElement,w*col,h*i);
   ctx.fillStyle='#e0edfa';ctx.font='14px monospace';ctx.fillText(version+'  '+t.toFixed(3)+' s',w*col+8,h*i+18);
  }
 }
 r.dispose();return {sha,frames,ms,seconds:clip.duration,worst,photo:canvas.toDataURL('image/jpeg',.93).split(',')[1]};
}
withTab('http://127.0.0.1:19831/compare?weapon=sword_2h',async({ev,wait,errors})=>{
 await wait('window.compare?.ready',15000);
 const data=await ev('('+inspect.toString()+')("'+file+'","'+v+'")');
 assert.equal(data.sha,digest);assert(data.frames>=15&&data.worst<.00001);assert.equal(errors.length,0);
 fs.writeFileSync(out+'greatsword/'+v+'.jpg',Buffer.from(data.photo,'base64'));delete data.photo;
 fs.writeFileSync(out+'greatsword/'+v+'-play.json',JSON.stringify(data));console.log(v,data);
}).catch(e=>{console.error(e);process.exitCode=1});
