const {test} = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const root = path.resolve(__dirname, "../..");
const source = fs.readFileSync(path.join(root, "tools/character-room/room.js"), "utf8");
function section(from, to) {
  const start = source.indexOf(from);
  const stop = source.indexOf(to, start);
  assert.ok(start >= 0 && stop > start, from);
  return source.slice(start, stop);
}
const viewer = fs.readFileSync(path.join(root, "character-viewer.js"), "utf8");
const start = viewer.indexOf("const icons =");
const script = new vm.Script([
  viewer.slice(start, viewer.indexOf("};", start) + 2),
  section("const adventure=", " fold(motionPanel"),
  section("const grips=", " const mainTabs="),
  section("const library=", " const groups="),
  section(" Object.assign(icons", " let clipKeys"),
  section("function attackSequence(", " const sequencePanel="),
  "({groups:library,basic:basicNames,presets,pictogram,iconFor,equipment,weapons})",
].join("\n"));
const {groups,basic,presets,pictogram,iconFor} = script.runInNewContext({window:{}});
const items = [basic, ...Object.values(groups)];
const ids = items.flatMap(Object.keys);
const labels = items.flatMap(Object.values);

test("each action has one category and a unique menu label", () => {
  assert.equal(new Set(ids).size, ids.length);
  assert.equal(new Set(labels).size, ids.length);
  assert.ok(ids.length >= 218);
  const window = {};
  vm.runInNewContext(fs.readFileSync(path.join(root, "catalog.js"), "utf8"), {window});
  for (const {id} of window.COSMI_CATALOG.ACTIONS.character) assert.ok(ids.includes(id), id);
});

const fittedPlayer = path.join(root, "Art/_incoming/astraArt18/fitting/motion810f/studio.js");
function equippedMenu() {
  if (!fs.existsSync(fittedPlayer)) return null;
  const text = fs.readFileSync(fittedPlayer, "utf8");
  const json = text.match(/combat794=(\{[^\n]+?\});/);
  assert.ok(json, "Expected a serialized weapon menu");
  return JSON.parse(json[1]);
}
const menu = equippedMenu();

test("presets resolve to registered or equipped clips", () => {
  for (const sequence of Object.values(presets)) {
    const steps = sequence.split(" ");
    assert.ok(steps.length > 1);
    for (const step of steps) {
      if (ids.includes(step)) continue;
      assert.match(step, /^(adv|def|hit|atk)_/);
      if (menu) assert.ok(menu["chr_" + step], step);
    }
  }
});

test("the local 790 inventory is covered when installed", t => {
  const file = path.join(root, "Art/_incoming/astraArt18/fitting/motion790/amemori_sumiha.glb");
  if (!fs.existsSync(file)) return t.skip("Local fitting study unavailable");
  const fd = fs.openSync(file, "r");
  try {
    const header = Buffer.alloc(20);
    fs.readSync(fd, header);
    const json = Buffer.alloc(header.readUInt32LE(12));
    fs.readSync(fd, json);
    const animations = JSON.parse(json).animations;
    assert.equal(animations.length, 218);
    for (const {name} of animations) assert.ok(ids.includes(name.replace(/^chr_/, "")), name);
  } finally {
    fs.closeSync(fd);
  }
});

test("compact action pictograms are distinct without text", () => {
  const seen = new Map();
  for (const [group, actions] of Object.entries(groups)) {
    for (const id of Object.keys(actions)) {
      const graphic = pictogram(id, iconFor("chr_" + id, group));
      assert.ok(graphic.shape, id);
      const {shape, action, offhand, mirror, detail} = graphic;
      const key = JSON.stringify({shape, action, offhand, mirror, detail});
      assert.ok(!seen.has(key), id + " duplicates " + seen.get(key));
      seen.set(key, id);
    }
  }
});

test("moving or removing duplicate steps tracks the playing occurrence", () => {
  const start = source.indexOf("function changeStep(");
  const end = source.indexOf("const stepIndex=", start);
  const context = {
    queue: ["walk", "run", "walk", "idle"], sequenceIndex: 2,
    tooltip: {}, drawQueue() {},
  };
  vm.runInNewContext(source.slice(start, end), context);
  context.changeStep(0, 3);
  assert.deepEqual(context.queue, ["run", "walk", "idle", "walk"]);
  assert.equal(context.sequenceIndex, 1);
  context.changeStep(1, 3);
  assert.equal(context.sequenceIndex, 3);
  context.changeStep(2, null);
  assert.deepEqual(context.queue, ["run", "idle", "walk"]);
  assert.equal(context.sequenceIndex, 2);
});

