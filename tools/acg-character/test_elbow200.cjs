const fs=require('node:fs'),assert=require('node:assert/strict');
const source=fs.readFileSync(process.argv[2],'utf8');
const start=source.indexOf('const inset=',source.indexOf('const stationFree=station+mid161.'));
const end=source.indexOf('// When the requested inset',start);
assert(start>=0&&end>start);
const section=source.slice(start,end);
assert(!/chr_|clip|motion/.test(section));
const smooth=(a,b,x)=>{const u=Math.min(1,Math.max(0,(x-a)/(b-a)));return u*u*(3-2*u)};
const map=Function('L','joints','smooth26','bend','distanceIn','stationFree','slip201',section+'return sArm;');
let cases=0;
for(const upper of [.19,.28,.36])for(const lower of [.18,.25,.32]){
 const joints=[null,{at:{}},{at:{distanceTo:()=>lower}}];
 for(const bend of [0,.25,1,1.6,2.1,2.8,Math.PI])for(const d of [0,.01,.029,.04,.06,.085,.09,.1]){
  let last=-Infinity;
  for(let i=-80;i<=80;i++){
   const x=i*(i<0?upper:lower)/80;
   const y=map(upper,joints,smooth,bend,d,x,1);
   if(section.includes('slip201'))assert.equal(map(upper,joints,smooth,bend,d,x,0),x);
   assert(y>last&&Math.abs(y)<=Math.abs(x)&&Math.sign(y)===Math.sign(x));
   if(!bend||!d||d>=.09)assert.equal(x,y);
   last=y;cases++;
  }
 }
}
assert(source.includes('smooth26(.055,.195,Math.abs(stationFree))'));
console.log(cases,'support coordinates passed');
