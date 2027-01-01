// Exercise the production migration against disposable storage, without opening the user's lab.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { test } = require('node:test');

const code = fs.readFileSync(path.join(__dirname, 'animation-lab.js'), 'utf8');
const hook = 'const extras=';
assert.equal(code.split(hook).length, 2, 'Locate the storage declarations before testing migration');
const element = { style: {} };
const document = {
  createElement: () => element, head: { append() {} }, body: { append() {} }, addEventListener() {}
};
const lab = vm.runInNewContext(
  code.replace(hook, 'return {recoverMarks, stateKey, storage};\n' + hook) + '\ncreateAnimationLab()',
  { document, structuredClone }
);
const { stateKey: key, storage: legacy } = lab;
const sample = (film, start) => ({ key: film, cutIn: start, cutOut: start + 2 });

function fixture() {
  const current = {
    schema: 3,
    videos: { swing: [{ ...sample('a', 3), super: true }], thrust: [sample('a', 8)] },
    skeletons: { swing: { ...sample('b', 4), variant: 'current' } },
    classification: { videos: { swing: { excluded: false } }, skeletons: {} }
  };
  const rows = new Map([
    [key, JSON.stringify(current)],
    ['cosmos.animationLab.v2', JSON.stringify({
      videos: { swing: sample('c', 1), thrust: sample('a', 0) },
      skeletons: { swing: { ...sample('b', 0), variant: 'older' } }
    })],
    [legacy, JSON.stringify({ swing: sample('excluded', 0) })],
    [legacy + '.bones', JSON.stringify({ thrust: sample('a', 6) })]
  ]);
  return { current, rows, db: { getItem: k => rows.get(k) ?? null, setItem: (k, v) => rows.set(k, v) } };
}

test('Merge missing choices once and preserve exclusions, ranges, preference and skeleton method', () => {
  const { current, rows, db } = fixture();
  lab.recoverMarks(db);
  const result = JSON.parse(rows.get(key));
  assert.deepEqual(JSON.parse(rows.get(key + '.beforeRecovery1')).current, current);
  assert.deepEqual(result.videos.swing, [...current.videos.swing, sample('c', 1)]);
  assert.deepEqual(result.videos.thrust, current.videos.thrust);
  assert.deepEqual(result.skeletons.swing, current.skeletons.swing);
  assert.deepEqual(result.skeletons.thrust, sample('a', 6));
  result.videos.swing.pop();
  rows.set(key, JSON.stringify(result));
  lab.recoverMarks(db);
  assert.deepEqual(JSON.parse(rows.get(key)), result);
});

test('An edit made during recovery survives', () => {
  const { current, rows, db } = fixture();
  current.videos.swing.push(sample('new', 9));
  const write = db.setItem;
  db.setItem = (k, v) => {
    write(k, v);
    if (k === key + '.beforeRecovery1') rows.set(key, JSON.stringify(current));
  };
  assert.throws(() => lab.recoverMarks(db), /changed during recovery/);
  assert.deepEqual(JSON.parse(rows.get(key)), current);
  assert.equal(db.getItem(key + '.recovery1'), null);
});

test('Failure to save a backup preserves the current data', () => {
  const { current, rows, db } = fixture();
  db.setItem = () => { throw new Error('Storage full'); };
  assert.throws(() => lab.recoverMarks(db), /Storage full/);
  assert.deepEqual(JSON.parse(rows.get(key)), current);
  assert.equal(db.getItem(key + '.recovery1'), null);
});

test('film order keeps unknown dates behind dated picks and ahead of unmarked films', () => {
  const fragment = code.slice(code.indexOf(' const filmNames='), code.indexOf(' let descending=false;'));
  const compare = vm.runInNewContext(fragment + '\ncompareFilms');
  const rows = [
    {original:0, name:'Clip 10', count:0},
    {original:1, name:'Clip 2', count:1},
    {original:2, name:'Clip 3', count:1, marked:10},
    {original:3, name:'Clip 4', count:1, marked:20}
  ];
  const order = (key, reverse) => [...rows].sort((a,b)=>compare(a,b,key,reverse)).map(r=>r.original);
  assert.deepEqual(order('marked',true),[3,2,1,0]);
  assert.deepEqual(order('marked',false),[2,3,1,0]);
  assert.deepEqual(order('name',false),[1,2,3,0]);
  assert.deepEqual(order('count',true),[1,2,3,0]);
  assert.deepEqual(order('original',true),[3,2,1,0]);
});

test('cropped footage stays in storage but is hidden from video and skeleton choices', () => {
  const fixture = { swing: [{key:'e14',super:true,cutIn:1,cutOut:2},{key:'nio38'}] };
  const api = vm.runInNewContext(code.replace(hook,
    'picks=fixture;bones={swing:fixture.swing[0]};return {visiblePicks,visibleRig,snapshot};\n'+hook)
    +'\ncreateAnimationLab()', {document,fixture});
  assert.equal(api.visiblePicks('swing').length,1);
  assert.equal(api.visiblePicks('swing')[0].key,'nio38');
  assert.equal(api.visibleRig('swing'),undefined);
  assert.equal(api.snapshot().videos.swing[0].super,true);
  assert.equal(api.snapshot().skeletons.swing.cutOut,2);
});
