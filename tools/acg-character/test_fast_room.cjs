// Run after fast_room.py. Check the production query against a full scan.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const T = require('../../vendor/three.min.js');
const src = fs.readFileSync(__dirname + '/../../Art/_incoming/astraArt18/fitting/rain82perf93/studio.js','utf8');
const start = src.indexOf('  const tris=[];\n  // Keep triangle order');
assert(start >= 0);
const ray = new T.Ray(), hit = new T.Vector3();
const {tris, refit, query} = new Function('T','ray','hit',
  src.slice(start,src.indexOf('  function distance(v,n)',start)) +
  'return {tris,refit,query}')(T,ray,hit);

let seed = 92;
function random() {
  seed = (Math.imul(seed,1664525) + 1013904223) >>> 0;
  return seed / 4294967296;
}
const point = () => new T.Vector3(random(),random(),random()).multiplyScalar(.12);
for (const count of [0, 129, 5, 64]) {
  tris.length = 0;
  for (let i=0;i<count;i++) {
    const a=point(), b=point(), c=point();
    const {min,max}=new T.Box3().setFromPoints([a,b,c]).expandByScalar(.046);
    tris.push({a,b,c,sleeve:i%3===0,x0:min.x,x1:max.x,y0:min.y,y1:max.y,z0:min.z,z1:max.z});
  }
  refit(1,0,count);
  for (let i=0;i<1000;i++) {
    const v=point(), skip=i%2===0, limit=skip?.074:.084;
    const n=i%4===0 ? new T.Vector3(0,0,1) : point().subScalar(.06).normalize();
    ray.origin.copy(v).addScaledVector(n,skip?.044:.046);
    ray.direction.copy(n).negate();
    let expected=limit;
    for (const f of tris) {
      if (skip && f.sleeve) continue;
      if (ray.intersectTriangle(f.a,f.b,f.c,false,hit))
        expected=Math.min(expected,ray.origin.distanceTo(hit));
    }
    assert.equal(query(v,skip,limit),expected);
  }
}
console.log('4000 nearest-hit checks passed');
