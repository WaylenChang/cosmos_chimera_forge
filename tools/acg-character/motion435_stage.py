"""Preview the clearance-aware tool path with the selected shield branch intact."""

import json
import sys
import shutil
import subprocess
import numpy as np
from human_deformation import read
from motion429_rig import require
import motion433_stage as prev
import motion435_dense as dense
import motion431_stage as first
from motion430_stage import room, release, MODEL, ENTRY

STAGE = prev.STAGE.with_name("motion435")
OUT = dense.OUT
PORT = 19247
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "435.json"
NAME = first.NAME


def build():
    m = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, m, prev.URL, ENTRY)
    k = json.loads((OUT / "kinematics.json").read_bytes())
    point = k["edge"][23]
    glb = dense.MODEL.read_bytes()

    def populate(d):
        for key in m["inputs"]:
            dst = d / key
            if key == MODEL:
                dst.write_bytes(glb)
            elif key == "studio.js":
                s = (
                    (prev.STAGE / key)
                    .read_bytes()
                    .replace("433 · 劍盾格擋".encode(), "435 · 伐木與劍盾".encode())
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
                    (prev.STAGE / key).read_bytes().replace(b":19245/", b":19247/")
                )
            else:
                shutil.copyfile(prev.STAGE / key, dst)
        (d / "stage.json").write_text(json.dumps(dict(port=PORT)))
        info = dict(
            inputs={key: release.digest(d / key) for key in m["inputs"]}, generated={}
        )
        (d / META.name).write_text(json.dumps(info, indent=2))

    def confirm(d):
        require((d / MODEL).read_bytes() == glb, "existing 435 differs")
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
        json.dumps([dict(clip=NAME, trial=True, contact=point)])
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
    else:
        build()
