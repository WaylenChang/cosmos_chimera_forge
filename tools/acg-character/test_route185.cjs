const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const V=require('../../vendor/three.min.js').Vector3;
const src=fs.readFileSync(process.argv[2],'utf8');
const W=57,N=W*41;
const start=src.indexOf(' const contact185=');
const adaptive=(src.includes('slide.peak.every')||src.includes('bounded215(slide'))?src.slice(src.indexOf(' // Compare sticking and sliding'),src.indexOf(' function route185(){')):fs.readFileSync(path.join(__dirname,'contact201.js'),'utf8').replaceAll('\r\n','\n');
const block=src.slice(start,src.indexOf(' function trace163(',start)).replace(adaptive,'');
assert(start>0 && block.includes('function route185()'));
const expected=fs.readFileSync(path.join(__dirname,'route185.js'),'utf8').replaceAll('\r\n','\n').trim();
const algorithm=block.slice(block.indexOf('   wrap161();'),block.indexOf('support172();')+'support172();'.length);
assert(algorithm.length>100);
const slide=block.includes('function slide188()')?fs.readFileSync(path.join(__dirname,'slide188.js'),'utf8').replaceAll('\r\n','\n'):'';
assert.equal(block.replace(slide,'').replace(algorithm,'   SOLVE').trim(),expected);
const run=Function('V','W','N','rest','draw154','dirs172','thickness172','cut160','segments','solver','let routed162;'+block.replace(algorithm,'solver(barrier185);')+'route185();');
function test(kind){
 const rest=[0,1].map(f=>Array.from({length:N},(_,i)=>new V(.01*Math.floor(i/W),.07,.1*f)));
 const draw=rest.map(face=>face.map(v=>v.clone())),dirs=rest.map(face=>face.map(()=>new V(0,-1,0)));
 const cut=rest.map(face=>face.map((_,i)=>.01*Math.floor(i/W)));
 const segments=[{origin:new V(.2,0,-.1),axis:new V(0,0,.4),inv:6.25,i:1}];
 let calls=0;
 const solve=barrier=>{
  calls++;
  if(!barrier){
   if(kind!=='safe')for(let r=0;r<41;r++)draw[0][W*r+27].y=-.07;
   return;
  }
  // The second solve must start with the original positions.
  assert.deepEqual(draw,rest);
  for(const d of dirs[0])d.set(1,0,0);
  if(kind==='length')draw[0][1000].y=.11;
  if(kind==='cross')for(let r=0;r<41;r++)draw[0][W*r+30].y=-.07;
 };
 run(V,W,N,rest,draw,dirs,rest.map(face=>face.map(()=>.003)),cut,segments,solve);
 assert.equal(calls,kind==='safe'?1:2);
 assert.equal(draw[0][27].y,['safe','clear'].includes(kind)?.07:-.07);
 assert.equal(dirs[0][0].x,kind==='clear'?1:0);
 assert.deepEqual(draw[1],rest[1]);
}
for(const kind of ['safe','clear','cross','length'])test(kind);
console.log('Mid-edge detection, seed reset, contact selection, length rejection and lining rollback passed');
