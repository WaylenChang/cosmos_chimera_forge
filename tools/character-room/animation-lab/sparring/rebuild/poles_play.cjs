// Play all A takes in parallel at real time on the original lab browser, without editing marks.
const withTab=require('../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const dir='.local/rebuild40/poles/';
const run=async()=>withTab('http://127.0.0.1:19831/compare?weapon=axe_2h&frame=0',async({ev,wait,send})=>{
 await wait('window.compare?.ready');
 const files=fs.readdirSync(dir).filter(n=>n.endsWith('-A.json'));
 assert.equal(files.length,6);
 const summary={};
 for(const file of files){
  const a=JSON.parse(fs.readFileSync(dir+file)),stem=file.slice(0,-7);
  const result=await ev(`(async()=>{
   const b=await (await fetch('/B/'+${JSON.stringify(stem)}+'_pA.glb')).arrayBuffer();
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),n=>n.toString(16).padStart(2,'0')).join('');
   const g=await new Promise((ok,fail)=>new THREE.GLTFLoader().parse(b,'/',ok,fail));
   const stage=new THREE.Scene(),lens=new THREE.OrthographicCamera(-12,12,10,-10,.1,90);
   lens.position.z=18;stage.add(new THREE.HemisphereLight(0xffffff,0x777777,1.6));
   const jobs=g.animations.map((c,i)=>{
    const root=g.scene.clone(true),sk=root.getObjectByName('Suit');
    sk.skeleton=new THREE.Skeleton(sk.skeleton.bones.map(b=>root.getObjectByName(b.name)),sk.skeleton.boneInverses);
    root.traverse(o=>{if(o.geometry&&!o.geometry.attributes.normal)o.geometry.computeVertexNormals();o.frustumCulled=false});
    const mixer=new THREE.AnimationMixer(root),a=mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
    a.clampWhenFinished=true;a.play();stage.add(root);
    return {root,mixer,a,c,i};
   });
   const duration=Math.max(...jobs.map(j=>j.c.duration));
   renderer.setScissorTest(false);renderer.setViewport(0,0,canvas.clientWidth,canvas.clientHeight);
   let frames=0,elapsed=0,start=performance.now();
   do{
    elapsed=(performance.now()-start)/1000;
    for(const {root,mixer,a,c,i} of jobs){
     mixer.update(Math.max(0,Math.min(elapsed,c.duration)-a.time));
     const h=root.getObjectByName('Hips').position;
     root.position.set((i%7-3)*3.35-h.x,7.3-Math.floor(i/7)*3.1-h.y,-h.z);
    }
    renderer.render(stage,lens);frames++;
    await new Promise(r=>requestAnimationFrame(r));
   }while(elapsed<duration);
   return {hash,frames,duration,complete:jobs.filter(j=>Math.abs(j.a.time-j.c.duration)<.0001).map(j=>j.c.name)};
  })()`);
  assert.equal(result.hash,a.sha256);
  assert.deepEqual(result.complete.sort(),Object.values(a.takes).map(x=>x.slot).sort());
  assert(result.frames>10);
  console.log(stem,result.frames,result.complete.length);summary[stem]=result;
 }
 fs.writeFileSync(dir+'play-A.json',JSON.stringify(summary,null,2));
},[1440,900]);
run().catch(e=>{console.error(e);process.exitCode=1});
