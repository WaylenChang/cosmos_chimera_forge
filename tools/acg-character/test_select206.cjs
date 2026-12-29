const fs=require('node:fs'),assert=require('node:assert/strict');
const V=require('../../vendor/three.min.js').Vector3;
const source=fs.readFileSync(process.argv[2],'utf8');
let block=fs.readFileSync(require('node:path').join(__dirname,'select206.js'),'utf8').replaceAll('\r\n','\n');
if(source.includes('function bounded215(')){
 const bounds=source.slice(source.indexOf(' function bounded215('),source.indexOf(' function contact201('));
 const start=source.indexOf(' let recover206=');
 block=bounds+source.slice(start,source.indexOf(' // A material column',start));
 assert(start>0&&block.includes('bounded215(trial,first,tolerance)'));
}else assert(source.includes(block));
assert(source.includes('trace163("surface");select206();'));
assert(!/chr_|\.clip|\.motion/.test(block));
const make=()=>[[new V()],[new V()]];
const copy=(out,input)=>out.forEach((f,i)=>f[0].copy(input[i][0]));
const build=Function('V','rest','draw154','dirs172','copy185','run',
 'const contact201=()=>run(recover206);'+block+'return select206;');
function check(shortening,patch,accept){
 const draw=make(),field=make();
 let calls=0;
 const solve=retry=>{
  calls++;
  assert.deepEqual(draw,make());
  draw.forEach(p=>p[0].setScalar(retry?2:1));
  field.forEach(p=>p[0].setScalar(retry?4:3));
  const state={energy:1,peak:[.02,.02],tension:[.01,.01],hem:.02,shortening,hits:0,residual:.00008};
  return retry?{...state,energy:.8,hem:.01,...patch}:state;
 };
 const select=build(V,make(),draw,field,copy,solve);
 for(let n=1;n<=2;n++){
  copy(draw,make());
  select();
  assert.equal(calls,n*(shortening>.01?2:1));
  for(let f=0;f<2;f++){
   assert.equal(draw[f][0].x,accept?2:1);
   assert.equal(field[f][0].z,accept?4:3);
  }
 }
}
check(.01,{},false);
check(.03,{},true);
for(const bad of [{energy:1},{hem:.021},{hits:1},{residual:.0002},{peak:[.02,.021]},{tension:[.0101,.004]}])check(.03,bad,false);
