"""Single axe and shield. Only mount the tools used by the current clip."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion529_stage as prev
import motion466_stage as rig
import motion525_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion530")
OUT = prev.OUT.with_name("motion530")
META = STAGE / "530.json"
PORT = 19342
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
SWEEP = "chr_atk_axe_1h_sweep"
BLOCK = "chr_wpn_axe_1h_block"
IDLE = "chr_wpn_axe_1h_idle"
LABELS = {SWEEP: "單手斧橫切與盾牌", BLOCK: "單手斧架盾", IDLE: "單手斧持盾待機"}
LENGTHS = {SWEEP: 30, BLOCK: 28, IDLE: 60}
SOURCE = OUT.parent / "motion525/body"


def config(key, x):
    return "axe", {}


def camera(js):
    return (
        rig.detail(
            js,
            "530",
            "...(clip.endsWith('idle')?[0,8,16,24,31,39,47,53,n-1]:[0,4,7,10,12,13,14,15,17,19,22,25,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.2,.7,3],[3,.5,.85],[-1.4,-.56,-2],[-1,-.64,2.4]",
        )
        .replace("side?.175:1.31", "side?.155:1.34")
    )


def rigid(inject, tag, source, lengths):
    # Rigid props use the hand matrix at runtime. Keep sampled poses in the QA files only.
    marker = "const props" + tag + "="
    start = inject.index(marker) + len(marker)
    data, end = json.JSONDecoder().raw_decode(inject[start:])
    for key, t in data["tracks"].items():
        t.pop("pose")
        with np.load(source / (key + f"_{4 * lengths[key] - 3}.npz")) as x:
            for b in ("mount", "left_mount"):
                if b in x:
                    t[b] = x[b].T.ravel().tolist()
    return (
        inject[:start]
        + json.dumps(data, allow_nan=False, separators=(",", ":"))
        + inject[start + end :]
    )


def bind(inject):
    return bind_pair(inject, "530", SOURCE, LENGTHS)


def bind_pair(inject, tag, source, lengths):
    inject = rigid(inject, tag, source, lengths)
    code = ""
    for part, side, key in [
        ("axe", "Right", "mount"),
        ("shield", "Left", "left_mount"),
    ]:
        code += f"""{{
           const obj=kit.{part};
           v.bones.get('{side}Hand').add(obj);
           obj.matrix.fromArray(data.{key});
           obj.matrix.decompose(obj.position,obj.quaternion,obj.scale);
           obj.matrixAutoUpdate=false;
           }}"""
    a = inject.index("const x=Math.min")
    b = inject.index("if(v===views[0])message.textContent=props" + tag, a)
    return (
        inject[:a]
        .replace(
            "[data.held,...Object.keys(data.set)]",
            "[data.held,'shield',...Object.keys(data.set)]",
        )
        .replace("v.kit" + tag + "=kit;", code + "v.kit" + tag + "=kit;")
        + """for(const obj of Object.values(v.kit530)) obj.updateWorldMatrix(true,false);
    """.replace("kit530", "kit" + tag)
        + inject[b:]
    )


def checked(src, folder, key, n):
    count = (n - 1) * 4 + 1
    high = src / (key + f"_{count}.npz")
    with np.load(high) as x, np.load(src / (key + f"_{n}.npz")) as y:
        require(set(x.files) == set(y.files), key + " data")
        for b in y.files:
            require(
                np.allclose(
                    x[b][::4] if x[b].shape[:1] == (count,) else x[b], y[b], atol=1e-6
                ),
                b,
            )
        for b in ["mount", "left_mount"]:
            if b in x:
                require(x[b].shape == (4, 4) and np.allclose(x[b][3], [0, 0, 0, 1]), b)
    (Path(folder) / (key + ".npz")).hardlink_to(high)


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for key, n in LENGTHS.items():
            checked(SOURCE, folder, key, n)
        rig.build(
            study,
            prev,
            "530",
            "529 · 槍戟突進",
            "530 · 單手斧盾",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            customize=bind,
            substeps=SUBSTEPS,
        )


def check_left():
    stats = {}
    for key in LABELS:
        frames = json.loads((OUT / "views" / (key + ".json")).read_bytes())["frames"]
        m = (
            np.array([f["objects"]["shield"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        with np.load(OUT / (key + ".npz")) as pose:
            error = np.max(abs(m[:, :3, 3] - pose["left_origin"][:-1:SUBSTEPS]))
            rot = np.max(abs(m[:, :3, :3] - pose["left_rotation"][:-1:SUBSTEPS]))
            stats[key] = dict(left_error_m=float(error), rotation_max=float(rot))
            print("Shield", error, rot)
            require(error < 1e-5 and rot < 1e-4, "left shield transform")
    (OUT / "shield.json").write_text(json.dumps(stats, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        check_left()
