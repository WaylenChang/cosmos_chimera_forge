"""A separate dressed 431 preview for the new two-hand standing block cut."""

import json
import sys
import shutil
import subprocess
import numpy as np
from human_deformation import read
import motion430_stage as base
from motion429_rig import require
import motion431_prop as prop
import motion429_hands as h

STAGE = base.STAGE.with_name("motion431")
OUT = base.OUT.with_name("motion431") / "chop"
MODEL = base.MODEL
PORT = 19243
URL = f"http://127.0.0.1:{PORT}"
NAME = "chr_gather_chop"
ENTRY = base.ENTRY
room = base.room
META = STAGE / "431.json"
SOURCE = "46240da1c522ff654fadd664e91d53148736f3331dd3d9acbbf21a441e049f29"


def validate(path):
    _, d, a = read(path)
    _, old, _ = read(base.STAGE / MODEL)
    require(
        d["animations"][:-1] == old["animations"]
        and d["animations"][-1]["name"] == NAME,
        "old clips",
    )
    order, inv, _ = h.rig(d, a)
    inputs = json.loads((OUT / "kinematics.json").read_bytes())
    tool = prop.axe.solve(d, a)
    for k, t, c in h.clips(d, a, order):
        if k != NAME:
            continue
        require(len(t) == 33, "samples")
        w = h.pose(d["nodes"], order, c, len(t))
        for side in h.SIDES:
            hand = w[side + "Hand"]
            mat = hand[:, :3, :3] @ tool[side]["rotation"].T
            e = hand[:, :3, 3] + mat @ (tool["edge"] - tool[side]["wrist"])
            require(
                np.max(np.linalg.norm(e - inputs["edge"], axis=1)) < 0.00001,
                side + " contact",
            )
        break
    else:
        raise ValueError("no cut")


def build(cached=False):
    m = json.loads(base.MANIFEST.read_bytes())
    room.verify(base.STAGE, False, m, base.URL, ENTRY)
    require(m["inputs"][MODEL] == SOURCE, "wrong input")
    raw, d, a = read(base.STAGE / MODEL)
    if cached:
        z = np.load(OUT / "sample.npz")
        track = z["t"], z["xyz"], {k: z[k] for k in z.files if k not in ["t", "xyz"]}
        contact = json.loads((OUT / "kinematics.json").read_bytes())["edge"][23]
    else:
        from motion431_chop import solve

        track, contact = solve(d, a)
    require(len(track[2]) == 53, "core")
    glb = base.prev.append_glb(
        d,
        raw,
        {NAME: track},
        expected_count=195,
        study="431 original standing block cut",
    )

    def populate(folder):
        for k in m["inputs"]:
            path = folder / k
            if k == MODEL:
                path.write_bytes(glb)
            elif k == "studio.js":
                s = (
                    (base.STAGE / k)
                    .read_bytes()
                    .replace("430 · 空手試作".encode(), "431 · 伐木試作".encode())
                )
                s = s.replace(
                    b"const climbStart=", b"const climbStart=startup==='gather_chop'||"
                )
                path.write_bytes(prop.patch(s, contact))
                subprocess.run(["node", "--check", str(path)], check=True)
            elif k == "verify.cjs":
                path.write_bytes(
                    (base.STAGE / k)
                    .read_bytes()
                    .replace(b":19242/", b":19243/")
                    .replace(b"actualClips.size===196", b"actualClips.size===197")
                )
            else:
                shutil.copyfile(base.STAGE / k, path)
        (folder / "stage.json").write_text(json.dumps(dict(port=PORT)))
        info = dict(
            inputs={k: base.release.digest(folder / k) for k in m["inputs"]},
            generated={},
        )
        (folder / META.name).write_text(json.dumps(info, indent=2))

    def confirm(folder):
        require((folder / MODEL).read_bytes() == glb, "existing 431 differs")
        validate(folder / MODEL)
        room.verify(
            folder, False, json.loads((folder / META.name).read_bytes()), URL, ENTRY
        )

    room.stage(STAGE, populate, confirm)
    (OUT / "trial.json").write_text(
        json.dumps([dict(clip=NAME, trial=True, contact=contact)])
    )
    print(URL + ENTRY + "&gait=gather_chop", base.release.digest(STAGE / MODEL))


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY + "&gait=gather_chop")
    else:
        build("--cache" in sys.argv)
