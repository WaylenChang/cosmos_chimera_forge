const fs=require('node:fs'),assert=require('node:assert/strict'),V=require('../../vendor/three.min.js').Vector3;
const code=fs.readFileSync(process.argv[2],'utf8');
const i=code.indexOf(' let extra285='),j=code.indexOf(' function rim208()',i);
assert(i>=0&&j>i);
const block=code.slice(i,j);
assert(!/chr_|clip|motion/.test(block));
const grid=x=>[[new V(x,0,0)],[new V(x,0,0)]];
const copy=(out,src)=>out.forEach((f,k)=>f[0].copy(src[k][0]));
function check(load,patch,hit,keep,run=true){
 const draw=grid(1),dirs=grid(2),surface=grid(3);
 const first={load,energy:4,peak:[.006,.07],stretch286:[.02,.22],residual:.00008};
 const second={load:.035,energy:2,peak:[.009,.01],stretch286:[.033,.035],residual:.00008,...patch};
 let calls=0;
 const solve=Function('V','rest','draw154','dirs172','surface206','copy185','strain201','resolve196','select206',
   block+';return ()=>{refine285();return extra285}')(V,grid(0),draw,dirs,surface,copy,
    ()=>calls?second:first,()=>calls&&hit,()=>{
     assert.deepEqual(draw,grid(3));calls++;copy(draw,grid(4));copy(dirs,grid(5));
    });
 assert.equal(solve(),false);
 assert.equal(calls,Number(run));assert.deepEqual(draw,grid(keep?4:1));assert.deepEqual(dirs,grid(keep?5:2));
}
check(.04,{},false,false,false);
check(.22,{},false,true);
check(.22,{},true,false);
for(const patch of [{load:.23},{energy:4.1},{stretch286:[.041,.035]},{stretch286:[.039,.23]},{peak:[.008,.072]},{residual:.00009}])
 check(.22,patch,false,false);
console.log('Refinement bounds, contact and paired rollback passed');
