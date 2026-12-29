// Drive the actual player's scheduler with deliberately reordered tasks.
const assert=require('node:assert/strict'),fs=require('node:fs');
function setup(room){
 const src=fs.readFileSync(__dirname+'/../../Art/_incoming/astraArt18/fitting/'+room+'/studio.js','utf8');
 const a=src.indexOf(' let timer=null;\n const wake104='),b=src.indexOf(' window.playback96=',a);
 assert(a>0&&b>a);
 const pre=room==='perf380'?src.slice(src.indexOf(' const pending380='),a):'';
 return Function(pre+[
 'let frame,draw,clock=0,changed=false,invalid=false,focus="",replay=false;',
 'const clip={},current={clip},views=[current],stage={clientWidth:10,clientHeight:10};',
 'const document={hidden:false},window={freeze:false},sim={time:0,debt:0},terminal=null;',
 'const messages=[],painted=[],timers=new Map();let next=0,t=0,previousFrame=0;',
 'const MessageChannel=class{constructor(){this.port1={};this.port2={postMessage:data=>messages.push(()=>this.port1.onmessage({data}))}}};',
 'const supported=()=>true,requestAnimationFrame=()=>1,$=()=>({value:1}),updatePlayback=()=>{},performance={now:()=>t};',
 'const setTimeout=f=>{timers.set(++next,f);return next},clearTimeout=i=>timers.delete(i);',
 'function advance(now){sim.debt+=(now-previousFrame)/1000;previousFrame=now;if(sim.debt>=1/30){sim.debt-=1/30;clock=sim.time=clock+1/30;changed=true}}',
 'function present(){painted.push(clock);changed=invalid=false}',
 src.slice(a,b),
 'return {draw,stop,schedule,sim,painted,document,messages,now:x=>t=x,fire(){const [i,f]=timers.entries().next().value;timers.delete(i);f()}};'
 ].join('\n'))();
}
function burst(room){
 const x=setup(room);
 x.now(100);x.schedule();x.now(160);x.messages.shift()();
 x.draw(160);
 return x;
}
assert.equal(burst('perf377').painted[0],2/30);
const x=burst('perf380');
assert.deepStrictEqual(x.painted,[1/30]);
for(let i=2;i<=101;i++){
 x.now(i*100);
 x.messages.shift()();
 x.messages.shift()();
 assert.equal(x.messages.length,0);
 x.draw(i*100);
 assert.equal(x.painted.length,i);
 assert(Math.abs(x.painted.at(-1)-i/30)<1e-12);
 assert(Math.abs(x.sim.debt-(i*.1-i/30))<1e-10);
}
x.stop();x.messages.shift()();assert.equal(x.messages.length,0);
const y=setup('perf380');
y.now(35);y.schedule();y.now(70);y.fire();
y.draw(70);assert.deepStrictEqual(y.painted,[1/30]);
y.document.hidden=true;y.messages.shift()();y.draw(80);
y.document.hidden=false;y.now(110);y.draw(110);assert.equal(y.painted.length,2);
console.log('Reproduced 377 skip. Matched 101 consecutive paints, debt, timeout, cancellation and visibility.');
