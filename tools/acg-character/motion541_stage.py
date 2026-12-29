"""Contact with an original AGC companion. Retire the berry after handoff."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion532_stage as prev
import motion530_stage as rigid
import motion466_stage as rig
import motion534_prop as tools
from motion430_stage import ENTRY as ENTRY, require
from scipy.spatial.transform import Rotation as R
from motion450_replace import NAMES

STAGE = prev.STAGE.with_name("motion541")
OUT = prev.OUT.with_name("motion541")
META = STAGE / "541.json"
PORT = 19353
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
KEY = "chr_item_use_other"
LABELS = {KEY: "俯身餵食野果"}
LENGTHS = {KEY: 41}
SOURCE = OUT.parent / "motion534/body"


def config(key, x):
    return "berry", {"stone": x["stone_origin"].tolist()}


def camera(js):
    return (
        rig.detail(js, "541", "0,5,10,13,16,18,19,20,21,22,25,30,35,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-2.2,.7,2.8],[-3,.3,.22],[1.4,-.56,2],[-2,.95,1.2]",
        )
        .replace("side?.175:1.31", "side?.17:1.27")
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone().set(0,.86,.18);",
        )
        .replace(
            "frames.push({objects,", "frames.push({objects,berryReleased:!kit.berry,"
        )
    )


def bind(inject):
    inject = rigid.rigid(inject, "541", SOURCE, LENGTHS)
    a = inject.index("const x=Math.min")
    b = inject.index("if(v===views[0])message.textContent=props541", a)
    return (
        inject[:a]
        .replace(
            "if(!v.kit541){",
            """
    const holding=v.mixer.existingAction(v.clip).time*120 < 81-0.0001;
    if(holding&&v.kit541&&!v.kit541.berry)drop541(v);
    if(!v.kit541){""",
        )
        .replace(
            "v.kit541=kit;",
            """
        kit.stone.rotation.y=Math.PI;
        const obj=kit.berry;
        v.bones.get('RightHand').add(obj);
        obj.matrix.fromArray(data.mount);
        obj.matrix.decompose(obj.position,obj.quaternion,obj.scale);
        obj.matrixAutoUpdate=false;
        v.kit541=kit;""",
        )
        + """
    const berry=v.kit541.berry;
    if(!holding&&berry){
        berry.parent?.remove(berry);
        berry.geometry.dispose();
        berry.material.dispose();
        delete v.kit541.berry;
        v.studioProp=v.kit541.stone;
        v.studioPropId=v.studioProp.name;
    }
    for(const m of Object.values(v.kit541))m.updateWorldMatrix(true,false);
    """
        + inject[b:]
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    tools.verify_target()
    with TemporaryDirectory(dir=OUT) as folder:
        rigid.checked(SOURCE, folder, KEY, 41)
        with np.load(Path(folder) / (KEY + ".npz")) as x:
            require(
                np.array_equal(
                    x["visible"].reshape(-1).astype(bool), np.arange(161) <= 80
                ),
                "handoff",
            )
            require(np.linalg.norm(x["origin"][80] - tools.TARGET) < 1e-5, "aim")
        rig.build(
            study,
            prev,
            "541",
            "532 · 持瓶飲用",
            "541 · 夥伴餵食",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            customize=bind,
            substeps=SUBSTEPS,
        )


def report():
    frames = json.loads((OUT / "views" / (KEY + ".json")).read_bytes())["frames"]
    with np.load(OUT / (KEY + ".npz")) as pose:
        require(
            len(frames) == 40
            and all(
                f["berryReleased"] == (i > 20)
                and set(f["objects"]) == ({"stone", "berry"} if i <= 20 else {"stone"})
                for i, f in enumerate(frames)
            ),
            "inventory",
        )
        peak = 0.0
        for bone in NAMES:
            x = R.from_quat([f["joints"][bone][3:] for f in frames])
            y = R.from_quat(pose[bone][:-1:4])
            peak = max(peak, float(np.degrees((x.inv() * y).magnitude()).max()))
        require(peak < 0.001, "pose")
        a = (
            np.array([f["objects"]["stone"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        b = (
            np.array([f["objects"]["berry"] for f in frames[:21]])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        require(
            np.max(abs(a[:, :3, 3] - pose["stone_origin"])) < 1e-5
            and np.max(abs(a[:, :3, :3] - pose["stone_rotation"])) < 1e-5,
            "receiver",
        )
        require(
            np.max(abs(b[:, :3, 3] - pose["origin"][:81:4])) < 1e-5
            and np.max(abs(b[:, :3, :3] - pose["rotation"][:81:4])) < 1e-4,
            "grip",
        )
        lip = a[20, :3, 3] + a[20, :3, :3] @ tools.FACE
        gap = np.linalg.norm(lip - b[20, :3, 3]) - tools.RADIUS
        report = dict(f=20, lip=lip.tolist(), gap_mm=float(gap * 1000), peak_deg=peak)
        print(report)
        require(abs(gap - 0.00035) < 0.00001, "contact")
        (OUT / "feed.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    if "--preview" in sys.argv:
        from motion429_preview import capture

        if not (OUT / "views" / (KEY + ".json")).exists():
            capture(KEY, root=OUT, stage=STAGE, manifest=META, transform=camera)
        report()
    else:
        rig.run(sys.modules[__name__], config, camera, create)
