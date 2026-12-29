"""Fit the line, reel and catch to four independently solved 455 fishing phases."""

import base64
import json
import sys
import shutil
import tempfile
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from human_deformation import read
import motion457_stage as prev
import motion455_rod as rod
from motion450_replace import replace, verify, tracks
from motion429_expand import append_glb
from motion430_stage import MODEL, ENTRY, release, room, require

STAGE = prev.STAGE.with_name("motion458")
OUT = prev.OUT.with_name("motion458")
META = STAGE / "458.json"
PORT = 19270
URL = f"http://127.0.0.1:{PORT}"
SOURCE = OUT.parent / "motion455/body"
LABELS = {
    "chr_fish_cast": "拋竿",
    "chr_fish_wait": "等候",
    "chr_fish_reel": "收線",
    "chr_fish_catch": "起魚",
}
CATCH = "chr_fish_catch"
HOOK = """
 const fishing458=DATA458;
 function drop458(v){
    if(!v.fish458)return;
    for(const m of Object.values(v.fish458)){
      m.parent?.remove(m);m.geometry.dispose();m.material.dispose();
    }
    v.fish458=null;v.studioProp=null;v.studioPropId=undefined;v.gripClip=undefined;
    if(v===views[0])message.textContent='';
 }
 function cast458(v){
    if(!['body','dressed'].includes(state.layer)||prop.value==='off'){drop458(v);return}
    const key=v.clip.name,data=fishing458.tracks[key];
    if(!v.fish458){
      clearGrip(v);v.studioProp?.parent?.remove(v.studioProp);
      const meshes={};
      const decode=(s,T)=>new T(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer);
      for(const [k,m] of Object.entries(fishing458.parts)){
         const g=new THREE.BufferGeometry();
         for(const attr of ['position','color'])g.setAttribute(attr,new THREE.BufferAttribute(decode(m[attr],Float32Array),3));
         g.setIndex(new THREE.BufferAttribute(decode(m.index,Uint16Array),1));g.computeVertexNormals();
         meshes[k]=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.56,side:THREE.DoubleSide}));
      }
      const geometry=new THREE.BufferGeometry();
      geometry.setAttribute('position',new THREE.BufferAttribute(new Float32Array(54),3));
      meshes.line=new THREE.Line(geometry,new THREE.LineBasicMaterial({color:0x3e5663}));
      meshes.line.frustumCulled=false;
      meshes.water=new THREE.Mesh(new THREE.PlaneGeometry(3.4,3.8),new THREE.MeshStandardMaterial({color:0x4388a2,transparent:true,opacity:.60,depthWrite:false,side:THREE.DoubleSide}));
      meshes.water.rotation.x=-Math.PI/2;meshes.water.position.set(-.25,-.055,2.64);
      for(const [k,m] of Object.entries(meshes)){m.userData.prop431=true;m.name='Fishing458_'+k;v.clone.add(m)}
      v.fish458=meshes;v.studioProp=meshes.rod;v.studioPropId='Fishing458';
    }
    v.gripClip=key;
    const x=Math.min(data.length-1,Math.max(0,v.mixer.existingAction(v.clip).time*30));
    const i=Math.floor(x),u=x-i,a=data[i],b=data[Math.min(i+1,data.length-1)];
    for(const k of ['rod','crank','float','fish']){
      const obj=v.fish458[k];
      obj.position.fromArray(a[k]).lerp(new THREE.Vector3().fromArray(b[k]),u);
      obj.quaternion.fromArray(a[k],3).slerp(new THREE.Quaternion().fromArray(b[k],3),u);
      obj.updateWorldMatrix(true,false);
    }
    v.fish458.fish.visible=a.visible;
    const attr=v.fish458.line.geometry.attributes.position;
    for(let j=0;j<54;j++)attr.array[j]=a.line[j]+(b.line[j]-a.line[j])*u;
    attr.needsUpdate=true;
    v.fish458.line.updateWorldMatrix(true,false);
    if(v===views[0])message.textContent='釣竿 · '+fishing458.labels[key];
 }
"""


def packed(x):
    n = len(x["time"])
    parts = {}
    for k in ["rod", "crank", "float", "fish"]:
        prefix = "" if k == "rod" else k + "_"
        q = R.from_matrix(x[prefix + "rotation"]).as_quat()
        parts[k] = np.c_[x[prefix + "origin"], q].tolist()
    line = np.concatenate([x["line"], x["hook"][:, None, :]], axis=1)
    require(
        line.shape == (n, 18, 3)
        and np.allclose(line[:, -2], x["float_origin"])
        and np.allclose(x["fish_origin"], line[:, -1]),
        "line endpoints",
    )
    return [
        dict(
            visible=bool(x["fish_visible"][i]),
            line=line[i].ravel().tolist(),
            **{k: v[i] for k, v in parts.items()},
        )
        for i in range(n)
    ]


