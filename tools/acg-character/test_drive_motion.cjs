"use strict";
const fs = require("node:fs"), path = require("node:path"), assert = require("node:assert/strict");
const THREE = global.THREE = require("../../vendor/three.min.js");
const retarget = require("./drive_motion.js");
const dir = path.resolve(__dirname,"../../Art/_incoming/astraArt18/fitting/drive83");
const {clips} = JSON.parse(fs.readFileSync(path.join(dir,"motions.json")));
assert(clips.length > 0);
assert.equal(new Set(clips.map(c=>c.path)).size,clips.length);
const models = ["roen","yeh_chengxi","amemori_sumiha"].map(role=>{
  const bytes = fs.readFileSync(path.join(dir,"room84",role+".glb"));
  const gltf = JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)));
  const model = new THREE.Group();
  model.userData.rainProfile = gltf.scenes[gltf.scene||0].extras.rainProfile;
  assert.equal(model.userData.rainProfile, role);
  const joints = new Set(gltf.skins.flatMap(s=>s.joints));
  const bones = gltf.nodes.map((n,i)=>{
    const node = new THREE.Bone();
    node.name=joints.has(i)?n.name:"object_"+i;
    if(n.rotation) node.quaternion.fromArray(n.rotation);
    if(n.translation) node.position.fromArray(n.translation);
    return node;
  });
  gltf.nodes.forEach((n,i)=>n.children?.forEach(c=>bones[i].add(bones[c])));
  for(const i of gltf.scenes[gltf.scene||0].nodes)model.add(bones[i]);
  if(role==="amemori_sumiha"){
    function chain(...names){
      for(let i=1;i<names.length;i++)
        assert.equal(model.getObjectByName(names[i]).parent.name,names[i-1],names[i]);
    }
    chain("Root","Hips","Spine","Chest","UpperChest","Neck","Head");
    for(const side of ["Left","Right"]){
      chain("UpperChest",...["Shoulder","UpperArm","LowerArm","Hand"].map(n=>side+n));
      chain("Hips",...["UpperLeg","LowerLeg","Foot","Toes"].map(n=>side+n));
      for(const finger of ["Index","Middle","Ring","Little","Thumb"])
        chain(side+"Hand",...["Proximal","Intermediate","Distal"].map(n=>side+finger+n));
    }
  }
  return model;
});
let moving=0, checked=0;
for(const row of clips){
  const bytes = fs.readFileSync(path.join(dir,"tracks",row.key+".bin"));
  const data = bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength);
  for(const model of models){
    const clip=retarget(model,row,data);
    assert(clip.validate() && Math.abs(clip.duration-row.duration)<.00001,row.path);
    if(row.path.match(/Batch39_M2M_62b\/chr_(idle|walk|run)_combined[.]glb$/)){
      const raw=retarget(model,{...row,key:"control"},data);
      const changes=clip.tracks.filter((t,i)=>t.values.some((v,j)=>v!==raw.tracks[i].values[j]));
      const expected=model.userData.rainProfile!=="amemori_sumiha"?[]:
        row.path.includes("chr_idle")?["Neck.quaternion"]:["Neck.quaternion","Head.quaternion"];
      assert.deepEqual(changes.map(t=>t.name),expected);
    }
    let changed=false;
    for(const track of clip.tracks){
      const width=track.getValueSize(),values=track.values;
      for(let i=0;i<values.length;i++){
        if(!Number.isFinite(values[i])) throw Error(row.path);
        if(Math.abs(values[i]-values[i%width])>1e-5) changed=true;
      }
    }
    if(changed) moving++;
    checked++;
  }
}
console.log({checked,moving,constant:checked-moving});
