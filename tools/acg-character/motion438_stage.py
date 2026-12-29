"""Preview the clearance-aware tool path with the selected shield branch intact."""

import json
import sys
import shutil
import subprocess
import numpy as np
from human_deformation import read
from motion429_rig import require
import motion435_stage as prev
import motion436_gloves as gloves
import motion435_dense as dense
import motion431_stage as first
from motion430_stage import room, release, MODEL, ENTRY

STAGE = prev.STAGE.with_name("motion438")
OUT = dense.OUT.parent.with_name("motion438")
PORT = 19250
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "438.json"
NAME = first.NAME


def build():
    m = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, m, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True, parents=True)
    cut = OUT.parent / "motion437/chop"
    k = json.loads((cut / "kinematics.json").read_bytes())
    point = k["edge"][23]
    require(release.digest(cut / "character.glb").startswith("7443a7e6"), "cut changed")
    glb, doc0, arr0 = read(cut / "character.glb")
    guard = "chr_perfect_block"
    (c,) = [x for x in doc0["animations"] if x["name"] == guard]
    q = {}
    access = {}
    for ch in c["channels"]:
        sampler = c["samplers"][ch["sampler"]]
        t = arr0(sampler["input"]).ravel()
        if ch["target"]["path"] == "translation":
            hips = arr0(sampler["output"])
        else:
            bone = doc0["nodes"][ch["target"]["node"]]["name"]
            q[bone] = arr0(sampler["output"]).copy()
            access[bone] = sampler["output"]
    corr = gloves.correct(doc0, arr0, {guard: (t, hips, q)})[guard][2]
    for bone, w in corr.items():
        if "Thumb" in bone:
            require(
                np.max(abs(np.linalg.norm(w, axis=1) - 1)) < 1e-5
                and sum(
                    s["output"] == access[bone]
                    for clip in doc0["animations"]
                    for s in clip["samplers"]
                )
                == 1,
                bone,
            )
            arr0(access[bone])[:] = w
        else:
            require(np.array_equal(w, arr0(access[bone])), bone)

    def populate(d):
        for key in m["inputs"]:
            dst = d / key
            if key == MODEL:
                dst.write_bytes(glb)
            elif key == "studio.js":
                s = (
                    (prev.STAGE / key)
                    .read_bytes()
                    .replace(
                        "435 · 伐木與劍盾".encode(), "438 · 劍盾與伐木複核".encode()
                    )
                )
                a = s.index(b"const axeData431=") + len(b"const axeData431=")
                b = s.index(b";", a)
                data = json.loads(s[a:b])
                data["contact"] = point
                dst.write_bytes(
                    s[:a] + json.dumps(data, separators=(",", ":")).encode() + s[b:]
                )
                subprocess.run(["node", "--check", str(dst)], check=True)
            elif key == "verify.cjs":
                dst.write_bytes(
                    (prev.STAGE / key).read_bytes().replace(b":19247/", b":19250/")
                )
            else:
                shutil.copyfile(prev.STAGE / key, dst)
        (d / "stage.json").write_text(json.dumps(dict(port=PORT)))
        info = dict(
            inputs={key: release.digest(d / key) for key in m["inputs"]}, generated={}
        )
        (d / META.name).write_text(json.dumps(info, indent=2))

    def confirm(d):
        require((d / MODEL).read_bytes() == glb, "existing 438 differs")
        _, doc, arr = read(d / MODEL)
        _, old, _ = read(prev.STAGE / MODEL)
        require(old["animations"][:-1] == doc["animations"][:-1], "catalog drift")
        clip = doc["animations"][-1]
        require(clip["name"] == NAME and len(clip["channels"]) == 54, "clip")
        for s in clip["samplers"]:
            require(
                np.allclose(arr(s["input"]).ravel(), np.arange(129) / 120, atol=1e-6)
                and np.isfinite(arr(s["output"])).all(),
                "grid",
            )
        room.verify(d, False, json.loads((d / META.name).read_bytes()), URL, ENTRY)

    room.stage(STAGE, populate, confirm)
    (OUT / "trial.json").write_text(
        json.dumps(
            [dict(clip=NAME, trial=True, contact=point), dict(clip=guard, trial=True)]
        )
    )
    print(URL + ENTRY + "&gait=gather_chop", release.digest(STAGE / MODEL))


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY + "&gait=gather_chop")
    elif "--preview" in sys.argv:
        import motion431_preview as view

        view.capture(NAME, root=OUT, stage=STAGE, manifest=META, transform=view.detail)
        view.check(STAGE, OUT)
        import motion433_preview as shield

        guard = "chr_perfect_block"
        view.capture(
            guard, root=OUT, stage=STAGE, manifest=META, transform=shield.detail
        )
        record = json.loads((OUT / "views" / (guard + ".json")).read_bytes())
        require(len(record["frames"]) == 21 and 6 in record["cols"], "guard timing")
        source = json.loads((OUT.parent / "motion433/kinematics.json").read_bytes())
        for side in ["Left", "Right"]:
            actual = (
                np.array([row[side] for row in record["frames"]])
                .reshape(-1, 4, 4)
                .transpose(0, 2, 1)
            )
            require(
                abs(actual - np.array(source["props"][side])[:-1]).max() < 1e-5,
                "guard prop",
            )
    else:
        build()