def package(data):
    def enc(v, t):
        return base64.b64encode(np.asarray(v, dtype=t).tobytes()).decode()

    parts = {}
    for k, (pos, color, faces) in rod.geometry().items():
        require(
            pos.shape == color.shape
            and pos.shape[1] == 3
            and faces.max() < len(pos) < 65536
            and faces.min() >= 0,
            k,
        )
        parts[k] = dict(
            position=enc(pos, "<f4"), color=enc(color, "<f4"), index=enc(faces, "<u2")
        )
    require(set(parts) == {"rod", "crank", "float", "fish"}, "parts")
    gear = dict(
        labels=LABELS, tracks={k: packed(v) for k, v in data.items()}, parts=parts
    )
    return HOOK.replace(
        "DATA458", json.dumps(gear, separators=(",", ":"), allow_nan=False)
    )


def build(test=False):
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    data = {k: dict(np.load(SOURCE / (k + ".npz"))) for k in LABELS}
    catalog = json.loads((OUT.parent / "motion451/observations.json").read_bytes())[
        "events"
    ]
    for k, v in data.items():
        require(len(v["time"]) == catalog[k]["keys"], "keys")
    clips = tracks(data)
    addition = clips.pop(CATCH)
    raw = replace(prev.STAGE / MODEL, clips, "458 fishing from 451 projected landmarks")
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        path = Path(tmp) / MODEL
        path.write_bytes(raw)
        verify(path, prev.STAGE / MODEL, clips)
        raw, d, a = read(path)
        glb = append_glb(
            d,
            raw,
            {CATCH: addition},
            expected_count=202,
            study="458 catch from 451 projected landmarks",
        )
    js = prev.hook(
        (prev.STAGE / "studio.js").read_bytes(),
        package(data),
        list(data),
        "drop458",
        "fish458",
        "cast458",
    )
    js = js.replace("457 · 盾破".encode(), "458 · 釣魚".encode())
    if test:
        import subprocess

        subprocess.run(["node", "--check", "-"], input=js, check=True)
        print("Validated", list(clips), CATCH, len(glb))
        return
    prev.assemble(
        prev, STAGE, OUT, META, PORT, meta, glb, js, [CATCH], replacements=clips
    )
    trials = []
    for k in data:
        f = k + ".npz"
        shutil.copyfile(SOURCE / f, OUT / f)
        trials.append(dict(clip=k, trial=True, source=release.digest(OUT / f)))
    (OUT / "trial.json").write_text(json.dumps(trials, indent=2))


def detail(js):
    return (
        js.replace(
            "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
            "...(clip.endsWith('cast')?[0,7,12,15,16,17,21,n-1]:clip.endsWith('reel')?[0,5,12,17,20,23,30,n-1]:[0,7,14,22,28,36,48,n-1])",
        )
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(row===1){center.z+=1.02;center.y+=.12}",
        )
        .replace("side?.156:1.22", "side?.176:row===1?2.84:1.6")
        .replace(
            "[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]",
            "[-1,.34,3],[-5,.4,0],[2,.55,2],[-2,.55,2]",
        )
        .replace(
            "frames.push({clock,",
            """const kit=v.fish458,inv=v.clone.matrixWorld.clone().invert();
       const gear={};for(const k of ['rod','float','crank','fish'])gear[k]=inv.clone().multiply(kit[k].matrixWorld).toArray();
       frames.push({gear,line:[...kit.line.geometry.attributes.position.array],visible:kit.fish.visible,clock,""",
        )
    )


def check(k):
    x = np.load(OUT / (k + ".npz"))
    frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
    require(len(frames) == len(x["time"]) - 1, "length")
    for part in ["rod", "crank", "float", "fish"]:
        prefix = "" if part == "rod" else part + "_"
        m = (
            np.array([r["gear"][part] for r in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        require(
            np.max(abs(m[:, :3, 3] - x[prefix + "origin"][:-1])) < 1e-5
            and np.max(abs(m[:, :3, :3] - x[prefix + "rotation"][:-1])) < 1e-4,
            part,
        )
    line = np.array([r["line"] for r in frames]).reshape(-1, 18, 3)
    require(
        np.max(abs(line[:, :17] - x["line"][:-1])) < 1e-5
        and np.max(abs(line[:, 17] - x["hook"][:-1])) < 1e-5,
        "line",
    )
    require(
        np.array_equal([r["visible"] for r in frames], x["fish_visible"][:-1]),
        "visibility",
    )
    print(k, len(frames), "mounts and line confirmed")


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY)
    elif "--preview" in sys.argv:
        from motion429_preview import capture

        for k in LABELS:
            if not (OUT / "views" / (k + ".json")).exists():
                capture(k, root=OUT, stage=STAGE, manifest=META, transform=detail)
            check(k)
    else:
        build("--test" in sys.argv)
