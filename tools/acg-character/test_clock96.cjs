const assert=require('node:assert/strict');
const fs=require('node:fs');
const code=fs.readFileSync(__dirname+'/playback96.js','utf8');
const make=new Function(code.slice(0,code.indexOf('(()=>{'))+'return clock96;')();
for(const fps of [5,10,24,30,60,90,120,144]){
 const sim=make();
 let last=0,ticks=0;
 for(let i=1;i<=600*fps;i++){
  // Simulate irregular callback intervals, including large scheduling gaps.
  if(i%127<9&&i!==600*fps)continue;
  const now=i/fps;
  sim.add(now-last);
  last=now;
  while(sim.due())assert.equal(sim.next(),++ticks/30);
  assert.equal(ticks,Math.floor(now*30+1e-8));
 }
 assert.equal(ticks,18000);
 sim.add(1);sim.reset(.125);
 assert.equal(sim.debt,0);
 assert.throws(()=>sim.next());
 assert.throws(()=>sim.add(-1));
 sim.add(1/30);
 assert.equal(sim.next(),.125+1/30);
}
console.log('Clock passed eight ten-minute timelines with stalls, seeks and restarts.');