test("weapon and shield stay together across actions, trials and speed changes", () => {
  const {equipment, weapons, pictogram: draw} = script.runInNewContext({window:{armed803:{menu:{}}}});
  for (const {icon, label} of weapons) assert.ok(equipment[icon], label);
  for (const [stem, blade] of [["sword_shield_guard",equipment.pairSword],["axe_1h",equipment.pairAxe]]) {
    for (const id of ["adv_@_walk","adv_@_run","def_@_block","hit_@_side","atk_@_dash"]) {
      const graphic = draw(id.replace("@", stem));
      assert.equal(graphic.shape, blade);
      assert.equal(graphic.offhand, equipment.plate);
      assert.ok(graphic.action && graphic.detail);
    }
  }
  assert.equal(draw("block").offhand, equipment.plate);
  assert.equal(draw("atk_sword_1h_front").offhand, undefined);
  assert.equal(draw("atk_axe_1h_sweep", null, [,,, "Axe"]).offhand, undefined);
  for (const [id, count] of [["walk",1],["run",2]]) {
    const bare = draw(id, id);
    assert.equal(bare.detail.match(/M/g).length, count);
    assert.equal(draw("adv_sword_shield_guard_"+id).detail, bare.detail);
    const trial = draw(id, null, [,,, "Sword","MirrorShield"]);
    assert.equal(trial.detail, bare.detail);
    assert.equal(trial.offhand, equipment.plate);
  }
});

test("impact cues follow the first strike independently of travel and hand", () => {
  for (const [clip, mark] of Object.entries({
    sword_2h_front:"down", sword_2h_dash:"left", sword_shield_guard_jump:"down",
    sword_shield_guard_dash:"left", axe_1h_roll:"down", spear_2h_dash:"forward",
    spear_2h_whirlwind_loop:"forward", dual_cross:"cross", dual_flurry_finish:"down",
    melee_sweep_l:"right", melee_sweep_r:"left", bow_cone_jump:"fan", bow_arc_dash:"lob",
  })) assert.equal(pictogram("atk_"+clip).mark, mark, clip);
  assert.notEqual(pictogram("adv_bow_line_jump").action, pictogram("atk_bow_line_jump").action);
});

test("the equipped menu keeps the same weapon through every phase", t => {
  if (!menu) return t.skip("Local 810F player unavailable");
  const {pictogram: draw} = script.runInNewContext({window:{armed803:{menu}}});
  const kits = new Map();
  const seen = new Map();
  for (const [name, row] of Object.entries(menu)) {
    if (row.baseClip) continue;
    const {shape, offhand, action, detail, mirror} = draw(name.slice(4));
    assert.ok(shape && action && detail, name);
    if (!kits.has(row.stem)) kits.set(row.stem, [shape, offhand]);
    assert.deepEqual([shape, offhand], kits.get(row.stem), name);
    const key = JSON.stringify([shape, offhand, action, detail, mirror]);
    assert.ok(!seen.has(key), name + " duplicates " + seen.get(key));
    seen.set(key, name);
  }
  assert.equal(kits.size, 40);
});

test("guard, impact, counter and break use distinct cues with the same shield kit", () => {
  const {pictogram: draw, equipment} = script.runInNewContext({window:{armed803:{menu:{}}}});
  const actions = ["def_sword_shield_guard_guard", "def_sword_shield_guard_block",
    "def_sword_shield_guard_parry", "block", "block_hit", "perfect_block", "shield_break",
    "guard_break", "wpn_sword_1h_block", "crouch_block"];
  const cues = new Set();
  for (const id of actions) {
    const {shape, offhand, action, detail} = draw(id);
    assert.equal(shape, equipment.pairSword);
    assert.equal(offhand, equipment.plate);
    assert.ok(action && detail, id);
    cues.add(JSON.stringify([action, detail]));
  }
  assert.equal(cues.size, actions.length);
});

test("sequence phase changes keep the strike direction visible", () => {
  for (const [stem, mark] of [["sword_2h_whirlwind","left"], ["spear_2h_whirlwind","forward"]]) {
    const phases = ["", "_start", "_loop", "_finish"].map(suffix => pictogram("atk_"+stem+suffix));
    assert.ok(phases.every(p => p.mark === mark && p.action && p.detail));
    assert.equal(new Set(phases.map(p => p.action)).size, phases.length);
  }
});
