const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const THREE=require('../../vendor/three.min.js'),root=process.argv[2];
const read=name=>fs.readFileSync(path.join(root,name,'studio.js'),'utf8');
const original=read('rain82drape155'),player=read('rain82cloth309');
const body=(code,start,end)=>{
 const i=code.indexOf(start),j=code.indexOf(end,i+1);
 assert(i>=0&&j>i);
 return code.slice(i,j);
};
function compile(src,name){
 const f=body(src,'function '+name+'(', '\n}')+'\n}';
 const smooth=body(src,'const smooth26=', ';');
 return Function('THREE',smooth+';'+f+';return '+name)(THREE);
}
const loft=compile(original,'sleeveLoft150'),allowance=compile(player,'loft156');
const active=body(player,'function clothStep174(','function mount85(');
assert.equal(active.match(/\bsolveFabric\(\{/g).length,5);
assert.doesNotMatch(active, /chr_|(?<!\.)\.(?:clip|motion)\b/);
const hash=file=>require('node:crypto').createHash('sha256').update(fs.readFileSync(path.join(root,file))).digest('hex');
const from155=hash('rain82drape155/amemori_sumiha.glb');
assert.equal(hash('rain82drape155/studio.js'),'06098ef696cbd46cc26c7ab47f05ab9cc9acf3aa899922f38bf915fe25c25fd1');
assert.equal(from155,hash('rain82cloth309/amemori_sumiha.glb'));
assert.equal(from155,JSON.parse(fs.readFileSync(path.join(root,'rain82cloth262/bend266/served.json')))['amemori_sumiha-astra_fit.glb']);
const ref=JSON.parse(fs.readFileSync(path.join(root,'rain82cloth262/bend266/result.json'))).results[0];
let peak=0,count=0;
for(const source of ref.source){
 const p=Float64Array.from(source),n=41*57;
 assert.equal(p.length,6*n);
 function gauge(x,i){
  const k=i+3*n;
  return Math.hypot(x[k]-x[i],x[k+1]-x[i+1],x[k+2]-x[i+2]);
 }
 loft({array:p});
 for(let i=0;i<n;i++){
  const originalGap=gauge(p,3*i);
  const target=gauge(source,3*i)+allowance(Math.floor(i/57),i%57);
  peak=Math.max(peak,Math.abs(originalGap-target)*1000);count++;
 }
}
assert.equal(count,4*41*57);assert(peak<1e-8);
console.log({count,peakMM:peak});
