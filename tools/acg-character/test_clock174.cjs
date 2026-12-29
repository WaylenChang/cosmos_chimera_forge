const fs=require('node:fs'),assert=require('node:assert/strict');
const source=fs.readFileSync(process.argv[2],'utf8');
const i=source.indexOf('function clothStep174('),j=source.indexOf('function solveFabric(',i);
assert(i>=0&&j>i);
const clock=Function(source.slice(i,j)+';return clothStep174')();
for(const hz of [24,30,40,60,120]){
 let count=0;
 for(let k=0;k<600*hz;k++){
  const dt=(k+1)/hz-k/hz;
  const {steps,h}=clock(dt,0);
  assert.equal(h,1/120);
  assert.equal(steps,120/hz);
  count+=steps;
 }
 assert.equal(count,72000);
}
for(const settle of [36,84])assert.deepEqual(clock(-1,settle),{steps:settle,h:1/120});
assert.deepEqual(clock(0,0),{steps:0,h:0});
for(const dt of [.000001,1/29,1/30+1e-8,.153,.16]){
 const {steps,h}=clock(dt,0);
 assert(h<=1/120&&Math.abs(steps*h-dt)<1e-14);
}
for(const x of [-1,Infinity,NaN])assert.throws(()=>clock(x,0));
assert.equal(source.match(/=clothStep174\(dt,/g).length,2+Number(source.includes("function hanging228("))+Number(source.includes("function webbing232(")));
console.log('Clock boundaries, fractional endpoints and resets passed');
