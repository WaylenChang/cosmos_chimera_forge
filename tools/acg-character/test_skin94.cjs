const assert = require('node:assert/strict');
const fs = require('node:fs');
const THREE = require('../../vendor/three.min.js');
const {normals94,groups94} = new Function('THREE',
  fs.readFileSync(__dirname+'/room_skin94.js','utf8') +
  '\nreturn {normals94,groups94}')(THREE);

for (const g of [new THREE.SphereGeometry(1,64,32),new THREE.BoxGeometry(1,1,1),
                 new THREE.PlaneGeometry(2,1,14,28).toNonIndexed()]) {
  const reference=g.clone();
  for (let i=0;i<4;i++) {
    const p=g.attributes.position;
    for(let j=0;j<p.count;j++)p.setZ(j,Math.sin(i+j*.5));
    reference.attributes.position.copy(p);
    reference.computeVertexNormals();
    normals94(g);
    assert.deepEqual(g.attributes.normal.array, reference.attributes.normal.array);
  }
}

const g=new THREE.BufferGeometry();
const indices=new THREE.Uint16BufferAttribute([1,2,0,0,1,2,0,0,2,1,0,0],4);
const weights=new THREE.Float32BufferAttribute([.5,.5,0,0,.5,.5,0,0,.5,.5,0,0],4);
g.setAttribute('skinIndex',indices);
g.setAttribute('skinWeight',weights);
const piece={g};
const ids=groups94(piece);
assert.equal(ids[0],ids[1]);
assert.notEqual(ids[0],ids[2]);
weights.setXYZW(1,.25,.75,0,0);
weights.needsUpdate=true;
const updated=groups94(piece);
assert.notEqual(updated[0],updated[1]);
console.log('Normal buffers match Three.js and weight edits invalidate the grouping.');
