"""Animate the original preparation and stirring takes, including moving ingredients."""

import json
import sys
import shutil
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion476_stage as prev
import motion466_stage as rig
import motion477_prop as chopping
import motion479_prop as pot
import motion478_prop as bow
from motion482_stage import auxiliary as extra_parts, config as kitchen_config
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion484")
OUT = prev.OUT.with_name("motion484")
META = STAGE / "484.json"
PORT = 19296
URL = f"http://127.0.0.1:{PORT}"
CUT = "chr_cook_chop_prep"
MIX = "chr_craft_mix_alchemy"
RELOAD = "chr_reload_2h"
LABELS = {CUT: "備料切菜", MIX: "調配藥劑", RELOAD: "雙手裝填"}
SOURCE = OUT / "source"


def config(k, x):
    return ("launcher", {}) if k == RELOAD else kitchen_config(k, x)


def auxiliary(k, x):
    return {} if k == RELOAD else extra_parts(k, x)


def animate(js):
    extra = {k: auxiliary(k, np.load(SOURCE / (k + ".npz"))) for k in LABELS}
    return (
        " const extra484="
        + json.dumps(extra, allow_nan=False, separators=(",", ":"))
        + ";\n"
        + js.replace(
            "m.updateWorldMatrix(true,false);",
            """m.updateWorldMatrix(true,false);
    for(const [id,pose] of Object.entries(extra484[key])){
      const obj=v.kit484[id];
      obj.position.fromArray(pose[i]).lerp(new THREE.Vector3().fromArray(pose[j]),u);
      obj.quaternion.fromArray(pose[i],3).slerp(new THREE.Quaternion().fromArray(pose[j],3),u);
      obj.updateWorldMatrix(true,false);
    }""",
        )
    )


def camera(js):
    return (
        rig.detail(
            js,
            "484",
            "...(clip.endsWith('2h')?[0,12,20,26,32,39,47,56,67,n-1]:clip.endsWith('prep')?[0,24,29,30,32,54,78,102,126,142,n-1]:[0,14,28,42,55,75,92,109,132,152,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[1.5,.9,3],[3,.55,-.25],[1.8,-.95,1.7],[-.8,.15,2]",
        )
        .replace("side?.175:1.31", "side?.183:1.27")
    )


def create(study):
    SOURCE.mkdir(exist_ok=True, parents=True)
    for k, rev in [(CUT, 477), (MIX, 479), (RELOAD, 478)]:
        src = OUT.parent / f"motion{rev}/body" / (k + ".npz")
        dst = SOURCE / src.name
        if dst.exists():
            require(dst.read_bytes() == src.read_bytes(), "source changed")
        else:
            shutil.copyfile(src, dst)
    rig.build(
        study,
        prev,
        "484",
        "476 · 播種",
        "484 · 擴充動作",
        chopping.geometry() | pot.geometry() | {"launcher": bow.geometry()},
        config,
        SOURCE,
        LABELS,
        210,
        customize=animate,
    )


def verify(k, x):
    item, parts = config(k, x)
    return item, {
        name: value for name, value in parts.items() if name + "_rotation" not in x
    }


def check():
    for k in LABELS:
        with np.load(OUT / (k + ".npz")) as x:
            frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
            for name, poses in auxiliary(k, x).items():
                w = np.asarray(poses)[:-1]
                a = (
                    np.array([r["objects"][name] for r in frames])
                    .reshape(-1, 4, 4)
                    .transpose(0, 2, 1)
                )
                require(
                    np.max(abs(a[:, :3, 3] - w[:, :3])) < 1e-5
                    and np.max(abs(a[:, :3, :3] - R.from_quat(w[:, 3:]).as_matrix()))
                    < 1e-4,
                    name,
                )
                print(name, len(w), "verified")


if __name__ == "__main__":
    rig.run(sys.modules[__name__], verify, camera, create)
    if "--preview" in sys.argv:
        check()
