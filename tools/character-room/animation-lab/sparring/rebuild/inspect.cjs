// Render and exercise all real skinned assets via the same GLTFLoader and mixer used by the exchange.
const fs=require('node:fs'),assert=require('node:assert/strict'),withTab=require('../cdp.cjs');
const out='.local/rebuild40/',v=process.argv[2];
assert(['A','B'].includes(v));
const bank=JSON.parse(fs.readFileSync(out+v+'/manifest.json'));
async function setup(v){
 stage.play(false);
 const actors=await Promise.all(stage.banks[v].rows.map(r=>actor(r,v,0)));
 const s=new THREE.Scene(),camera=new THREE.OrthographicCamera(-11.2,11.2,9.76,-9.76,.01,80);
 camera.position.set(0,0,30);
 const light=new THREE.DirectionalLight(0xffeee2,1.2);
 light.position.set(3,6,8);s.add(light,new THREE.HemisphereLight(0xebf8ff,0xa9bdd0,1.05));
 const rim=new THREE.DirectionalLight(0xbdddff,.9);rim.position.set(-3,6,-4);s.add(rim);
 s.background=new THREE.Color('#192e41');renderer.setSize(1350,1176,false);renderer.setPixelRatio(1);
 for(const [i,a] of actors.entries()){
  s.add(a.root);
  if(a.skeleton.bones.length!==53||Object.keys(a.actions).length!==9)throw Error('load '+i);
  const box=new THREE.Mesh(new THREE.BoxGeometry(4.38,.012,1),new THREE.MeshBasicMaterial({color:0x4c6271}));
  box.position.set(4.48*(i%5-2),2.44*(3.5-Math.floor(i/5))-.83,0);s.add(box);
 }
 function draw(role,phase,clock=false){
  for(const [i,a] of actors.entries()){
   const c=a.row.clips[role],t=clock?Math.min(phase,c.duration):
     (phase==='event'?(c.event.at??c.duration*.44):phase*c.duration);
   const d=c.hips[Math.min(c.hips.length-1,Math.round((c.hips.length-1)*t/c.duration))];
   a.root.rotation.y=phase==='event'?1.28:.68;
   a.root.position.y=2.44*(3.5-Math.floor(i/5))-.827;
   a.draw({x:4.48*(i%5-2)-.32-d[2]*.88,role,t,w:1});
  }
  renderer.render(s,camera);
 }
 window.mosaic={draw,actors};return actors.length;
}
async function run(){
 await withTab('http://127.0.0.1:19831/?version='+v,async({ev,wait,errors,delay})=>{
  await wait('window.stage?.versions',25000);
  const n=await ev('('+setup.toString()+')("'+v+'")');assert.equal(n,40);
  const live={};
  for(const role of Object.keys(bank.rows[0].clips)){
   const result=await ev(`(async()=>{
    const k='${role}',start=performance.now();
    const duration=Math.max(...window.mosaic.actors.map(a=>a.row.clips[k].duration));
    let t=0,frames=0;
    do{window.mosaic.draw(k,t,true);frames++;await new Promise(r=>requestAnimationFrame(r));t=(performance.now()-start)/1000}while(t<duration);
    window.mosaic.draw(k,duration,true);
    return [frames,t,duration];
   })()`);
   console.log('1x',role,result);live[role]=result;
   assert(result[0]>1&&result[1]>=result[2]);
   for(const sample of (['attack','follow'].includes(role)?['.30','event','.72']:['event'])){
    const jpg=await ev(`window.mosaic.draw('${role}',${sample==='event'?"'event'":sample});stage.renderer.domElement.toDataURL('image/jpeg',.89).split(',')[1]`);
    fs.writeFileSync(out+v+'-'+role+'-'+sample+'.jpg',Buffer.from(jpg,'base64'));
   }
  }
  const checks=await ev(`(async()=>{
   const i=[];
   for(const a of window.mosaic.actors){
    const row=a.row;
    const b=stage.banks['${v}'].rows[9];
    const sim=plan(row,b,'mixed',0,0);
    for(const t of [0,.02,.2,.45,.81,.37,.98,1]){
     a.draw(sim.tick(sim.duration*t).left);
     if(a.skeleton.bones.some(o=>!o.matrixWorld.elements.every(Number.isFinite)))throw Error(row.stem);
    }
    i.push([row.stem,sim.turns.map(m=>m.outcome)]);
   }
   return i;
  })()`);
  assert.equal(checks.length,40);assert.equal(errors.length,0);
  fs.writeFileSync(out+v+'-play.json',JSON.stringify({live,checks,files:bank.rows.map(r=>r.sha256)},null,2));
  console.log('PASS browser',v,n);
 },[1340,960]);
}
run().catch(e=>{console.error(e);process.exitCode=1});

