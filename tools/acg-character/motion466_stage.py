"""Stage compatible rigid props on a per-clip track. Preserve exclusive rig routing."""

from pathlib import Path
import base64
import shutil
import tempfile
import sys
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from human_deformation import read
from motion450_replace import tracks, replace, verify, NAMES
from motion429_expand import append_glb
from motion430_stage import MODEL, ENTRY, release, room, require
import motion457_stage as stage
import motion458_stage as prev
import motion462_prop as table

STAGE = prev.STAGE.with_name("motion466")
OUT = prev.OUT.with_name("motion466")
META = STAGE / "466.json"
PORT = 19278
URL = f"http://127.0.0.1:{PORT}"
LABELS = {"chr_pickup_table": "桌面取杯", "chr_putdown": "放杯"}
SOURCE = OUT.parent / "motion462/body"

HOOK = """
 const props_ID_=_DATA_;
 function drop_ID_(v){
   if(!v.kit_ID_)return;
   for(const obj of Object.values(v.kit_ID_)){
      obj.parent?.remove(obj);obj.geometry.dispose();obj.material.dispose();
   }
   v.kit_ID_=null;v.studioProp=null;v.studioPropId=undefined;v.gripClip=undefined;
   if(v===views[0])message.textContent='';
 }
 function apply_ID_(v){
   if(!['body','dressed'].includes(state.layer)||prop.value==='off'){drop_ID_(v);return}
   const key=v.clip.name,data=props_ID_.tracks[key];
   if(v.kit_ID_&&v.gripClip!==key)drop_ID_(v);
   if(!v.kit_ID_){
      clearGrip(v);v.studioProp?.parent?.remove(v.studioProp);
      const decode=(s,T)=>new T(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer);
      const kit={};
      for(const k of [data.held,...Object.keys(data.set)]){
        const m=props_ID_.parts[k],g=new THREE.BufferGeometry();
        for(const name of ['position','color'])g.setAttribute(name,new THREE.BufferAttribute(decode(m[name],Float32Array),3));
        g.setIndex(new THREE.BufferAttribute(decode(m.index,Uint16Array),1));g.computeVertexNormals();
        kit[k]=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.58,side:THREE.DoubleSide}));
        if(data.set[k])kit[k].position.fromArray(data.set[k]);
      }
      if(data.flow){
        const g=new THREE.BufferGeometry();
        g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(54),3));
        kit.stream=new THREE.Line(g,new THREE.LineBasicMaterial({color:0x008dd6}));
        kit.stream.frustumCulled=false;
      }
      for(const [k,m] of Object.entries(kit)){m.userData.prop431=true;m.name='Kit_ID_'+k;v.clone.add(m)}_MOUNT_
      v.kit_ID_=kit;v.studioProp=kit[data.held];v.studioPropId=v.studioProp.name;v.gripClip=key;
   }
   const x=Math.min(data.pose.length-1,Math.max(0,v.mixer.existingAction(v.clip).time*30));
   const i=Math.floor(x),j=Math.min(i+1,data.pose.length-1),u=x-i;
   const a=data.pose[i],b=data.pose[j],m=v.kit_ID_[data.held];
   _BEGIN_m.position.fromArray(a).lerp(new THREE.Vector3().fromArray(b),u);
   m.quaternion.fromArray(a,3).slerp(new THREE.Quaternion().fromArray(b,3),u);_END_
   m.updateWorldMatrix(true,false);
   if(data.flow){
     const line=v.kit_ID_.stream,attr=line.geometry.attributes.position;
     line.visible=data.show[Math.floor(x+.00001)];
     for(let k=0;k<54;k++)attr.array[k]=data.flow[i][k]+(data.flow[j][k]-data.flow[i][k])*u;
     attr.needsUpdate=true;line.updateWorldMatrix(true,false);
   }
   if(v===views[0])message.textContent=props_ID_.labels[key];
 }
"""


def exclusive(raw, tag):
    # Prior hooks inserted cleanup between an else and the next clip condition.
    # Hoist cleanup so exactly one pose branch runs, including on remount.
    mark = b"   if(meta?.rainProfile==='amemori_sumiha'&&[\"chr_shield_break\"]"
    require(raw.count(mark) == 1, "shield branch")
    for key in (b"fish458", b"kit" + tag.encode()):
        prefix = b"else    if(view." + key + b"&&!"
        if prefix in raw:
            i = raw.index(prefix)
            j = raw.index(b";", i) + 1
            guard = raw[i + 4 : j]
            raw = (raw[:i] + b"else " + raw[j:]).replace(mark, guard + b"\n" + mark)
    return raw


