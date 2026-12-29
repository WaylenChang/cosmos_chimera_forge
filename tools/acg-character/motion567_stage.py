"""Remove and reseat only the right module. Retain original pack ownership and style."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from scipy.spatial.transform import Rotation as R
import numpy as np
import motion566_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion558_prop as tools
from motion450_replace import NAMES
from motion430_stage import ENTRY as ENTRY, require, room
from motion429_preview import capture

STAGE = prev.STAGE.with_name("motion567")
OUT = prev.OUT.with_name("motion567")
META = STAGE / "567.json"
PORT = 19379
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
KEY = "chr_backpack_open"
LABELS = {KEY: "右側背袋取下、翻找、扣回"}
SOURCE = OUT.parent / "motion558/body"


def config(k, x):
    return "bag", {}


def camera(js):
    return (
        rig.detail(js, "567", "0,6,9,10,13,18,23,28,31,35,43,48,50,51,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-.74,.7,3],[-2.95,.4,-1.46],[1.7,2.1,1.55],[-2.2,.8,1.1]",
        )
        .replace("side?.175:1.31", "side?.212:1.22")
        .replace("Object.entries(kit)", "Object.entries(kit||{})")
        .replace("const stream=kit.stream;", "const stream=kit?.stream;")
        .replace(
            "frames.push({objects,",
            """const mounted=v.meshes.map(e=>e.mesh).filter(m=>m.userData.wardrobeSlot==='pack'&&"""
            + json.dumps(tools.HIDDEN)
            + """.includes(m.userData.name||m.name)).filter(m=>m.visible).map(m=>m.userData.name||m.name);
        frames.push({objects,mounted,style:asset.outfit.get('pack'),""",
        )
    )


def setup(inject):
    with np.load(SOURCE / (KEY + "_241.npz")) as x:
        lid = np.c_[
            x["lid_origin"], R.from_matrix(x["lid_rotation"]).as_quat()
        ].tolist()
        require(
            np.array_equal(
                x["visible"], (np.arange(241) >= 40) & (np.arange(241) <= 200)
            ),
            "visibility",
        )
    a = inject.index("   const x=Math.min")
    b = inject.index("   if(v===views[0])message.textContent=props567", a)
    middle = """
   const i=Math.floor(x),j=Math.min(i+1,data.pose.length-1),u=x-i;
   for(const [k,curve] of [['bag',data.pose],['lid',lid567]]){
       const a=curve[i],b=curve[j],m=v.kit567[k];
       m.position.fromArray(a).lerp(new THREE.Vector3().fromArray(b),u);
       m.quaternion.fromArray(a,3).slerp(new THREE.Quaternion().fromArray(b,3),u);
       m.updateWorldMatrix(true,false);
   }
"""
    out = inject[:a] + middle + inject[b:]
    return (
        out.replace(
            " function drop567(v){",
            """
 const names567=new Set(_NAMES_);
 const lid567=_LID_;
 function module567(v){
    return v.meshes.filter(e=>e.mesh.userData.wardrobeSlot==='pack'&&names567.has(e.mesh.userData.name||e.mesh.name)).map(e=>e.mesh);
 }
 function drop567(v){
   if(v.saved567){
      for(const [m,was] of v.saved567)m.visible=was;
      v.saved567=null;v.style567=null;
   }
""".replace("_NAMES_", json.dumps(tools.HIDDEN)).replace(
                "_LID_", json.dumps(lid, allow_nan=False, separators=(",", ":"))
            ),
        )
        .replace(
            "if(v.kit567&&v.gripClip!==key)drop567(v);",
            """
   const style=asset.outfit.get('pack'),x=Math.min(data.pose.length-1,Math.max(0,v.mixer.existingAction(v.clip).time*120));
   if(state.layer!=='dressed'||!['original','alternate'].includes(style)||x<39.9999||x>200.0001){drop567(v);return}
   if(v.kit567&&(v.gripClip!==key||v.style567!==style))drop567(v);""",
        )
        .replace("[data.held,...Object.keys(data.set)]", "[data.held,'lid']")
        .replace("props567.parts[k]", "props567.parts[style+'_'+k]")
        .replace(
            "v.kit567=kit;",
            """
      const stored=module567(v);
      if(stored.length!==8)throw Error('Unexpected pack module '+stored.length);
      v.style567=style;
      v.saved567=stored.map(m=>[m,m.visible]);
      for(const m of stored)m.visible=false;
      v.kit567=kit;""",
        )
    )


def visibility(raw):
    mark = b"const priorVisibility=applyVisibility;\n applyVisibility=function(){"
    require(raw.count(mark) == 1, "wardrobe hook")
    return raw.replace(
        mark, mark + b"\n  for(const view of views)if(view.saved567)drop567(view);"
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        shared.checked(SOURCE, folder, KEY, 61)
        parts = {
            style + "_" + k: v
            for style in ["original", "alternate"]
            for k, v in tools.geometry(style).items()
        }
        rig.build(
            study,
            prev,
            "567",
            "566 · 拒絕手勢",
            "567 · 右側背袋",
            parts,
            config,
            Path(folder),
            [],
            213,
            customize=setup,
            substeps=4,
            postprocess=visibility,
        )


def report(root=OUT, style="original"):
    frames = json.loads((root / "views" / (KEY + ".json")).read_bytes())["frames"]
    require(len(frames) == 60, "duration")
    rows = {}
    with np.load(OUT / (KEY + ".npz")) as x:
        for i, f in enumerate(frames):
            active = bool(x["visible"][i * 4]) and style != "off"
            expected = [] if active or style == "off" else sorted(tools.HIDDEN)
            require(
                f["style"] == style
                and sorted(f["mounted"]) == expected
                and set(f["objects"]) == ({"bag", "lid"} if active else set()),
                (i, f["style"], f["mounted"], list(f["objects"])),
            )
        for k in ["bag", "lid"] if style != "off" else []:
            m = (
                np.array([f["objects"][k] for f in frames if f["objects"]])
                .reshape(-1, 4, 4)
                .transpose(0, 2, 1)
            )
            prefix = "lid_" if k == "lid" else ""
            p = float(np.max(abs(m[:, :3, 3] - x[prefix + "origin"][40:201:4])))
            r = float(np.max(abs(m[:, :3, :3] - x[prefix + "rotation"][40:201:4])))
            require(p < 1e-5 and r < 1e-4, (p, r))
            rows[k] = dict(position=p, axes=r)
        peak = 0
        for k in NAMES:
            a = R.from_quat([f["joints"][k][3:] for f in frames])
            b = R.from_quat(x[k][:-1:4])
            peak = max(peak, float(np.degrees((a.inv() * b).magnitude()).max()))
        require(peak < 0.001, "pose")
        rows.update(peak_deg=peak, style=style)
        print(rows)
        (root / "remount.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        if not (OUT / "views" / (KEY + ".json")).exists():
            capture(KEY, root=OUT, stage=STAGE, manifest=META, transform=camera)
        report()
    else:
        create(sys.modules[__name__])
