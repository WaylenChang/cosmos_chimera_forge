"""Independent mounted preview for an observed, newly designed standing dig."""

import json
import sys
import shutil
import subprocess
import numpy as np
from human_deformation import read
import motion438_stage as prev
import motion441_spade as scene
from motion429_expand import append_glb
from motion430_stage import room, release, MODEL, ENTRY, require

STAGE = prev.STAGE.with_name("motion441")
OUT = prev.OUT.with_name("motion441")
PORT = 19253
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "441.json"
NAME = "chr_gather_dig"
SOURCE = OUT.parent / "motion434/body/pose.npz"


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    raw, d, a = read(prev.STAGE / MODEL)
    keys = np.load(SOURCE)
    names = json.loads((OUT.parent / "motion429/rig.json").read_bytes())["core"]
    q = {k: keys[k].astype("<f4") for k in names}
    require(
        all(
            v.shape == (171, 4)
            and np.isfinite(v).all()
            and abs(np.linalg.norm(v, axis=1) - 1).max() < 0.00001
            for v in q.values()
        ),
        "tracks",
    )
    track = (keys["time"].astype("<f4"), keys["hip"].astype("<f4"), q)
    glb = append_glb(
        d,
        raw,
        {NAME: track},
        expected_count=196,
        study="441 original dig from 434 observations",
    )

    def populate(folder):
        for k in meta["inputs"]:
            dst = folder / k
            if k == MODEL:
                dst.write_bytes(glb)
            elif k == "studio.js":
                dst.write_bytes(scene.patch((prev.STAGE / k).read_bytes(), keys))
                subprocess.run(["node", "--check", str(dst)], check=True)
            elif k == "verify.cjs":
                dst.write_bytes(
                    (prev.STAGE / k)
                    .read_bytes()
                    .replace(b":19250/", b":19253/")
                    .replace(b"actualClips.size===197", b"actualClips.size===198")
                )
            else:
                shutil.copyfile(prev.STAGE / k, dst)
        (folder / "stage.json").write_text(json.dumps(dict(port=PORT)))
        info = dict(
            inputs={k: release.digest(folder / k) for k in meta["inputs"]}, generated={}
        )
        (folder / META.name).write_text(json.dumps(info, indent=2))

    def confirm(folder):
        require((folder / MODEL).read_bytes() == glb, "existing 441 differs")
        _, e, arr = read(folder / MODEL)
        require(
            e["animations"] == d["animations"] and len(e["animations"]) == 197,
            "clip drift",
        )
        for s in e["animations"][-1]["samplers"]:
            require(
                np.array_equal(arr(s["input"]).ravel(), track[0])
                and len(arr(s["output"])) == 171,
                "sample grid",
            )
        room.verify(
            folder, False, json.loads((folder / META.name).read_bytes()), URL, ENTRY
        )

    room.stage(STAGE, populate, confirm)
    shutil.copyfile(SOURCE, OUT / "pose.npz")
    (OUT / "trial.json").write_text(
        json.dumps([dict(clip=NAME, trial=True, source=release.digest(SOURCE))])
    )
    print(URL + ENTRY + "&gait=gather_dig", release.digest(STAGE / MODEL))


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY)
    elif "--preview" in sys.argv:
        from motion429_preview import capture

        capture(NAME, root=OUT, stage=STAGE, manifest=META, transform=scene.detail)
        scene.check(np.load(OUT / "pose.npz"), OUT)
    else:
        build()
