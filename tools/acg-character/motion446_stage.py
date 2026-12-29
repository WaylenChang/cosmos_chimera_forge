"""Inspect 4 new B2 phases in one sibling of the 445 room with 197 clips intact."""

import json
import sys
import shutil
import subprocess
import numpy as np
from human_deformation import read
import motion445_stage as prev
import motion446_bow as scene
from motion429_expand import append_glb
from motion430_stage import room, release, MODEL, ENTRY, require
from motion443_body import CLIPS
from motion446_tab import isolated

STAGE = prev.STAGE.with_name("motion446")
OUT = prev.OUT.with_name("motion446")
PORT = 19258
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "446.json"
SOURCE = OUT.parent / "motion443/body"


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    raw, d, a = read(prev.STAGE / MODEL)
    names = json.loads((OUT.parent / "motion429/rig.json").read_bytes())["core"]
    data = {k: dict(np.load(SOURCE / (k + ".npz"))) for k in CLIPS}
    tracks = {}
    last = None
    for k, (start, end) in CLIPS.items():
        x = data[k]
        require(
            len(x["time"]) == end - start + 1
            and np.max(abs(x["time"] * 30 - np.arange(end - start + 1))) < 1e-5,
            "grid",
        )
        q = {j: x[j].astype("<f4") for j in names}
        require(
            len(q) == 53
            and all(
                v.shape == (end - start + 1, 4)
                and np.max(abs(np.linalg.norm(v, axis=1) - 1)) < 1e-5
                for v in q.values()
            ),
            "bone tracks",
        )

        def seam(other):
            for j in list(names) + [
                "hip",
                "draw",
                "release",
                "origin",
                "rotation",
                "arrow_nock",
                "arrow_tip",
                "arrow_visible",
            ]:
                require(
                    np.allclose(other[j][-1], x[j][0], atol=1e-6),
                    k + " " + j + " discontinuity",
                )

        if last:
            seam(last)
        if k == "chr_bow_aim_idle":
            seam(x)
        tracks[k] = (x["time"].astype("<f4"), x["hip"].astype("<f4"), q)
        last = x
    glb = append_glb(
        d,
        raw,
        tracks,
        expected_count=197,
        study="446 original bow cycle from partial 439 observations",
    )
    js = scene.patch((prev.STAGE / "studio.js").read_bytes(), data)

    def populate(folder):
        for k in meta["inputs"]:
            dst = folder / k
            if k == MODEL:
                dst.write_bytes(glb)
            elif k == "studio.js":
                dst.write_bytes(js)
                subprocess.run(["node", "--check", str(dst)], check=True)
            elif k == "verify.cjs":
                dst.write_bytes(
                    isolated((prev.STAGE / k).read_bytes())
                    .replace(b":19257/", b":19258/")
                    .replace(b"actualClips.size===198", b"actualClips.size===202")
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
            (folder / MODEL).read_bytes() == glb
            and (folder / "studio.js").read_bytes() == js,
            "existing 446 differs",
        )
        _, e, arr = read(folder / MODEL)
        require(
            e["animations"] == d["animations"] and len(e["animations"]) == 201,
            "clip drift",
        )
        for clip in e["animations"][-4:]:
            t, hip, q = tracks[clip["name"]]
            for ch in clip["channels"]:
                s = clip["samplers"][ch["sampler"]]
                key = ch["target"]
                expected = (
                    hip
                    if key["path"] == "translation"
                    else q[e["nodes"][key["node"]]["name"]]
                )
                require(
                    np.array_equal(arr(s["input"]).ravel(), t)
                    and np.array_equal(arr(s["output"]), expected),
                    "encoded pose",
                )
        room.verify(
            folder, False, json.loads((folder / META.name).read_bytes()), URL, ENTRY
        )

    room.stage(STAGE, populate, confirm)
    trials = []
    for key in data:
        file = key + ".npz"
        shutil.copyfile(SOURCE / file, OUT / file)
        trials.append(dict(clip=key, trial=True, source=release.digest(OUT / file)))
    (OUT / "trial.json").write_text(json.dumps(trials, indent=2))
    print(URL + ENTRY + "&gait=bow_2h_draw", release.digest(STAGE / MODEL))


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY)
    elif "--preview" in sys.argv:
        from motion429_preview import capture

        for k in CLIPS:
            if not (OUT / "views" / (k + ".json")).exists():
                capture(k, root=OUT, stage=STAGE, manifest=META, transform=scene.detail)
            scene.check(OUT, k)
    else:
        build()
