// Exercise both fallback boundaries without relying on a slow machine.
const fs=require('node:fs'),assert=require('node:assert/strict');
const flag=new Int32Array(new SharedArrayBuffer(8)),pose=new Float64Array(33);
const values=new Float64Array(new SharedArrayBuffer(80));
let clock=0,posts=0,ticket,action,outputs=[],main=0;
const lane={postMessage(message){
 posts++;ticket=message.ticket;
 if(action==='late')return;
 assert.equal(Atomics.compareExchange(flag,0,ticket,ticket+0x40000000),ticket);
 if(action==='fail'){Atomics.store(flag,0,-2147483648);return}
 values[0]+=message.args[0];Atomics.store(flag,0,-ticket);
}};
const send=Function('flag369','values369','lane369','data','performance',
 'let ticket369=0;'+fs.readFileSync(__dirname+'/send398.js','utf8')+'return send398')
 (flag,values,lane,{pose},{now:()=>clock+=15});
const run=kind=>send(kind,[3],v=>v[0]=7,()=>main++,v=>outputs.push(v[0]));
assert.equal(run('wall'),false);assert.equal(main,0);assert.equal(posts,0);
Atomics.store(flag,1,1);
action='late';assert.equal(run('fold'),null);assert.equal(main,1);assert.equal(posts,1);
const stale=ticket;
assert.equal(Atomics.compareExchange(flag,0,stale,stale+0x40000000),0);
action='ready';assert.equal(run('fold'),true);assert.equal(run('wall'),true);
assert.deepEqual(outputs,[10,10]);assert.equal(main,3);assert.equal(Atomics.load(flag,0),0);
assert.deepEqual([...pose.slice(29,32)],[1,1,2]);
Atomics.store(flag,0,++ticket);assert.throws(()=>run('fold'),/Invalid interior/);
Atomics.store(flag,0,0);action='fail';assert.throws(()=>run('wall'),/stalled/);
console.log('Matched cold, late, stale, successful, overlapping and failed sleeve jobs');
