const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {createHash, webcrypto} = require('node:crypto');
const path = require('node:path');
const vm = require('node:vm');

const source = readFileSync(path.join(__dirname, '../../character-viewer.js'), 'utf8');
const loader = source.slice(source.indexOf('function surfaceSource('), source.indexOf('function poseSurface('));

function fixture(layer) {
  // One point makes the next frame's float centre start at byte 18.
  const data = new ArrayBuffer(36);
  new DataView(data).setFloat32(18, 1.25, true);
  new DataView(data).setInt16(30, -12, true);
  const label = {textContent: 'walk'};
  const clip = {duration: 1/30};
  const view = {clip, tile: {querySelector: () => label}};
  const meta = {rate: 30, points: 1, frames: [2],
    sha256: [createHash('sha256').update(new Uint8Array(data)).digest('hex')]};
  const model = {animations: [clip], parser: {json: {asset: {extras: {reviewSurface: meta}}}}};
  const location = new URL('http://localhost:8687/character-skill-demo.html');
  const fetch = async url => {
    if (url.href === 'http://localhost:8687/v/surfaces/0.motion.bin?rev=1') {
      return {ok: !!layer, arrayBuffer: async () => layer};
    }
    assert.equal(url.href, 'http://localhost:8687/v/surfaces/0.bin?rev=1');
    return {ok: true, arrayBuffer: async () => data};
  };
  const api = vm.runInNewContext(loader + '\n({surfaceSource,loadSurface})',
    {URL, location, fetch, AbortController, crypto: webcrypto});
  const read = (url = '/v/model.glb?rev=1') => api.surfaceSource(model, url);
  return {read, view, label, meta, data, load: () => api.loadSurface(view, read())};
}

test('ordinary and cross-origin GLBs do not request local review data', () => {
  const {read} = fixture();
  assert.equal(read('https://example.org/model.glb'), null);
  assert.equal(read(new ArrayBuffer(8)), null);
  assert.equal(read('/model.bin'), null);
});
test('duration and hash manifest must match the clip table', () => {
  const {read, meta} = fixture();
  meta.frames[0]++;
  assert.throws(() => read(), /時間不符/);
  meta.frames[0]--;
  meta.sha256 = [];
  assert.throws(() => read(), /時間不符/);
});
test('odd vertex counts decode without misaligned typed array views', async () => {
  const {load, view, label} = fixture();
  await load();
  assert.equal(view.pending, false);
  assert.equal(label.textContent, 'walk');
  assert.equal(view.surface.frames[1].center[0], 1.25);
  assert.equal(view.surface.frames[1].offsets[0], -12);
});
test('same-size data from the wrong version is rejected visibly', async () => {
  const {data, load, view, label} = fixture();
  new Uint8Array(data)[0]++;
  await load();
  assert.equal(view.surface, undefined);
  assert.equal(view.pending, false);
  assert.match(label.textContent, /版本不符/);
});

test('physics ranges are disjoint and confined to one frame', () => {
  const {read, meta} = fixture();
  for (const ranges of [[[0,1],[0,1]], [[0,2]], [[-1,1]], [[0,.5]]]) {
    meta.overrideRanges = ranges;
    assert.throws(() => read(), /範圍無效/);
  }
});
test('physics samples replace offsets before verification and preserve centres', async () => {
  const layer = new Int16Array([1,2,3,4,5,6]).buffer;
  const {read, meta, view, load, data} = fixture(layer);
  meta.overrideRanges = [[0,1]];
  const expected = data.slice(0);
  new Uint8Array(expected).set(new Uint8Array(layer,0,6),12);
  new Uint8Array(expected).set(new Uint8Array(layer,6,6),30);
  meta.sha256[0] = createHash('sha256').update(new Uint8Array(expected)).digest('hex');
  assert.equal(read().replaced, 1);
  await load();
  assert.equal(view.surface.frames[1].center[0], 1.25);
  assert.deepEqual([...view.surface.frames[1].offsets], [4,5,6]);
});
test('invalid physics layers never enter playback', async () => {
  for (const layer of [null, new ArrayBuffer(10), new ArrayBuffer(12)]) {
    const {meta, load, view, label} = fixture(layer);
    meta.overrideRanges = [[0,1]];
    await load();
    assert.equal(view.surface, undefined);
    assert.match(label.textContent, /物理資料|版本不符/);
  }
});

