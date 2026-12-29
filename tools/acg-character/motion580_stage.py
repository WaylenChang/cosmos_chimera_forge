"""Keep the native 428 lantern texture and rebind the pocket on visibility changes."""

import sys
import json
import motion579_stage as prev
import motion567_stage as pouch
import motion573_pack as probe
from motion430_stage import release, require, room, ENTRY, MODEL
from motion457_stage import assemble
from motion429_preview import capture

STAGE = prev.STAGE.with_name("motion580")
META = STAGE / "580.json"
OUT = prev.OUT.with_name("motion580")
PORT = 19392
URL = f"http://127.0.0.1:{PORT}"
KEY = pouch.KEY
LABELS = pouch.LABELS


def build():
    OUT.mkdir(exist_ok=True)
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    code = (prev.STAGE / "studio.js").read_text(encoding="utf-8")
    label = "579 · 盾防與破防"
    hook = "if(k==='bag'){\n           const parts=module567(v)"
    require(
        label in code
        and code.count(hook) == 1
        and code.count("           mat.onBeforeCompile=shader=>{") == 1,
        "patch",
    )
    code = code.replace(
        hook,
        """kit[k].material.roughness=.75;
        CharacterStyle05.apply(kit[k],selectedSubject);
        """
        + hook,
    )
    code = code.replace(
        "           mat.onBeforeCompile=shader=>{",
        """const prior=mat.onBeforeCompile,styleKey=mat.customProgramCacheKey();
           mat.onBeforeCompile=shader=>{
              prior(shader);""",
    ).replace("()=>'lantern577'", "()=>styleKey+'-lantern580'")
    js = code.replace(label, "580 · 側袋配色與盾防").encode()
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
