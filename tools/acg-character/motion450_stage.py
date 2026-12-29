"""Trial of the four existing archery slots with complete original replacements."""

import json
import shutil
import sys
import numpy as np
import motion446_stage as prev
import motion446_bow as bow
from motion430_stage import MODEL, ENTRY, release, room, require
from motion450_replace import tracks, replace
from motion450_install import install

STAGE = prev.STAGE.with_name("motion450")
OUT = prev.OUT.with_name("motion450")
SOURCE = OUT.parent / "motion448/body"
PORT = 19262
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "450.json"
LABELS = {
    "chr_wpn_bow_idle": "持弓待機",
    "chr_atk_bow_line": "直射",
    "chr_atk_bow_cone": "扇射",
    "chr_atk_bow_arc": "曲射",
}


def patch(raw, data):
    prefix = b" const bowData446="
    require(raw.count(prefix) == 1, "bow payload")
    before, tail = raw.split(prefix)
    body, after = tail.split(b";\n", 1)
    kit = json.loads(body)
    require(set(kit["tracks"]) == set(prev.CLIPS), "unexpected old bow")
    kit["tracks"].update({k: bow.keys(x) for k, x in data.items()})
    kit["labels"].update(LABELS)
    raw = (
        before
        + prefix
        + json.dumps(kit, separators=(",", ":"), allow_nan=False).encode()
        + b";\n"
        + after
    )
    raw = raw.replace(
        b"const climbStart=",
        b"const climbStart="
        + json.dumps([k[4:] for k in data]).encode()
        + b".includes(startup)||",
    )
    return raw.replace("446 · 弓箭四階段".encode(), "450 · 持弓待機與三種射擊".encode())


def inputs():
    data = {k: dict(np.load(SOURCE / (k + ".npz"))) for k in LABELS}
    events = json.loads((SOURCE / "events.json").read_bytes())
    catalog = json.loads((OUT.parent / "motion447/windows.json").read_bytes())[
        "catalog"
    ]
    require(set(events) == set(data) == set(catalog), "events")
    for k, x in data.items():
        expected = catalog[k]
        require(
            len(x["time"]) == expected["keys"]
            and events[k]["fx"] == expected["spawn_fx"],
            k + " contract",
        )
    return data


def build(test=False):
    OUT.mkdir(exist_ok=True)
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    data = inputs()
    clips = tracks(data)
    glb = replace(
        prev.STAGE / MODEL, clips, "450 full replacements from 447 observation study"
    )
    js = patch((prev.STAGE / "studio.js").read_bytes(), data)
    install(prev, STAGE, OUT, META, meta, glb, clips, js, test, PORT)
    if test:
        return
    trials = []
    for k in data:
        file = k + ".npz"
        shutil.copyfile(SOURCE / file, OUT / file)
        trials.append(dict(clip=k, trial=True, source=release.digest(OUT / file)))
    (OUT / "trial.json").write_text(json.dumps(trials, indent=2))
    print(URL + ENTRY + "&gait=atk_bow_line", release.digest(STAGE / MODEL))


def events(js):
    return bow.detail(js).replace(
        "...(clip.endsWith('release')?[0,5,6,7,8,12,18,n-1]:[0,3,7,10,14,18,21,n-1])",
        "...((f)=>[0,Math.floor(f/2),f-2,f-1,f,f+1,f+3,n-1])(({chr_atk_bow_line:12,chr_atk_bow_arc:15,chr_atk_bow_cone:13})[clip]??30)",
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

        for k in LABELS:
            if not (OUT / "views" / (k + ".json")).exists():
                capture(k, root=OUT, stage=STAGE, manifest=META, transform=events)
            bow.check(OUT, k)
    else:
        build("--test" in sys.argv)
