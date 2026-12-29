"""Keep the 518 GLB intact and compare only the mounted fingerless glove fit."""

import json
import sys
import numpy as np
from functools import partial
from PIL import Image
import motion518_stage as prev
import motion516_stage as pole
import motion510_stage as hammer
import motion445_stage as bare
from motion430_stage import release, require, room, ENTRY, MODEL
from motion457_stage import assemble
from motion429_preview import capture

STAGE = prev.STAGE.with_name("motion522")
META = STAGE / "522.json"
OUT = prev.OUT.with_name("motion522")
PORT = 19334
URL = f"http://127.0.0.1:{PORT}"
TESTS = {
    hammer.HAMMER: (hammer, 8),
    "chr_atk_unarmed_fist_front": (bare, 9),
    "chr_atk_spear_2h_front": (pole, 12),
    prev.KEY: (prev, 22),
}


def build():
    from motion517_fit import patch

    OUT.mkdir(exist_ok=True)
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    src = (prev.STAGE / "studio.js").read_bytes().decode()
    new = patch(src, prev.STAGE / MODEL)
    require(src != new and "518 · 採集野果" in new, "patch")
    js = new.replace("518 · 採集野果", "522 · 手套貼合").encode()
    assemble(
        prev, STAGE, OUT, META, PORT, meta, (prev.STAGE / MODEL).read_bytes(), js, []
    )
    require(release.digest(STAGE / MODEL) == meta["inputs"][MODEL], "motion drift")


def detail(js, src, key, event):
    code = bare.bare(js) if src == bare else src.camera(js)
    a = code.index(" const picks=")
    b = code.index(" const ctx=", a)
    code = (
        code[:a]
        + f""" const picks=new Set([0,{event - 1},{event},{event + 1},n-1]);
 const sheet=document.createElement('canvas'),w=416,h=416;
 sheet.width=w*picks.size;sheet.height=h*4;
"""
        + code[b:]
    )
    a = code.index("       const center=")
    b = code.index("       eye.lookAt(", a)
    code = (
        code[:a]
        + """
       const center=side?at(side+'MiddleProximal'):focus;
       const radius=side?.131:1.44,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,.01,12);
       eye.position.set(...[[1.36,.55,3],[-3,.27,.18],[2.4,1.15,.45],[-2.3,1.02,.32]][row]).add(center);
"""
        + code[b:]
    )
    return code.replace(
        "return {clip,frames", "return {clip,frames,leather:v.leather517?.size||0"
    )


def probe(study, key):
    src, event = TESTS[key]
    path = OUT / study.OUT.name
    path.mkdir(parents=True, exist_ok=True)
    (path / "trial.json").write_text(
        json.dumps([dict(clip=k, trial=True) for k in TESTS])
    )
    dest = path / "views" / (key + ".json")
    if not dest.is_file():
        capture(
            key,
            root=path,
            stage=study.STAGE,
            manifest=study.META,
            transform=partial(detail, src=src, key=key, event=event),
        )
    return dest


def review(baseline):
    for k, (src, i) in TESTS.items():
        base = probe(prev, k)
        if baseline:
            continue
        new = probe(sys.modules[__name__], k)
        a, b = [json.loads(p.read_bytes()) for p in [base, new]]
        require(a["cols"] == b["cols"] and a["cols"][2] == i, k)
        print("active glove copies", b["leather"], flush=True)
        require(b["leather"] >= 12, "missing glove treatment")
        for x, y in zip(a["frames"], b["frames"], strict=True):
            for f in ("joints", "objects"):
                for n, v in x.get(f, {}).items():
                    require(np.max(np.abs(np.asarray(v) - y[f][n])) < 1e-6, k + f + n)
        target = Image.new("RGB", (1664, 832))
        for r, p in enumerate((base, new)):
            with Image.open(p.with_suffix(".jpg")) as img:
                for j in range(4):
                    target.paste(
                        img.crop((832, j * 416, 1248, (j + 1) * 416)),
                        (j * 416, r * 416),
                    )
        target.save(OUT / (k + ".jpg"), quality=95)
        print("matched", k, len(a["frames"]))


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY)
    elif "--preview" in sys.argv or "--control" in sys.argv:
        review("--control" in sys.argv)
    else:
        build()
