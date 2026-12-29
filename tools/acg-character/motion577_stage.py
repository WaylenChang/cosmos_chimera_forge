"""Keep the native 428 lantern texture and rebind the pocket on visibility changes."""

import sys
import json
import motion572_stage as prev
import motion567_stage as pouch
import motion573_pack as probe
from motion430_stage import release, require, room, ENTRY, MODEL
from motion457_stage import assemble
from motion429_preview import capture

STAGE = prev.STAGE.with_name("motion577")
META = STAGE / "577.json"
OUT = prev.OUT.with_name("motion577")
PORT = 19389
URL = f"http://127.0.0.1:{PORT}"
KEY = pouch.KEY
LABELS = pouch.LABELS


def build():
    OUT.mkdir(exist_ok=True)
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    code = (prev.STAGE / "studio.js").read_text(encoding="utf-8")
    a = code.index(" function apply567(v)")
    b = code.index("if(data.set[k])", a)
    code = (
        code[:b]
        + """
        if(k==='bag'){
           const parts=module567(v),named=name=>parts.find(m=>(m.userData.name||m.name)===name);
           const lamp=named('Lantern');
           const uv=lamp.geometry.getAttribute('uv');
           const map=lamp.material.map;
           if(!map||!uv)throw Error('Missing mounted lantern artwork');
           const start=['Binding','Pocket','Pocket canvas','Pouch lip'].reduce((n,name)=>n+named(name).geometry.attributes.position.count,0);
           const attr=new THREE.BufferAttribute(new Float32Array(g.attributes.position.count*2).fill(-10),2);
           for(let j=0;j<uv.count;j++)attr.setXY(j+start,uv.getX(j),uv.getY(j));
           g.setAttribute('uv',attr);
           const mat=kit[k].material;
           mat.map=map;
           if(!THREE.ShaderChunk.map_fragment.includes('vUv'))throw Error('Unexpected map coordinates');
           mat.onBeforeCompile=shader=>{
              shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>','if(vUv.x > -5.){\\n#include <map_fragment>\\n}');
           };
           mat.customProgramCacheKey=()=>'lantern577';
        }
        """
        + code[b:]
    )
    marker = "if(surface.visible)window.fitCoverage(surface,state.layer==='dressed',wardrobeOptions());"
    require(code.count(marker) == 1, "visibility")
    code = code.replace(
        marker,
        marker
        + """
   if(view.clip?.name==='chr_backpack_open'&&view.mixer?.existingAction(view.clip))apply567(view);""",
    )
    marker = "prop.onchange=()=>{message.textContent=''};"
    require(code.count(marker) == 1, "prop change")
    code = code.replace(
        marker,
        """prop.onchange=()=>{
     message.textContent='';
     for(const view of views)if(view.clip?.name==='chr_backpack_open'&&view.mixer?.existingAction(view.clip))apply567(view);
 };""",
    )
    label = "572 · 雙手法杖"
    require(label in code, "title")
    js = code.replace(label, "577 · 側袋燈飾與收回").encode()
    assemble(
        prev, STAGE, OUT, META, PORT, meta, (prev.STAGE / MODEL).read_bytes(), js, []
    )
    require(release.digest(STAGE / MODEL) == meta["inputs"][MODEL], "motion drift")


def camera(js, style):
    s = probe.camera(js, style)
    s = s.replace(
        "kit:Object.keys(v.kit567||{})",
        'kit:Object.keys(v.kit567||{}),borrowed:!!v.kit567&&v.kit567.bag.material.map===v.meshes.find(e=>e.mesh.userData.wardrobeSlot==="pack"&&(e.mesh.userData.name||e.mesh.name)==="Lantern").mesh.material.map',
    )
    return s.replace(
        "return {clip,frames",
        "if(renderer.info.programs.some(p=>p.diagnostics?.runnable===false))throw Error('Invalid material');return {clip,frames",
    )


def main():
    for style in ["alternate", "original"]:
        root = OUT / style
        root.mkdir(exist_ok=True, parents=True)
        (root / "trial.json").write_text(json.dumps([dict(clip=KEY, trial=True)]))
        path = root / "views" / (KEY + ".json")
        if not path.exists():
            capture(
                KEY,
                root=root,
                stage=STAGE,
                manifest=META,
                transform=lambda js, style=style: camera(js, style),
            )
        pouch.report(root, style)
    records = json.loads(path.read_bytes())["swaps"]
    print(records, flush=True)
    (OUT / "swaps.json").write_text(json.dumps(records, indent=2))
    require(len(records) == 7, "swaps")
    for r in records:
        op = r["op"]
        want = "original" if op == "show" else op
        on = op not in ("off", "hide")
        require(
            (r["mounted"] == (8 if op == "hide" else 0))
            and sorted(r["kit"]) == (["bag", "lid"] if on else [])
            and (not on or (r["style"] == want and r["borrowed"]))
            and abs(r["t"] - 1) < 1e-5,
            "visibility",
        )
        require(all(row == [False, 1, 1] for row in r["retired"]), "release")


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        main()
    else:
        build()
