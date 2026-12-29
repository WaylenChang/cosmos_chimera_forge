"""Keep one blade and one sheath through acquisition and return."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion622_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion616_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion623")
OUT = prev.OUT.with_name("motion623")
META = STAGE / "623.json"
PORT = 19435
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True


DRAW = "chr_weapon_draw"
STOW = "chr_weapon_sheathe"
LABELS = {DRAW: "左腰拔刀", STOW: "左腰收刀"}
SOURCE = OUT.parent / "motion616/body"


def config(k, x):
    return "dagger", {}


def camera(js):
    return (
        rig.detail(js, "623", "...Array.from({length:n},(_,i)=>i)")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[1.15,.43,3],[3,.5,.24],[1.26,.59,1.52],[-.83,.57,1.76]",
        )
        .replace("side?.175:1.31", "side?.225:1.28")
    )


def extra(inject, tag, add):
    a = inject.index("const props" + tag + "=") + len("const props" + tag + "=")
    data, end = json.JSONDecoder().raw_decode(inject[a:])
    for k, track in data["tracks"].items():
        add(k, track)
    return (
        inject[:a]
        + json.dumps(data, separators=(",", ":"), allow_nan=False)
        + inject[a + end :]
    )


def pair(inject):
    def add(k, t):
        with np.load(SOURCE / (k + "_69.npz")) as x:
            t["sheath"] = np.c_[
                x["left_origin"], R.from_matrix(x["left_rotation"]).as_quat()
            ].tolist()

    inject = extra(inject, "623", add)
    return inject.replace(
        "[data.held,...Object.keys(data.set)]", "[data.held,'sheath']"
    ).replace(
        "m.updateWorldMatrix(true,false);",
        """
        m.updateWorldMatrix(true,false);
        const sheath=v.kit623.sheath,l=data.sheath[i],r=data.sheath[j];
        sheath.position.fromArray(l).lerp(new THREE.Vector3().fromArray(r),u);
        sheath.quaternion.fromArray(l,3).slerp(new THREE.Quaternion().fromArray(r,3),u);
        sheath.updateWorldMatrix(true,false);""",
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k in LABELS:
            shared.checked(SOURCE, folder, k, 18)
        rig.build(
            study,
            prev,
            "623",
            "622 · 握鞍騎乘",
            "623 · 拔刀與收刀",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
            customize=pair,
        )


def report():
    rows = {}
    for k in LABELS:
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        require(
            all(set(f["objects"]) == {"sheath", "dagger"} for f in frames), "one pair"
        )
        mat = {
            name: np.array([f["objects"][name] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
            for name in ("sheath", "dagger")
        }
        m = mat["sheath"]
        with np.load(OUT / (k + ".npz")) as x:
            require(
                np.allclose(m[:, :3, 3], x["left_origin"][:-1:4], atol=1e-5)
                and np.allclose(m[:, :3, :3], x["left_rotation"][:-1:4], atol=1e-5),
                "sheath",
            )
            relative = np.linalg.inv(m) @ mat["dagger"]
            start, end = (6, 11) if k == DRAW else (11, 5)
            segment = relative[min(start, end) : max(start, end) + 1]
            require(
                np.allclose(relative[start], np.eye(4), atol=1e-5)
                and np.allclose(segment[:, [0, 2], 3], 0, atol=1e-5)
                and np.allclose(segment[:, :3, :3], np.eye(3), atol=1e-5)
                and abs(relative[end, 1, 3] + tools.DRAW_DISTANCE) < 1e-5,
                "insert",
            )
            rows[k] = dict(seated=start, clear=end, offset=relative[:, 1, 3].tolist())
            print(k, start, end)
    (OUT / "seat.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
