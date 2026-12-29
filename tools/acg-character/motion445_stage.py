"""Preserve authored local articulation when solving bare-arm clearance in the viewer."""

import json
import shutil
import subprocess
import sys
import motion441_stage as prev
from motion430_stage import room, release, MODEL, ENTRY, require

STAGE = prev.STAGE.with_name("motion445")
OUT = prev.OUT.with_name("motion445")
PORT = 19257
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "445.json"
HANDS = OUT.parent / "motion432"


def patch(raw, clips):
    def change(before, after):
        nonlocal raw
        require(raw.count(before.encode()) == 1, before)
        raw = raw.replace(before.encode(), after.encode())

    change(
        "function clearFace(v,save){",
        "const hands445=new Set("
        + json.dumps(clips)
        + ");\nfunction clearFace(v,save,localWrist=false){",
    )
    change(
        "clearFace(v,save);separateReach(v,save)",
        "const localWrist=hands445.has(v.clip?.name)&&(prop.value==='off'||(prop.value==='auto'&&!tools.some(x=>x.mapped_clips.includes(v.clip.name))));clearFace(v,save,localWrist);separateReach(v,save,localWrist)",
    )
    change("  orient(c,hand);", "  if(!localWrist)orient(c,hand);")
    change(
        "function separateReach(v,save){",
        "function separateReach(v,save,localWrist=false){",
    )
    change("const lever=(hand?wrist:p)", "const lever=(hand&&!localWrist?wrist:p)")
    change(
        "if(probe.type==='hand')continue;",
        "if(!localWrist&&probe.type==='hand')continue;",
    )
    change(
        "for(const probe of probes)if(probe.type==='hand')probe.p.add(bias);",
        "if(!localWrist)for(const probe of probes)if(probe.type==='hand')probe.p.add(bias);",
    )
    change(
        "  c.quaternion.copy(rotation(c.parent).invert().multiply(hand)).normalize();",
        "  if(!localWrist)c.quaternion.copy(rotation(c.parent).invert().multiply(hand)).normalize();",
    )
    change(
        "prop.add(new Option('收起道具','off'));",
        "prop.add(new Option('收起道具','off'));if(new URLSearchParams(location.search).get('bare')==='1')prop.value='off';",
    )
    return raw.replace("441 · 挖土試作".encode(), "445 · 空手避碰與手腕".encode())


def build():
    OUT.mkdir(exist_ok=True)
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    trials = json.loads((HANDS / "trial.json").read_bytes())
    clips = [r["clip"] for r in trials]
    require(len(set(clips)) == 93 and all(r["trial"] for r in trials), "clip scope")
    js = patch((prev.STAGE / "studio.js").read_bytes(), clips)

    def populate(folder):
        for k in meta["inputs"]:
            dst = folder / k
            if k == "studio.js":
                dst.write_bytes(js)
                subprocess.run(["node", "--check", str(dst)], check=True)
            elif k == "verify.cjs":
                dst.write_bytes(
                    (prev.STAGE / k).read_bytes().replace(b":19253/", b":19257/")
                )
            else:
                shutil.copyfile(prev.STAGE / k, dst)
        (folder / "stage.json").write_text(json.dumps(dict(port=PORT)))
        info = dict(
            inputs={k: release.digest(folder / k) for k in meta["inputs"]}, generated={}
        )
        (folder / META.name).write_text(json.dumps(info, indent=2))

    def confirm(folder):
        require(
            release.digest(folder / MODEL) == meta["inputs"][MODEL]
            and (folder / "studio.js").read_bytes() == js,
            "existing 445 drift",
        )
        room.verify(
            folder, False, json.loads((folder / META.name).read_bytes()), URL, ENTRY
        )

    room.stage(STAGE, populate, confirm)
    (OUT / "trial.json").write_text(json.dumps(trials))
    print(URL + ENTRY + "&gait=recall", release.digest(STAGE / MODEL))


def bare(js):
    return (
        js.replace(
            "const s=$('clipSelect');",
            "$('studioProp').value='off';$('studioProp').dispatchEvent(new Event('change'));const s=$('clipSelect');",
        )
        .replace(
            "const joints={};",
            "if(v.studioProp||$('studioProp').value!=='off')throw Error('Unexpected prop');const joints={};",
        )
        .replace("return {clip,frames", "return {clip,frames,bare:true")
    )


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY)
    elif "--preview" in sys.argv:
        from motion429_preview import capture

        for key in sys.argv[2:]:
            capture("chr_" + key, root=OUT, stage=STAGE, manifest=META, transform=bare)
    else:
        build()
