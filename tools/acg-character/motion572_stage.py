"""Original two-hand staff motions in the 428 room. Verify ring axes and the target plane."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion567_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion562_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion572")
OUT = prev.OUT.with_name("motion572")
META = STAGE / "572.json"
PORT = 19384
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
IDLE = "chr_wpn_staff_2h_idle"
LINE = "chr_atk_staff_2h_line"
CONE = "chr_atk_staff_2h_cone"
ARC = "chr_atk_staff_2h_arc"
LABELS = {
    IDLE: "雙手法杖待機",
    LINE: "法杖直線施放",
    CONE: "法杖扇面施放",
    ARC: "法杖拋射施放",
}
LENGTHS = {IDLE: 60, LINE: 30, CONE: 30, ARC: 34}
EVENT = {LINE: 14, CONE: 14, ARC: 18}
SOURCE = OUT.parent / "motion562/v2/body"


def config(k, x):
    return "staff", {}


def camera(js):
    return (
        rig.detail(
            js,
            "572",
            "...(clip.endsWith('idle')?[0,8,16,24,32,40,48,54,n-1]:clip.endsWith('arc')?[0,4,7,10,13,15,17,18,19,21,24,27,30,n-1]:[0,4,7,10,12,13,14,15,16,18,20,23,26,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-.67,.46,3],[3,.5,.33],[1.25,-1.05,2],[-1.34,-.9,2]",
        )
        .replace("side?.175:1.31", "side?.139:1.44")
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
            with np.load(Path(folder) / (k + ".npz")) as x:
                require(bool(x["held"].all() and x["visible"].all()), k)
        rig.build(
            study,
            prev,
            "572",
            "567 · 右側背袋",
            "572 · 雙手法杖",
            {"staff": tools.geometry()},
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
        )


def report():
    rows = {}
    for k, h in EVENT.items():
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        m = (
            np.array([f["objects"]["staff"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        focus = m[:, :3, 3] + m[:, :3, :3] @ tools.FOCUS
        normal = m[:, :3, 2]
        require(normal[h, 2] > 0.75 and focus[h, 2] > 0, k + " direction")
        if k == ARC:
            require(normal[h, 1] > 0.25, k + " elevation")
        observed = json.loads((SOURCE / "events.json").read_bytes())[k]
        require(
            observed["event"]["frame"] == h
            and np.allclose(focus[h], observed["actor_space_m"], atol=1e-5)
            and np.allclose(normal[h], observed["direction"], atol=1e-5),
            "event and direction",
        )
        rows[k] = dict(
            frame=h,
            ring=focus[h].tolist(),
            direction=normal[h].tolist(),
            forward_plane_3m=(
                focus[h] + normal[h] * (3.0 - focus[h, 2]) / normal[h, 2]
            ).tolist(),
        )
        print(k, h, focus[h], normal[h])
    (OUT / "aim.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
