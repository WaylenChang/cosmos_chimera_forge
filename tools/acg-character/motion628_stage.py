"""Seal the tube at the lip reference and release only the dart."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion626_parts as parts
import motion627_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion621_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion628")
OUT = prev.OUT.with_name("motion628")
META = STAGE / "628.json"
PORT = 19440
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True


IDLE = "chr_wpn_blowgun_idle"
SHOT = "chr_atk_blowgun_shot"
LABELS = {IDLE: "吹箭待機", SHOT: "吹箭瞄準射擊"}
SOURCE = OUT.parent / "motion621/body"
LENGTHS = {IDLE: 60, SHOT: 22}


def config(k, x):
    return "tube", {}


def camera(js):
    return (
        rig.detail(
            js,
            "628",
            "...(clip.endsWith('idle')?[0,8,16,24,32,40,48,54,n-1]:[0,3,5,7,9,10,11,12,13,14,15,16,17,18,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-.52,.27,3],[-3,.27,.08],[1.81,.58,1.54],[-2.19,.42,1.16]",
        )
        .replace("side?.175:1.31", "side?.165:1.18")
        .replace(
            "frames.push({objects,", "frames.push({objects,dart:!!kit.dart?.visible,"
        )
    )


def attach(inject):
    def payload(k, t):
        with np.load(SOURCE / (k + f"_{LENGTHS[k] * 4 - 3}.npz")) as x:
            t["mount"] = x["mount"].T.flatten().tolist()

    def objects(k):
        if k != SHOT:
            return {}
        with np.load(SOURCE / (k + "_85.npz")) as x:
            return dict(
                dart=parts.rigid(
                    x["dart_origin"], x["dart_rotation"], x["dart_visible"]
                )
            )

    inject = parts.extra(inject, "628", payload)
    inject = parts.attach(inject, "628", objects)
    inject = inject.replace(
        "v.kit628=kit;",
        """
       const tube=kit.tube;
       v.bones.get('RightHand').add(tube);
       tube.matrix.fromArray(data.mount);
       tube.matrix.decompose(tube.position,tube.quaternion,tube.scale);tube.matrixAutoUpdate=false;
       v.kit628=kit;""",
    )
    a = inject.index("const a=data.pose[i]")
    b = inject.index("for(const [name,part] of Object.entries(data.parts))", a)
    return inject[:a] + "v.kit628.tube.updateWorldMatrix(true,false);" + inject[b:]


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
        rig.build(
            study,
            prev,
            "628",
            "627 · 大鐮與鎖鐮",
            "628 · 吹箭瞄準射擊",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
            customize=attach,
        )


def report():
    frames = json.loads((OUT / "views" / (SHOT + ".json")).read_bytes())["frames"]
    with np.load(OUT / (SHOT + ".npz")) as x:
        m = parts.matrix(frames, "tube")
        mouth = m[:, :3, 3] + m[:, :3, 1] * tools.MOUTH
        muzzle = m[:, :3, 3] + m[:, :3, 1] * tools.TIP
        require(np.allclose(muzzle, x["muzzle"][:-1:4], atol=1e-5), "muzzle")
        gap = np.linalg.norm(mouth[14] - x["contact"][56])
        require(
            gap < 0.003 and np.allclose(-m[14, :3, 1], x["aim"][56], atol=1e-5),
            "lip contact",
        )
        dart = parts.matrix(frames, "dart")
        require(
            all(f["dart"] == (i >= 14) for i, f in enumerate(frames))
            and np.allclose(dart[:, :3, 3], x["dart_origin"][:-1:4], atol=1e-5),
            "dart",
        )
        result = dict(
            frame=14,
            lip_reference_gap_m=float(gap),
            muzzle=muzzle[14].tolist(),
            direction=(-m[14, :3, 1]).tolist(),
            target=x["target"].tolist(),
        )
        print(result)
        (OUT / "release.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
