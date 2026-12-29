const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const V=THREE.Vector3,dir=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const arm=[new V(-1,-1,0),new V(1,-1,0),new V(0,1,0)];
const triangles=[[0,1,2]];
const faces=[[[0,1,2],[2337,2338,2339]],[[0,1,2],[2337,2338,2339]]];
function solver(room){
 const src=fs.readFileSync(dir+room+'/studio.js','utf8');
 const start=src.indexOf('function armContact196(',room!=='release-326'?src.indexOf('function worker335('):0);
 const end=src.indexOf('function sleevePaths(',start);
 assert(start>=0&&end>start);
 const body=src.slice(start,end).replace('a=p[f][ix[k]];', 'counted.work++;a=p[f][ix[k]];');
 const counted={work:0};
 const make=Function('counted',body+';return armContact196')(counted);
 const contact=make(THREE,triangles,faces,(i,p)=>p.copy(arm[i]),'Left');
 const shell=Array.from({length:2},()=>Array.from({length:4674},()=>new V(0,0,.1)));
 for(const side of shell)for(const j of [0,2337]){
  side[j+1].x=.2;side[j+2].y=.2;
 }
 return {counted,contact,shell};
}
const all=['release-326',process.argv.includes('--363')?'perf363':'perf361'].map(solver);
function check(work,probe=true){
 const hits=all.map(({counted,contact,shell})=>{
  counted.work=0;return contact(shell,probe);
 });
 assert.equal(hits[0],hits[1]);
 if(work!==null)assert.equal(all[1].counted.work,work);
 assert.deepStrictEqual(all[0].shell,all[1].shell);
 return hits[0];
}
assert.equal(check(4),0);
assert.equal(check(0),0);
for(const {shell} of all)shell[1][2337].z=-.1;
assert.equal(check(1),1);
assert.equal(check(4),1);
for(const {shell} of all)shell[1][2337].z=.1;
assert.equal(check(4),0);
assert.equal(check(0),0);
assert.equal(check(4,false),0);
arm[0].z=.5;
for(const {contact} of all)contact.invalidate();
assert.equal(check(4),4);
check(null,false);
console.log('Both walls, moved arm, repeated probes and full correction matched');
