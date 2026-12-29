const fs=require('node:fs'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const src=fs.readFileSync(process.argv[2],'utf8');
const kernel=src.slice(src.indexOf(' function crown208('),src.indexOf(' function rim208('));
assert(kernel.length>1000 && !/chr_|\.clip|\.motion/.test(kernel));
const crown=Function('THREE','V',kernel+'return crown208;')(THREE,V);
const grid=[0,1].map(f=>Array.from({length:114},(_,i)=>{
 const x=i%57;
 return new V(.005*x,i>=57?.025:.008*Math.sin(x*Math.PI/4),i>=57?(f?-.003:.003):0);
}));
const cut=grid.map(row=>row.map(p=>p.clone()));
const field=grid.map((row,f)=>row.map(()=>new V(0,0,f?-1:1)));
const gauge=grid.map(row=>row.map(()=>.001));
const run=()=>crown(grid,cut,field,1,16,.24,[1,-1],gauge);
assert(!run());
assert.deepEqual(grid,cut);
for(const row of grid)for(let i=1;i<56;i++)row[i].y*=.12;
const before=grid.map(row=>row.map(p=>p.clone()));
assert(run());assert(!grid[0][2].equals(before[0][2]));
for(let f=0;f<2;f++){
 for(let i=0;i<57;i++){
  const p=grid[f],q=before[f];
  assert(p[i+57].equals(q[i+57]));
  assert(p[i].distanceTo(grid[1-f][i])<1e-12);
  assert(Math.abs(p[i].distanceTo(p[i+57])-q[i].distanceTo(q[i+57]))<1e-12);
  assert(Math.abs(field[f][i].length()-1)<1e-12);
 }
}
console.log('Shared seam, length, supports and lining passed');