def build(
    study,
    parent,
    tag,
    old,
    new,
    parts,
    config,
    source,
    events,
    expected,
    customize=None,
    substeps=1,
    postprocess=None,
):
    require(
        study.STAGE.name == study.OUT.name == "motion" + tag
        and study.META == study.STAGE / (tag + ".json")
        and study.OUT.resolve() != parent.OUT.resolve()
        and study.STAGE.resolve() != parent.STAGE.resolve(),
        "stage and evidence folders must match the new study",
    )
    meta = json.loads(parent.META.read_bytes())
    room.verify(parent.STAGE, False, meta, parent.URL, ENTRY)
    out = study.OUT
    out.mkdir(exist_ok=True)
    poses = {k: dict(np.load(source / (k + ".npz"))) for k in study.LABELS}
    blocks = tracks(poses, substeps=substeps)
    before, doc, _ = read(parent.STAGE / MODEL)
    require(len(doc["animations"]) == expected, "parent size")
    names = {c["name"] for c in doc["animations"]}
    replacements = {k: v for k, v in blocks.items() if k in names}
    additions = {k: v for k, v in blocks.items() if k not in names}
    require(set(additions) == set(events), "expansion record")
    if replacements:
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            f = Path(tmp) / MODEL
            f.write_bytes(
                replace(parent.STAGE / MODEL, replacements, tag, substeps=substeps)
            )
            verify(f, parent.STAGE / MODEL, replacements)
            before, doc, _ = read(f)
    glb = (
        append_glb(doc, before, additions, expected_count=expected, study=tag)
        if additions
        else before
    )

    def enc(v, t):
        return base64.b64encode(np.asarray(v, dtype=t).tobytes()).decode()

    meshes = {}
    for k, (p, c, f) in parts.items():
        require(
            p.shape == c.shape
            and p.shape[1] == 3
            and f.max() < len(p) < 65536
            and f.min() >= 0
            and np.isfinite([p, c]).all(),
            k,
        )
        meshes[k] = dict(
            position=enc(p, "<f4"), color=enc(c, "<f4"), index=enc(f, "<u2")
        )
    data = {}
    for k, x in poses.items():
        held, objects = config(k, x)
        n = len(x["time"])
        m = x["rotation"]
        require(
            m.shape == (n, 3, 3)
            and np.allclose(np.linalg.det(m), 1, atol=1e-5)
            and np.allclose(m @ m.transpose(0, 2, 1), np.eye(3), atol=1e-5),
            "object axes",
        )
        block = dict(
            held=held,
            set=objects,
            pose=np.c_[x["origin"], R.from_matrix(m).as_quat()].tolist(),
        )
        if held in ("bottle", "pickaxe"):
            block["mount"] = x["mount"].T.ravel().tolist()
        if "flow_visible" in x:
            block.update(
                flow=x["line"].reshape(n, 54).tolist(),
                show=x["flow_visible"].astype(bool).tolist(),
            )
        data[k] = block
    payload = dict(labels=study.LABELS, parts=meshes, tracks=data)
    mount = any("mount" in t for t in data.values())
    bind = """\n      if(data.mount){const obj=kit[data.held];v.bones.get('RightHand').add(obj);obj.matrix.fromArray(data.mount);obj.matrix.decompose(obj.position,obj.quaternion,obj.scale);obj.matrixAutoUpdate=false}"""
    template = (
        HOOK.replace("_MOUNT_", bind if mount else "")
        .replace("_BEGIN_", "if(!data.mount){" if mount else "")
        .replace("_END_", "}" if mount else "")
    )
    if substeps != 1:
        require(not additions, "high-rate replacement only")
        template = template.replace("time*30)", f"time*{30 * substeps})")
    inject = template.replace("_ID_", tag).replace(
        "_DATA_", json.dumps(payload, allow_nan=False, separators=(",", ":"))
    )
    if customize:
        inject = customize(inject)
    js = stage.hook(
        (parent.STAGE / "studio.js").read_bytes(),
        inject,
        list(data),
        "drop" + tag,
        "kit" + tag,
        "apply" + tag,
    )
    js = exclusive(js, tag).replace(old.encode(), new.encode())
    require(
        new.encode() in js and b"else    if(view.kit" not in js, "unreachable handler"
    )
    if postprocess:
        js = postprocess(js)
    stage.assemble(
        parent,
        study.STAGE,
        out,
        study.META,
        study.PORT,
        meta,
        glb,
        js,
        list(additions),
        replacements=replacements,
        compact=getattr(study, "COMPACT", False),
    )
    records = []
    for name in poses:
        dest = out / (name + ".npz")
        shutil.copyfile(source / dest.name, dest)
        records.append(dict(clip=name, trial=True, source=release.digest(dest)))
    (out / "trial.json").write_text(json.dumps(records, indent=2))
    print("Staged", study.PORT, list(poses), len(names) + len(additions))


