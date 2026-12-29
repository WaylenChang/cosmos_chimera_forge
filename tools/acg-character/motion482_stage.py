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
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion482")
OUT = prev.OUT.with_name("motion482")
META = STAGE / "482.json"
PORT = 19294
URL = f"http://127.0.0.1:{PORT}"
CUT = "chr_cook_chop_prep"
MIX = "chr_craft_mix_alchemy"
LABELS = {CUT: "備料切菜", MIX: "調配藥劑"}
SOURCE = OUT / "source"


def config(k, x):
    if k == CUT:
        return "knife", {name: [0, 0, 0] for name in ("table", "food", *chopping.NAMES)}
    return "paddle", {
        "cauldron": x["cauldron_origin"].tolist(),
        "liquid": x["liquid_origin"].tolist(),
    }


def auxiliary(k, x):
    result = {}
    for name in config(k, x)[1]:
        if name + "_rotation" not in x:
            continue
        n = len(x["time"])
        p = np.broadcast_to(x[name + "_origin"], (n, 3))
        q = R.from_matrix(x[name + "_rotation"]).as_quat()
        result[name] = np.c_[p, q].tolist()
    require(len(result) == (5 if k == CUT else 1), "extra moving parts")
    return result


def animate(js):
    extra = {k: auxiliary(k, np.load(SOURCE / (k + ".npz"))) for k in LABELS}
    return (
        " const extra482="
        + json.dumps(extra, allow_nan=False, separators=(",", ":"))
        + ";\n"
        + js.replace(
            "m.updateWorldMatrix(true,false);",
            """m.updateWorldMatrix(true,false);
    for(const [id,pose] of Object.entries(extra482[key])){
      const obj=v.kit482[id];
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
            "482",
            "...(clip.endsWith('prep')?[0,24,29,30,32,54,78,102,126,142,n-1]:[0,14,28,42,55,75,92,109,132,152,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1,.8,3],[-3,1.3,.2],[1.2,2.4,1],[-2,1.4,.75]",
        )
        .replace("side?.175:1.31", "side?.184:1.25")
    )


def create(study):
    SOURCE.mkdir(exist_ok=True, parents=True)
    for k, rev in [(CUT, 477), (MIX, 479)]:
        src = OUT.parent / f"motion{rev}/body" / (k + ".npz")
        dst = SOURCE / src.name
        if dst.exists():
            require(dst.read_bytes() == src.read_bytes(), "source changed")
        else:
            shutil.copyfile(src, dst)
    rig.build(
        study,
        prev,
        "482",
        "476 · 播種",
        "482 · 備料與調藥",
        chopping.geometry() | pot.geometry(),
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
