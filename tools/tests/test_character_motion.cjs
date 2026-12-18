const {test} = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const THREE = require("../../vendor/three.min.js");
const source = fs.readFileSync(path.resolve(__dirname, "../../character-viewer.js"), "utf8");
const runtime = source.slice(source.indexOf("function snapshotPose("),source.indexOf("function clipTime("));

function fixture(periodic) {
  const bone = new THREE.Bone();
  bone.name = "Root";
  const mesh = new THREE.Mesh();
  mesh.morphTargetInfluences = [0];
  const clip = new THREE.AnimationClip("test", 1, [
    new THREE.VectorKeyframeTrack(".position", [0,.5,1], [0,0,0, 0,1,0, 0,periodic ? 0 : 2,0]),
    new THREE.QuaternionKeyframeTrack(".quaternion", [0,.5,1], [0,0,0,1, .6,0,0,.8, 0,0,0,1])
  ]);
  const mixer = new THREE.AnimationMixer(bone);
  mixer.clipAction(clip).setLoop(THREE.LoopOnce,1).play().clampWhenFinished = true;
  const view = {clip,mixer,root:bone,restRootLocal:bone.position.clone(),
    bones:new Map([["Root",bone]]),meshes:[{mesh}]};
  const asset = {cycles:new Set(periodic ? ["test"] : [])};
  const api = vm.runInNewContext(runtime + "\n({snapshotPose,sampleMotion,recoverySeconds,switchSeconds})",{THREE,asset});
  asset.neutralPose = api.snapshotPose(view);
  return {api,view,bone,mesh,at:t=>{api.sampleMotion(view,t);return bone.position.y}};
}

test("cyclic motion keeps phase without accumulating offsets", () => {
  const {at} = fixture(true);
  assert.equal(at(.25), .5);
  assert.equal(at(1000.25), .5);
  assert.ok(Math.abs(at(.999999) - at(1.000001)) < .00001);
});

test("one-shots retain their last sample and recover through idle before replay", () => {
  const {at,api} = fixture(false);
  const r = api.recoverySeconds;
  assert.equal(at(1), 2);
  assert.ok(at(1+r/2) > 0 && at(1+r/2) < 2);
  assert.ok(Math.abs(at(1+r)) < 1e-6);
  assert.ok(Math.abs(at(1+2*r)) < 1e-6);
  assert.ok(Math.abs(at(1+2*r+.25) - .5) < 1e-6);
});

test("an interrupted switch carries the visible pose and leaves no stale morph values", () => {
  const {api,view,bone,mesh,at} = fixture(true);
  const prior = api.snapshotPose(view);
  prior.bones[0].position.y = 2;
  prior.weights[0][0] = 1;
  view.transition = prior;
  assert.equal(at(0), 2);
  at(.08);
  const visible = api.snapshotPose(view);
  view.transition = visible;
  assert.equal(at(0),visible.bones[0].position.y);
  assert.equal(mesh.morphTargetInfluences[0],visible.weights[0][0]);
  assert.ok(bone.quaternion.angleTo(visible.bones[0].quaternion) < .00001);
  at(api.switchSeconds);
  assert.equal(mesh.morphTargetInfluences[0],0);
  assert.equal(view.transition,null);
});