test('compressed frame deltas restart at each centre and wrap signed coordinates', async () => {
  const {deflateSync} = require('node:zlib');
  const unpack = vm.runInNewContext(loader + '\nunpackSurface', {DecompressionStream});
  const data = new Int16Array([1,2,3,4,5,6,32766,8,9,3,-11,5, 0,1,2,3,4,5,7,8,9,-4,2,-10]);
  const read = n => unpack(new Response(deflateSync(data)), {encoding:'deflate-xyz-delta',points:2}, n);
  const result = new Int16Array(await read(data.byteLength));
  assert.deepEqual(Array.from(result.slice(9,12)), [-32767,-3,14]);
  assert.deepEqual(Array.from(result.slice(18)), [7,8,9,3,10,-1]);
  await assert.rejects(read(data.byteLength-2), /幀數不符/);
  await assert.rejects(read(data.byteLength+2), /幀數不符/);
  const {read: sourceFor, meta} = fixture();
  meta.encoding='unknown';
  assert.throws(() => sourceFor(), /編碼無效/);
});

test('additional garment points must cover the extension and preserve base frames', async () => {
  const layer = new Int16Array([1,2,3,4,5,6]);
  const {meta, data, view, load, read} = fixture(layer.buffer);
  meta.points=2;
  meta.basePoints=1;
  assert.throws(() => read(), /缺少新增部件/);
  meta.overrideRanges=[[1,1]];
  const final = Buffer.concat([Buffer.from(data,0,18), Buffer.from(layer.buffer,0,6),
    Buffer.from(data,18,18), Buffer.from(layer.buffer,6,6)]);
  meta.sha256=[createHash('sha256').update(final).digest('hex')];
  await load();
  assert.deepEqual(Array.from(view.surface.frames[1].offsets),[-12,0,0,4,5,6]);
  meta.basePoints=3;
  assert.throws(() => read(), /基底無效/);
});

test('mounted releases resolve both sidecars beside the GLB and keep the revision', () => {
  const {read} = fixture();
  const file = vm.runInNewContext(loader + '\nsurfaceFile', {URL});
  const url = read('/__local_drive__/read?path=characters%2Fyeh%2Fmodel.glb&v=3').url;
  for (const name of ['9.bin','9.motion.bin']) {
    const target = file(url,name);
    assert.equal(target.pathname, '/__local_drive__/read');
    assert.equal(target.searchParams.get('path'), 'characters/yeh/surfaces/' + name);
    assert.equal(target.searchParams.get('v'), '3');
  }
  assert.equal(read('/__local_drive__/read?path=bad.bin'), null);
  assert.equal(read('https://example.com/__local_drive__/read?path=model.glb'), null);
});

test('surface draw follows the current outfit and releases obsolete material clones', () => {
  const pose = vm.runInNewContext(source.slice(source.indexOf('function poseSurface('),
    source.indexOf('function clearViews(')) + '\nposeSurface');
  const base = {attributes: {_surface: {}}};
  const draw = {userData: {sample: 0}};
  const disposed = [];
  function material(color, reviewLining) {
    return {color, userData: {reviewLining}, clone() {
      return {color, dispose() { disposed.push(color); }};
    }};
  }
  const original = material('white', true);
  const alternate = material('blue', false);
  const mesh = {geometry: base, visible: true, material: original, isSkinnedMesh: true};
  const entry = {mesh, surfaceDraws: new Map([[base,draw]])};
  for (const current of [original,original,alternate,alternate,original]) {
    mesh.material = current;
    const restore = pose(entry, {}, 0);
    assert.equal(mesh.material.color, current.color);
    assert.equal(!!mesh.material.polygonOffset, current.userData.reviewLining);
    assert.equal(mesh.material.skinning, false);
    restore();
    assert.equal(mesh.material, current);
    assert.equal(mesh.geometry, base);
    assert.equal(mesh.isSkinnedMesh, true);
  }
  assert.deepEqual(disposed, ['white','blue']);
});
