const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const dir=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const source=room=>fs.readFileSync(dir+room+'/studio.js','utf8');
const block=(src,a,b)=>{
 const i=src.indexOf(a),j=src.indexOf(b,i);
 assert(i>=0&&j>i,a);return src.slice(i,j);
};
const room=process.argv[2]||'perf347';
const src=source(room),release=source('release-326');
const fixture=Function('V',block(fs.readFileSync(__dirname+'/test328.cjs','utf8'),'function fixture(','let moves')+'return fixture')(V);
const control=Function('V','thigh',block(release,' function unfold320(',' function tangent318(')+'return unfold320');
const wasm=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(dir+room+'/strip329.wasm'))).exports;
const env={};
const api=Function('V','cloth331','window','thigh',
 block(src,' function init331(',' function solve331(')+
 block(src,' function make339(',' function batch339(')+
 block(src,' const stats347=',' function tangent318(')+
 'return {unfold320,init331,make339}')(V,wasm,env,{intersects:s=>s.calls++===s.block});
const base=control(V,{intersects:s=>s.calls++===s.block});
function build(seed){
 const s=fixture(seed,[4,15,27][seed%3],6+seed%10);
 s.calls=0;s.block=seed%6===0?0:seed%4===0?1:-1;
 s.n=s.world.length;s.next=true;s.fabric={give:0};
 s.length=s.pattern.map(()=>0);
 if(seed%3===0)s.gap[5]=0;
 if(seed%5===0)s.world[3].copy(s.world[2]);
 if(seed%7===0)s.t.geo.index.array.reverse();
 api.init331(s);s.slot339=api.make339(s);
 return s;
}
const elapsed=[0,0];
for(let i=1;i<=72;i++){
 const pair=[build(i),build(i)];
 for(let j=0;j<2;j++){
  for(const k of i%2?[0,1]:[1,0]){
   const t=performance.now();
   [base,api.unfold320][k](pair[k]);
   elapsed[k]+=performance.now()-t;
  }
  for(const key of ['world','lining','calls'])assert.deepStrictEqual(pair[0][key],pair[1][key],key+' '+i);
  for(const s of pair){s.calls=0;s.world[7].x+=.002}
 }
}
const stats=env.unfoldStats347;
console.log(stats,elapsed);
assert(stats.jobs>0&&stats.reverted>0&&stats.changed>stats.reverted&&!stats.fallback);
