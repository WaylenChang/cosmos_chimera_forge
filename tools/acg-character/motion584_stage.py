"""Test shield coverage during guard, recoil, crouch and loss of balance."""

import sys
import json
import motion530_stage as axes
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion577_stage as prev
import motion466_stage as rig
import motion570_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion584")
OUT = prev.OUT.with_name("motion584")
META = STAGE / "584.json"
PORT = 19396
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
BLOCK = "chr_block"
HIT = "chr_block_hit"
LOW = "chr_crouch_block"
BREAK = "chr_guard_break"
LABELS = {BLOCK: "立姿舉盾", HIT: "盾面受擊", LOW: "低姿盾防", BREAK: "失衡破防"}
LENGTHS = {BLOCK: 30, HIT: 16, LOW: 28, BREAK: 45}
SOURCE = OUT.parent / "motion570/shield_only"


def config(key, x):
    return "shield", {}


def camera(js):
    return (
        rig.detail(
            js,
            "584",
            "...(clip.endsWith('_hit')?[0,1,2,3,4,5,6,7,8,10,12,13,n-1]:clip.endsWith('_break')?[0,4,6,8,10,11,14,17,20,24,27,28,31,35,39,n-1]:[0,3,6,9,11,12,14,16,18,20,22,24,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.2,.7,3],[-3,.3,.46],[-2.5,-.5,-.5],[-1.2,-.36,1.45]",
        )
        .replace("side?.175:1.31", "side?.155:1.52")
        .replace(
            "eye.lookAt(center);",
            "if(row===2){eye.near=eye.position.distanceTo(center)-.096;eye.updateProjectionMatrix()} eye.lookAt(center);",
        )
    )


def bind(inject):
    start = inject.index("const props584=") + len("const props584=")
    data, end = json.JSONDecoder().raw_decode(inject[start:])
    require(set(data.pop("parts")) == {"shield"}, "parts")
    inject = (
        inject[:start]
        + json.dumps(data, allow_nan=False, separators=(",", ":"))
        + inject[start + end :]
    )
    inject = inject.replace(
        "props584.parts[k]", "(props548.parts[k]||props530.parts[k])"
    )
    inject = axes.rigid(inject, "584", SOURCE, LENGTHS)
    a = inject.index("const x=Math.min")
    b = inject.index("if(v===views[0])message.textContent=props584", a)
    return (
        inject[:a].replace(
            "v.kit584=kit;",
            """
       const obj=kit.shield;
       v.bones.get('LeftHand').add(obj);
       obj.matrix.fromArray(data.left_mount);
       obj.matrix.decompose(obj.position,obj.quaternion,obj.scale);obj.matrixAutoUpdate=false;
       v.kit584=kit;""",
        )
        + "v.kit584.shield.updateWorldMatrix(true,false);\n"
        + inject[b:]
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for key, n in LENGTHS.items():
            axes.checked(SOURCE, folder, key, n)
        # The 428 room keeps a terminal key at 1 s beyond the 30 authored guard samples.
        # Write a separate copy to prevent any writes through a source hard link.
        path = Path(folder) / (BLOCK + ".npz")
        with np.load(path) as x:
            data = {
                k: (
                    np.concatenate([v, np.repeat(v[-1:], 4, axis=0)])
                    if v.shape[:1] == (117,)
                    else v
                )
                for k, v in x.items()
            }
            require(
                len(x["time"]) == 117 and np.allclose(x["time"], np.arange(117) / 120),
                "guard duration",
            )
        data["time"] = (np.arange(121) / 120).astype("<f4")
        padded = Path(folder) / "guard-terminal.npz"
        np.savez(padded, **data)
        padded.replace(path)
        for key in LABELS:
            path = Path(folder) / (key + ".npz")
            with np.load(path) as x:
                require("origin" not in x, "expected an empty right hand")
                normalized = dict(
                    x, origin=x["left_origin"], rotation=x["left_rotation"]
                )
            copy = Path(folder) / "left.npz"
            np.savez(copy, **normalized)
            copy.replace(path)
        rig.build(
            study,
            prev,
            "584",
            "577 · 側袋燈飾與收回",
            "584 · 左盾右手放鬆",
            tools.geometry(True),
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
        paired = json.loads(
            (OUT.parent / "motion579/views" / (key + ".json")).read_bytes()
        )["frames"]
        for f, g in zip(frames, paired, strict=True):
            require(
                set(f["objects"]) == {"shield"}
                and np.allclose(
                    f["objects"]["shield"], g["objects"]["shield"], atol=1e-5
                ),
                "left transform parity",
            )
            require(
                all(
                    np.allclose(q, g["joints"][name], atol=1e-5)
                    for name, q in f["joints"].items()
                    if not name.startswith("Right")
                ),
                "non-right bone parity",
            )
        m = (
            np.array([f["objects"]["shield"] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        with np.load(OUT / (key + ".npz")) as pose:
            error = np.max(abs(m[:, :3, 3] - pose["left_origin"][:-1:SUBSTEPS]))
            rot = np.max(abs(m[:, :3, :3] - pose["left_rotation"][:-1:SUBSTEPS]))
            hip = np.array([f["joints"]["Hips"][:3] for f in frames])
            z = hip[:, 2] - hip[0, 2]
            expected = pose["hip"][:-1:4, 2] - pose["hip"][0, 2]
            require(np.max(abs(expected - z)) < 0.0001, "hip travel")
            stats[key] = dict(
                left_error_m=float(error),
                rotation_max=float(rot),
                travel_error_m=float(np.max(abs(expected - z))),
            )
            if key == HIT:
                event = json.loads((SOURCE / "events.json").read_bytes())[key]
                require(event["frame"] == 2 and event["event"] == "ev_spawn_fx", "hit")
                point = np.array(event["impact"])
                local = pose["left_rotation"][8].T @ (point - pose["left_origin"][8])
                require(
                    np.linalg.norm(m[2, :3, :3] @ local + m[2, :3, 3] - point) < 1e-5,
                    "contact",
                )
                stats[key].update(impact=point.tolist(), frame=2)
            print("Shield", error, rot)
            require(error < 1e-5 and rot < 1e-4, "left shield transform")
    (OUT / "shield.json").write_text(json.dumps(stats, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        check_left()
