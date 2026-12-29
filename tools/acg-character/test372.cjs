const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const dir=__dirname+'/../../Art/_incoming/astraArt18/fitting/';
const source=room=>fs.readFileSync(dir+room+'/studio.js','utf8');
const block=(src,a,b)=>{
 const i=src.indexOf(a),j=src.indexOf(b,i);
 assert(i>=0&&j>i,a);return src.slice(i,j);
};
const room='perf372';
const src=source(room),release=source('release-326');
const fixture=Function('V',block(fs.readFileSync(__dirname+'/test328.cjs','utf8'),'function fixture(','let moves')+'return fixture')(V);
const ref=Function('V','THREE',block(release,'function recover317(',' function count317(')+'return recover317')(V,THREE);
const count=s=>Number(s.block===s.calls++);
const recover=s=>ref(s,count,()=>null);
const thigh={intersects:s=>!!count(s),recover};
const original=Function('V','thigh',block(release,' function unfold320(',' function tangent318(')+'return unfold320')(V,thigh);
const wasm=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(dir+room+'/strip329.wasm'))).exports;
const env={};
const api=Function('V','cloth331','window','thigh',
 block(src,' function init331(',' function solve331(')+
 block(src,' function make339(',' function batch339(')+
 block(src,' const stats347=',' function tangent318(')+
 'return {recover372,unfold320,init331,make339}')(V,wasm,env,thigh);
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
for(let seed=1;seed<=144;seed++){
 const pair=[build(seed),build(seed)];
 for(let round=0;round<2;round++){
  const [a,b]=pair;
  for(const k of seed%2?[0,1]:[1,0]){
   const t=performance.now();
   if(k)b.clear=api.recover372(b);else recover(a);
   elapsed[k]+=performance.now()-t;
  }
  for(const key of ['world','lining'])assert.deepStrictEqual(a[key],b[key],key+' recovery '+seed);
  // The broad-phase veto represents the same surface until a vertex moves.
  a.block=b.block=-1;
  original(a);api.unfold320(b,b.clear);
  for(const key of ['world','lining'])assert.deepStrictEqual(a[key],b[key],key+' unfold '+seed);
  for(const s of pair){s.calls=0;s.world[7].x+=.002}
 }
}
const stats=env.recovery372;
console.log(stats,elapsed);
assert(stats.clear>0&&stats.loaded>0&&stats.changed>stats.reverted&&stats.reverted>0);
