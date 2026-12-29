const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const code=fs.readFileSync(process.argv[2],'utf8');
const a=code.indexOf(' const lower259='),b=code.indexOf(' function turn163(',a);
assert(a>0&&b>a);
const src=code.slice(a,b);
assert(!/clip|chr_|Left|Right|motion/.test(src));
const bend=Function('V','W',src+'return bend259;')(V,2);
function energy(p){
 let e=0;
 for(let i=5;i<=77;i+=2){
  const u=p[i].clone().sub(p[i-2]).normalize(),v=p[i+2].clone().sub(p[i]).normalize();
  e+=1-u.dot(v);
 }
 return e;
}
function line(t){
 return Array.from({length:82},(_,i)=>new V(.002*Math.sin(t*Math.floor(i/2)),.013*Math.floor(i/2),.004*Math.cos(t*Math.floor(i/2))));
}
for(let k=0;k<64;k++){
 const p=line(k*.05),base=p.map(x=>x.clone()),q=line(0),e=energy(p);
 bend([p,q],k%2);
 assert(energy(p)<=e+1e-12);
 assert.deepEqual(q,line(0));
 if(k)assert(energy(p)<e);
 const net=new V();
 for(let i=0;i<p.length;i++){
  net.add(p[i].clone().sub(base[i]));
  if(!(i%2)||i<3||i>79)assert.deepEqual(p[i],base[i]);
 }
 assert(net.length()<1e-12);
}
const collapsed=line(.1);collapsed[5].copy(collapsed[3]);bend([collapsed],0);
assert(collapsed.every(p=>Number.isFinite(p.lengthSq())));
console.log('64 forward and reverse bending trials, linear momentum, boundaries and collapsed segment passed');