def detail(js, tag, picks):
    return (
        js.replace(
            "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
            picks,
        )
        .replace(
            "[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]",
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
        )
        .replace("side?.156:1.22", "side?.175:1.31")
        .replace(
            "frames.push({clock,",
            """const kit=v.kit_ID_,inv=v.clone.matrixWorld.clone().invert();
        const objects={};for(const [name,m] of Object.entries(kit))objects[name]=inv.clone().multiply(m.matrixWorld).toArray();
        const stream=kit.stream;
        frames.push({objects,visible:stream?.visible,line:stream?[...stream.geometry.attributes.position.array]:null,clock,""".replace(
                "_ID_", tag
            ),
        )
    )


def check(study, key, config):
    x = dict(np.load(study.OUT / (key + ".npz")))
    held, objects = config(key, x)
    frames = json.loads((study.OUT / "views" / (key + ".json")).read_bytes())["frames"]
    step = getattr(study, "SUBSTEPS", 1)
    require(len(frames) * step == len(x["time"]) - 1, "length")
    for name in [held, *objects]:
        m = (
            np.array([f["objects"][name] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        p = x["origin"][:-1:step] if name == held else np.asarray(objects[name])
        r = x["rotation"][:-1:step] if name == held else np.eye(3)
        require(
            np.max(abs(m[:, :3, 3] - p)) < 1e-5
            and np.max(abs(m[:, :3, :3] - r)) < 1e-4,
            name,
        )
    if "flow_visible" in x:
        require(
            np.array_equal(x["flow_visible"][:-1:step], [f["visible"] for f in frames]),
            "stream visibility",
        )
        require(
            np.max(
                abs(
                    x["line"][:-1:step]
                    - np.array([f["line"] for f in frames]).reshape(-1, 18, 3)
                )
            )
            < 1e-5,
            "stream",
        )
    errors = []
    for bone in NAMES:
        a = np.array([f["joints"][bone][3:] for f in frames])
        b = x[bone][:-1:step]
        errors.append(
            np.linalg.norm((R.from_quat(a).inv() * R.from_quat(b)).as_rotvec(), axis=1)
        )
    peak = float(np.degrees(np.max(errors)))
    print(key, len(frames), "max local error", peak, "deg")
    require(peak < 0.001, "pose mismatch " + NAMES[np.argmax(np.max(errors, axis=1))])


def run(study, config, camera, builder):
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(study.META.read_bytes())
        room.verify(study.STAGE, "--live" in sys.argv, m, study.URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(study.STAGE, m, ENTRY)
        print("Verified", study.URL + ENTRY)
    elif "--preview" in sys.argv:
        from motion429_preview import capture

        for k in study.LABELS:
            if not (study.OUT / "views" / (k + ".json")).exists():
                capture(
                    k,
                    root=study.OUT,
                    stage=study.STAGE,
                    manifest=study.META,
                    transform=camera,
                )
            check(study, k, config)
    else:
        builder(study)


def config(k, x):
    return "cup", {"table": [0, 0, 0]}


def camera(js):
    return detail(
        js,
        "466",
        "...(clip.endsWith('table')?[0,6,10,12,13,14,18,n-1]:[0,11,19,22,23,27,32,n-1])",
    )


def create(study):
    build(
        study,
        prev,
        "466",
        "458 · 釣魚",
        "466 · 桌面取放",
        table.geometry(),
        config,
        SOURCE,
        LABELS,
        203,
    )


if __name__ == "__main__":
    run(sys.modules[__name__], config, camera, create)
