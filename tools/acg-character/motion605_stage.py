"""Right-hand dagger and wand variants with calibrated local sockets."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion601_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion590_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion605")
OUT = prev.OUT.with_name("motion605")
META = STAGE / "605.json"
PORT = 19417
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
IDLE = "chr_wpn_dagger_wand_1h_idle"
BLOCK = "chr_wpn_dagger_wand_1h_block"
FRONT = "chr_atk_dagger_wand_1h_front"
SWEEP = "chr_atk_dagger_wand_1h_sweep"
WAND = "chr_atk_dagger_wand_1h_ranged"
LABELS = {
    IDLE: "短刃待機",
    BLOCK: "短刃架防",
    FRONT: "短刃二連刺",
    SWEEP: "短刃橫切",
    WAND: "單手魔杖",
}
EVENT = {FRONT: 8, SWEEP: 10, WAND: 11}
LENGTHS = {IDLE: 60, BLOCK: 26, FRONT: 20, SWEEP: 24, WAND: 24}
SOURCE = OUT.parent / "motion590/body"


def config(k, x):
    return ("wand" if k == WAND else "dagger"), {}


def camera(js):
    return (
        rig.detail(
            js,
            "605",
            "...(clip.endsWith('idle')?[0,8,16,24,32,40,48,54,n-1]:[0,2,4,6,7,8,9,10,11,12,13,14,15,16,17,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.32,.36,3],[-3,.44,.36],[1.8,.74,1.35],[-2.12,.96,1.4]",
        )
        .replace("side?.175:1.31", "side?.165:1.46")
    )


def bind(inject):
    inject = shared.rigid(inject, "605", SOURCE, LENGTHS)
    a = inject.index("const x=Math.min")
    b = inject.index("if(v===views[0])message.textContent=props605", a)
    return (
        inject[:a].replace(
            "v.kit605=kit;",
            """
       const obj=kit[data.held];
       v.bones.get('RightHand').add(obj);
       obj.matrix.fromArray(data.mount);
       obj.matrix.decompose(obj.position,obj.quaternion,obj.scale);obj.matrixAutoUpdate=false;
       v.kit605=kit;""",
        )
        + "v.kit605[data.held].updateWorldMatrix(true,false);\n"
        + inject[b:]
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
        rig.build(
            study,
            prev,
            "605",
            "601 · 雙手大劍突進",
            "605 · 短刃與單手魔杖",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
            customize=bind,
        )


def report():
    rows = {}
    for k, i in EVENT.items():
        part = config(k, None)[0]
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        require(all(list(f["objects"]) == [part] for f in frames), "one right item")
        m = (
            np.array([f["objects"][part] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        tip = m[:, :3, 3] + m[:, :3, 1] * tools.geometry()[part][0][:, 1].max()
        with np.load(OUT / (k + ".npz")) as x:
            require(
                np.allclose(tip[i], x["impact"], atol=1e-5) and tip[i, 2] > 0.6, "event"
            )
        a = m[i, :3, 1]
        rows[k] = dict(
            frame=i,
            tip=tip[i].tolist(),
            direction=a.tolist(),
            velocity=((tip[i + 1] - tip[i - 1]) * 15).tolist(),
        )
        print(k, tip[i], a)
    (OUT / "aim.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
