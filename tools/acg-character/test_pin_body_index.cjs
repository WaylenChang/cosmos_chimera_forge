'use strict';
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {test} = require('node:test');
const {pinBodyIndex} = require('./pin_body_index.js');

function body() {
  const array = new Uint32Array([0, 1, 2, 2, 3, 0]);
  const geometry = {
    drawRange: {start: 0, count: Infinity},
    index: {array},
    attributes: {
      position: {count: 4},
      skinIndex: {array: new Uint16Array([0, 0, 1, 1])},
      skinWeight: {array: new Float32Array([1, 1, 1, 1])}
    }
  };
  return {mesh: {geometry, skeleton: {}}, sha: createHash('sha256').update(array).digest('hex')};
}

test('same length with a stale tail is rejected, even with the draw range restored', async () => {
  const {mesh, sha} = body();
  const pin = await pinBodyIndex(mesh, sha);
  const live = mesh.geometry.index.array;
  live.set([2, 3, 0], 0);
  assert.throws(() => pin.verify(live), /Partial/);
  await assert.rejects(pinBodyIndex(mesh, sha), /topology/);
  const corrected = pin.copyFor(mesh);
  assert.equal(pin.verify(corrected).vertices, 4);
  corrected[0] = 2;
  assert.throws(() => pin.verify(corrected));
  assert.equal(pin.copyFor(mesh)[0], 0);
  assert.equal(live[0], 2);
});

test('reject masked entry, changed vertex bindings and remounts', async () => {
  const {mesh, sha} = body();
  const pin = await pinBodyIndex(mesh, sha);
  mesh.geometry.drawRange.count = 3;
  await assert.rejects(pinBodyIndex(mesh, sha), /unmasked/);
  assert.throws(() => pin.copyFor({...mesh}), /changed/);
  mesh.geometry.attributes.skinIndex.array[2] = 0;
  assert.throws(() => pin.copyFor(mesh), /binding/);
});
