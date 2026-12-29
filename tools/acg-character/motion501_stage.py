"""Attach both project tools to the fitted wrists. Inspect each against FK from 497."""

import sys
import shutil
import json
import numpy as np
import motion499_stage as prev
import motion466_stage as rig
import motion497_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion501")
OUT = prev.OUT.with_name("motion501")
META = STAGE / "501.json"
PORT = 19313
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
KEY = "chr_craft_forge"
LABELS = {KEY: "鐵砧鍛造"}
SOURCE = OUT / "source"


def config(key, x):
    return "hammer", {k: x[k + "_origin"].tolist() for k in ("anvil", "stock")}


def camera(js):
    return (
        rig.detail(js, "501", "0,6,10,13,15,17,18,19,23,28,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.2,.7,3],[3,.5,.85],[1.1,.95,2],[-1,.58,2.4]",
        )
        .replace("side?.175:1.31", "side?.155:1.21")
    )


def bind(inject):
    with np.load(SOURCE / (KEY + ".npz")) as pose:
        code = ""
        for part, side, key in [
            ("hammer", "Right", "mount"),
            ("tongs", "Left", "left_mount"),
        ]:
            mount = pose[key]
            require(
                mount.shape == (4, 4) and np.max(abs(mount[3] - [0, 0, 0, 1])) < 1e-6,
                "mount",
            )
            code += f"""{{
           const obj=kit.{part};
           v.bones.get('{side}Hand').add(obj);
           obj.matrix.fromArray({json.dumps(mount.T.ravel().tolist(), allow_nan=False)});
           obj.matrix.decompose(obj.position,obj.quaternion,obj.scale);
           obj.matrixAutoUpdate=false;
           }}"""
    a = inject.index("const x=Math.min")
    b = inject.index("if(v===views[0])message.textContent=props501", a)
    return (
        inject[:a]
        .replace(
            "[data.held,...Object.keys(data.set)]",
            "[data.held,'tongs',...Object.keys(data.set)]",
        )
        .replace("v.kit501=kit;", code + "v.kit501=kit;")
        + """for(const obj of Object.values(v.kit501)) obj.updateWorldMatrix(true,false);
    """
        + inject[b:]
    )


def create(study):
    SOURCE.mkdir(parents=True, exist_ok=True)
    src = OUT.parent / "motion497/body"
    dst = SOURCE / (KEY + ".npz")
    high = src / (KEY + "_189.npz")
    with np.load(high) as x, np.load(src / (KEY + "_48.npz")) as y:
        require(abs(x["time"][72] - 0.6) < 1e-6, "event")
        for b in y.files:
            require(
                np.allclose(
                    x[b][::SUBSTEPS] if x[b].shape[:1] == (189,) else x[b],
                    y[b],
                    atol=1e-6,
                ),
                b,
            )
    if dst.exists():
        require(dst.read_bytes() == high.read_bytes(), "changed")
    else:
        shutil.copyfile(high, dst)
    rig.build(
        study,
        prev,
        "501",
        "499 · 雙手重武器",
        "501 · 鐵砧鍛造",
        tools.geometry(),
        config,
        SOURCE,
        [],
        213,
        customize=bind,
        substeps=SUBSTEPS,
    )


def check_left():
    frames = json.loads((OUT / "views" / (KEY + ".json")).read_bytes())["frames"]
    m = (
        np.array([f["objects"]["tongs"] for f in frames])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
    with np.load(OUT / (KEY + ".npz")) as pose:
        error = np.max(abs(m[:, :3, 3] - pose["left_origin"][:-1:SUBSTEPS]))
        rot = np.max(abs(m[:, :3, :3] - pose["left_rotation"][:-1:SUBSTEPS]))
        print("Tongs", error, rot)
        require(error < 1e-5 and rot < 1e-4, "left tong transform")


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        check_left()
