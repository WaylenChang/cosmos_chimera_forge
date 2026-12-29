const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
function factory(file){
 const src=fs.readFileSync(file,'utf8');
 const a=src.indexOf('function armContact196('),b=src.indexOf('function sleevePaths(',a);
 assert(a>0&&b>a);
 return Function(src.slice(a,b)+'return armContact196;')();
}
const old=factory(process.argv[2]),next=factory(process.argv[3]);
const triangles=Array.from({length:10},(_,i)=>[i*3,i*3+1,i*3+2]);
const ids=[[new Uint32Array([0,1,2,3,4,5])],[new Uint32Array([1,2,3])]];
const base=[[0,0,0],[.08,0,0],[0,.08,0]];
let shift=0,reads=0;
function read(i,p){reads++;return p.fromArray(base[i%3]).add(new V(0,0,shift+.1*Math.floor(i/3)));}
const reference=old(THREE,triangles,ids,read,'Left');
const candidate=next(THREE,triangles,ids,read,'Left');
const shell=()=>[0,1].map(()=>Array.from({length:4674},(_,i)=>new V(.004+i%3*.01,.01+(i%2)*.02,(i%3-1)*.003+.0001)));
let count=0;
for(const z of [.1,0,.0002,.4,-.2,1,0]){
 shift=z;candidate.invalidate();
 for(const probe of [true,false,true]){
  const a=shell(),b=shell();
  const before=reads;
  const hits=candidate(a,probe);
  assert.equal(reads-before,count%3?0:30);
  assert.equal(hits,reference(b,probe));
  if(probe)assert.equal(hits>0,z<=.001);
  for(let f=0;f<2;f++)for(let i=0;i<a[f].length;i++)assert(a[f][i].equals(b[f][i]));
  count++;
 }
}
console.log(count,'pose, contact, correction and refit comparisons passed');
