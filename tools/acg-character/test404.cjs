const fs=require('node:fs'),assert=require('node:assert/strict'),THREE=require('../../vendor/three.min.js');
const root=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const control=fs.readFileSync(__dirname+'/test381.cjs','utf8');
const player=Function('fs','root','THREE','assert',control.slice(control.indexOf('function player('),control.indexOf('const ref='))+'return player')(fs,root,THREE,assert);
const {mesh,position,legs,hip}=require('./body404.cjs');
const M=THREE.Matrix4,bones=legs.map(()=>new M()),map=new M();
const original=player('release-326'),a=player('perf392'),b=player('perf404');
function field(api,t,arm=false,lining=false){
 const result=new Float32Array(arm?42*44:80*52);
 for(let i=0;i<result.length;i+=91)result[i]=.15;
 map.makeRotationY(.32*t).setPosition(.001*t,arm?.38:(t%3-1)*.038,0);
 bones.forEach((m,i)=>m.makeRotationX(.03*Math.sin(t+i)));
 assert(api.field(result,mesh,map,bones,lining?null:hip,arm,1,lining));
 return result;
}
for(let t=0;t<24;t++){
 const arm=t===22,lining=t===23;
 const x=field(original,t,arm,lining),y=field(b,t,arm,lining);
 assert.deepEqual(y,x);assert.deepEqual(field(a,t,arm,lining),x);
}
console.log('24 exact field maps including seam, arm and lining');
for(const api of [a,b])for(let t=0;t<12;t++)field(api,t);
const totals=[0,0];
for(const j of [0,1,1,0,1,0,0,1]){
 const api=[a,b][j],start=performance.now();
 for(let t=0;t<32;t++)field(api,t);
 const elapsed=performance.now()-start;
 totals[j]+=elapsed;console.log(j,elapsed.toFixed(2));
}
console.log('ms per 45294 current samples',totals.map(x=>x/128));
