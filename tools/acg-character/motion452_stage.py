"""Independent standing sword cuts. Preserve the perfect block branch and all other slots."""

import json
import sys
import shutil
import numpy as np
from human_deformation import read
import motion450_stage as prev
import motion449_sword as sword
from motion433_preview import detail
from motion430_stage import MODEL, ENTRY, release, room, require
from motion450_install import install
from motion450_replace import replace

STAGE = prev.STAGE.with_name("motion452")
OUT = prev.OUT.with_name("motion452")
META = STAGE / "452.json"
PORT = 19264
URL = f"http://127.0.0.1:{PORT}"
LABELS = {"chr_perfect_block": "完美格擋", sword.FRONT: "正面下斬", sword.SWEEP: "橫斬"}


def patch(raw, kit):
    marker = b" const kit433="
    require(raw.count(marker) == 1, "shield kit")
    mounted = json.loads(raw.split(marker, 1)[1].split(b";\n", 1)[0])
    require(set(kit) == set(mounted) == {"Left", "Right"}, "unexpected equipment")
    for side in kit:
        for field in ("position", "normal", "color", "index", "name"):
            require(mounted[side][field] == kit[side][field], "mesh drift")
    mount = {side: part["mount"] for side, part in kit.items()}

    def edit(a, b):
        nonlocal raw
        require(raw.count(a.encode()) == 1, a)
        raw = raw.replace(a.encode(), b.encode())

    edit(
        " function shield433(v){",
        " const cuts452="
        + json.dumps(LABELS)
        + "; const mounts452="
        + json.dumps(mount)
        + ";\n function shield433(v){",
    )
    edit(
        "m.matrix.fromArray(data.mount);",
        "m.matrix.fromArray(v.clip.name==='chr_perfect_block'?data.mount:mounts452[side]);",
    )
    edit("v.gripClip='chr_perfect_block';", "v.gripClip=v.clip.name;")
    edit(
        "if(v===views[0])message.textContent='單手劍與盾 · 完美格擋';",
        "v.gripClip=v.clip.name;if(v===views[0])message.textContent='單手劍與盾 · '+cuts452[v.clip.name];",
    )
    edit(
        "view.gear433 && view.clip?.name!=='chr_perfect_block'",
        "view.gear433 && view.gripClip!==view.clip?.name",
    )
    edit("&&view.clip?.name==='chr_perfect_block'", "&&cuts452[view.clip?.name]")
    edit(
        "const climbStart=",
        "const climbStart="
        + json.dumps([k[4:] for k in sword.EVENT])
        + ".includes(startup)||",
    )
    return raw.replace(
        "450 · 持弓待機與三種射擊".encode(), "452 · 劍盾普通斬擊".encode()
    )


def build(test=False):
    source = prev.prev if test else prev
    OUT.mkdir(exist_ok=True)
    meta = json.loads(source.META.read_bytes())
    room.verify(source.STAGE, False, meta, source.URL, ENTRY)
    _, doc, arr = read(source.STAGE / MODEL)
    clips = sword.solve(doc, arr)
    require(set(clips) == set(sword.EVENT), "wrong sword slots")
    js = patch((source.STAGE / "studio.js").read_bytes(), sword.payload(doc, arr))
    glb = replace(
        source.STAGE / MODEL, clips, "452 standing cuts from 444 event studies"
    )
    install(source, STAGE, OUT, META, meta, glb, clips, js, test, PORT)
    if test:
        return
    rows = []
    for k in clips:
        file = k + ".json"
        shutil.copyfile(sword.OUT / file, OUT / file)
        rows.append(dict(clip=k, trial=True, source=release.digest(OUT / file)))
    (OUT / "trial.json").write_text(json.dumps(rows, indent=2))
    print(URL + ENTRY + "&gait=atk_sword_1h_front", release.digest(STAGE / MODEL))


def check(k):
    clip = json.loads((OUT / "views" / (k + ".json")).read_bytes())
    kin = json.loads((OUT / (k + ".json")).read_bytes())
    require(
        clip["n"] == len(kin["joints"]) - 1 and sword.EVENT[k] in clip["cols"],
        "duration or event",
    )
    for side in ["Left", "Right"]:
        actual = (
            np.array([r[side] for r in clip["frames"]])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        expected = np.array(kin["props"][side][:-1])
        err = np.linalg.norm(actual[:, :3, 3] - expected[:, :3, 3], axis=1).max()
        print(k, side, "prop mm", float(err * 1000))
        require(
            err < 1.0e-5
            and np.max(abs(actual[:, :3, :3] - expected[:, :3, :3])) < 1.0e-4,
            "tool transform",
        )


def events(js):
    return (
        detail(js)
        .replace(
            "0,2,4,6,7,10,16,n-1",
            "...((f)=>[0,4,f-3,f-1,f,f+1,f+3,n-1])(clip.endsWith('front')?10:12)",
        )
        .replace("side?.131:1.205", "side?.137:1.48")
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

        for k in sword.EVENT:
            if not (OUT / "views" / (k + ".json")).exists():
                capture(k, root=OUT, stage=STAGE, manifest=META, transform=events)
            check(k)
    else:
        build("--test" in sys.argv)
