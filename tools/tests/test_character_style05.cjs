const {test} = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const {readFileSync} = require("node:fs");
const path = require("node:path");
const THREE = require("../../vendor/three.min.js");
const window = {};
const read = file => readFileSync(path.join(__dirname,"../..",file),"utf8");
vm.runInNewContext(read("character-style05.js"),{window,THREE});
const style = window.CharacterStyle05;

test("a shared skin material keeps separate face and body shaders", () => {
  const shared = new THREE.MeshStandardMaterial({name:"skin",transparent:true,opacity:.65});
  const meshes = ["Head anatomy","Body surface","Brow L"].map(name => {
    const mesh = new THREE.Mesh(new THREE.BufferGeometry(),shared);
    mesh.name = name;
    style.apply(mesh);
    return mesh;
  });
  assert.equal(new Set(meshes.map(m=>m.material.customProgramCacheKey())).size,3);
  for (const mesh of meshes) {
    const prior = mesh.material;
    style.apply(mesh);
    assert.equal(prior,mesh.material);
    assert.equal(prior.opacity,.65);
    const shader = {...THREE.ShaderLib.standard};
    prior.onBeforeCompile(shader);
    assert.match(shader.fragmentShader,/gl_FragColor.rgb = outgoingLight/);
    assert.match(shader.fragmentShader,/#include <premultiplied_alpha_fragment>/);
    assert.equal(shader.fragmentShader.includes("#define STYLE05_SKIN"),mesh===meshes[0]);
  }
});
test("both web entry points load the shared shader before rendering",()=>{
  for(const [name,script] of [["character-skill-demo.html","character-viewer.js"],["index.html","forge.js"]]){
    const page = read(name);
    assert.ok(page.indexOf("character-style05.js")>=0 && page.indexOf("character-style05.js")<page.indexOf(script));
    assert.match(read(script),/CharacterStyle05.apply/);
  }
});
test("cached draw strokes use rest positions and retain the vertex alpha pipeline",()=>{
  const mesh=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshStandardMaterial());
  mesh.geometry.setAttribute("styleRest",new THREE.Float32BufferAttribute([0,1,0],3));
  style.apply(mesh);
  const shader={...THREE.ShaderLib.standard};
  mesh.material.onBeforeCompile(shader);
  assert.match(shader.vertexShader,/rest05 = styleRest/);
  assert.match(shader.fragmentShader,/#include <alphatest_fragment>/);
});
