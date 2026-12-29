// Smoke-test exported curves with the same loader as the local fitting room.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
global.THREE = require('../../vendor/three.min.js');
require('../../vendor/GLTFLoader.js');
const bytes = fs.readFileSync(process.argv[2]);
const hash = createHash('sha256').update(bytes).digest('hex');
async function run() {
  const result = await new Promise((resolve, reject) =>
    new THREE.GLTFLoader().parse(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength),'',resolve,reject));
  const root = result.scene.getObjectByName('Root');
  const names = new Set();
  root.traverse(b => {
    assert(!b.isMesh && !names.has(b.name));
    names.add(b.name);
  });
  assert.equal(names.size,53);
  assert.equal(new Set(result.animations.map(c=>c.name)).size,Number(process.argv[3]||213));
  const mixer = new THREE.AnimationMixer(root);
  let samples = 0;
  for (const clip of result.animations) {
    assert(clip.duration>0 && clip.validate(),clip.name);
    const rotations = new Set();
    for (const track of clip.tracks) {
      const [name,prop] = track.name.split('.');
      assert(names.has(name),track.name);
      if(prop==='quaternion') rotations.add(name);
    }
    assert.equal(rotations.size,53);
    const action = mixer.clipAction(clip);
    action.setLoop(THREE.LoopOnce,1);
    action.clampWhenFinished=true;
    action.play();
    for(let i=0;i<=Math.ceil(clip.duration*30-1e-5);i++){
      mixer.setTime(Math.min(i/30,clip.duration));
      root.updateMatrixWorld(true);
      root.traverse(b=>{
        assert(b.matrixWorld.elements.every(Number.isFinite),clip.name);
        assert(Math.abs(b.quaternion.length()-1)<.0001,b.name);
      });
      samples++;
    }
    action.stop();
    mixer.uncacheClip(clip);
  }
  console.log(JSON.stringify({sha256:hash,loader:THREE.REVISION,clips:result.animations.length,nodes:names.size,samples}));
}
run().catch(e=>{console.error(e);process.exitCode=1});
