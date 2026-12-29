const fs=require('node:fs'),assert=require('node:assert/strict');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const src=fs.readFileSync(__dirname+'/../../Art/_incoming/astraArt18/fitting/focus320_turn/player.js','utf8');
const route=src.slice(src.indexOf(' function routes319('),src.indexOf(' function tangent318('));
assert(!route.includes('chr_'));
const bend=Function('V','THREE',route+';return bend319')(V,THREE);
for(const side of [-1,1])for(const give of [0,.08])for(const gain of [.1,.65,1]){
 const axis=new V(0,0,side),normal=new V(0,1,0),a=new V();
 for(let k=0;k<1000;k++){
  const root=new V(0,k*.00013,.12*side);
  const prev=root.clone().add(new V(.004,-.002,-.013*side));
  const pos=root.clone().add(new V(Math.sin(k),Math.cos(k),Math.sin(3*k)).setLength(.014));
  const s={width:1,world:[prev,root,pos],fabric:{give},route319:{normal,axis,a,gain}};
  const before=s.world.map(p=>p.clone());
  bend(s,2,pos,root,.014);
  assert(prev.equals(before[0])&&root.equals(before[1]));
  assert(Math.abs(pos.distanceTo(root)-.014)<1e-12);
  assert(pos.y>=before[2].y-1e-12);
  if(before[2].y>=.093)assert(pos.equals(before[2]));
 }
}
console.log('12000 supported segments passed');
