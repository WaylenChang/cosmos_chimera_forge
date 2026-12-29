const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

test('an accessory can change as a unit while its parts keep their own controls', () => {
  const source = readFileSync(path.join(__dirname, '../../character-viewer.js'), 'utf8');
  const bindings = source.slice(source.indexOf('$("wardrobeSlot").onchange'), source.indexOf('function selectLayer('));
  const controls = {wardrobeSlot: {options: []}, wardrobeStyle: {options: [{}, {}, {}]}};
  const entries = [
    {slot: 'backpack'}, {slot: 'pack_straps', ownerSlot: 'backpack'},
    {slot: 'strap_sliders', ownerSlot: 'backpack'}, {slot: 'waist_tag'}
  ].map(entry => ({...entry, layer: 'clothes', baseGeometry: {}, alternateGeometry: {}, mesh: {userData: {}}}));
  const asset = {model: {userData: {}}, meshInfo: entries, outfit: new Map()};
  vm.runInNewContext(bindings, {
    $: id => controls[id], asset, views: [{scene: {}, meshes: entries}],
    state: {layer: 'dressed', part: 'full'}, updateControls() {}, rememberView() {}
  });
  function choose(slot, style) {
    controls.wardrobeSlot.value = slot;
    controls.wardrobeSlot.onchange();
    controls.wardrobeStyle.value = style;
    controls.wardrobeStyle.onchange();
  }
  const [pack, straps, sliders, tag] = entries;
  choose('backpack', 'alternate');
  for (const part of [pack, straps, sliders]) assert.equal(part.mesh.geometry, part.alternateGeometry);
  assert.equal(tag.mesh.geometry, tag.baseGeometry);
  choose('strap_sliders', 'off');
  assert.equal(sliders.mesh.visible, false);
  assert.equal(straps.mesh.visible, true);
  choose('backpack', 'off');
  choose('pack_straps', 'alternate');
  for (const part of [pack, straps, sliders]) assert.equal(part.mesh.visible, false);
  assert.equal(tag.mesh.visible, true);
  choose('backpack', 'original');
  for (const part of [pack, straps, sliders]) {
    assert.equal(part.mesh.visible, true);
    assert.equal(part.mesh.geometry, part.baseGeometry);
  }
});
