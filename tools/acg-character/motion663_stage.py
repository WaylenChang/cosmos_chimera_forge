"""Replace two 428-normalized actions and their existing live prop data without creating a second kit."""

from pathlib import Path
import sys
import json
import tempfile
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion661_stage as prev
import motion653_body as guard
import motion433_preview as shield
import motion633_stage as reel
import motion626_parts as parts
import motion569_digits as digits
import motion450_replace as replacement
from motion430_stage import MODEL, ENTRY, room, require
from motion429_preview import capture
from motion457_stage import assemble
from motion445_skin import analyze, skin_mesh
from human_deformation import read

OUT = prev.OUT.with_name("motion663")
STAGE = prev.STAGE.with_name("motion663")
META = STAGE / "663.json"
PORT = 19475
URL = f"http://127.0.0.1:{PORT}"
NAMES = [guard.CLIP, reel.REEL]
SOURCES = {
    guard.CLIP: guard.DENSE,
    reel.REEL: OUT.parent / "motion654/body" / (reel.REEL + "_117.npz"),
}


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    poses = {k: dict(np.load(p)) for k, p in SOURCES.items()}
    blocks = replacement.tracks(poses, substeps=4)
    glb = replacement.replace(prev.STAGE / MODEL, blocks, "663", substeps=4)
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        test = Path(folder) / MODEL
        test.write_bytes(glb)
        replacement.verify(test, prev.STAGE / MODEL, blocks)
    js = guard.patch((prev.STAGE / "studio.js").read_bytes()).decode()
    require(
        js.count("661 · 轉向支撐") == 2 and js.count("const props633=") == 1,
        "parent script",
    )

    def update(k, track):
        if k == reel.SLING:
            return
        require(
            k == reel.REEL
            and track["held"] == "gun"
            and set(track["parts"]) == {"cord", "target"},
            "reel branch",
        )
        x = poses[k]
        track.update(
            pose=parts.rigid(x["origin"], x["rotation"])["pose"],
            parts=dict(
                cord=parts.cord(x["nodes"], 0.005), target=parts.rigid(x["target"])
            ),
        )

    js = (
        parts.extra(js, "633", update)
        .replace("661 · 轉向支撐", "663 · 盾反與魚叉回拉")
        .encode()
    )
    assemble(
        prev,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        glb,
        js,
        [],
        replacements=NAMES,
        compact=True,
    )
    (OUT / "trial.json").write_text(
        json.dumps(
            [
                dict(
                    clip=k,
                    trial=True,
                    source=sha256(SOURCES[k].read_bytes()).hexdigest(),
                )
                for k in NAMES
            ],
            indent=2,
        )
    )


def preview():
    _, d, a = read(STAGE / MODEL)
    body = skin_mesh(d, a)
    report = {}
    for trial in json.loads((OUT / "trial.json").read_bytes()):
        k = trial["clip"]
        require(
            sha256(SOURCES[k].read_bytes()).hexdigest() == trial["source"],
            "design drift",
        )
        x = dict(np.load(SOURCES[k]))
        path = OUT / "views" / (k + ".json")
        if not path.exists():
            capture(
                k,
                root=OUT,
                stage=STAGE,
                manifest=META,
                transform=(
                    lambda js: shield.detail(js).replace(
                        "0,2,4,6,7,10,16,n-1", "0,2,3,4,5,6,7,8,9,10,11,13,16,18,n-1"
                    )
                )
                if k == guard.CLIP
                else reel.camera,
            )
        data = json.loads(path.read_bytes())
        frames = data["frames"]
        require(len(frames) * 4 + 1 == len(x["time"]) and data["clip"] == k, "clock")
        err = {
            key: float(
                np.degrees(
                    (
                        R.from_quat([f["joints"][key][3:] for f in frames]).inv()
                        * R.from_quat(x[key][:-1:4])
                    ).magnitude()
                ).max()
            )
            for key in replacement.NAMES
        }
        print(k, max(err.values()), flush=True)
        require(max(err.values()) < 0.001, "body")
        result = dict(rotation_error=err)
        if k == guard.CLIP:

            def mat(name):
                return (
                    np.array([f[name] for f in frames])
                    .reshape(-1, 4, 4)
                    .transpose(0, 2, 1)
                )

            for side, key, prefix in (("Left", "l", "left_"), ("Right", "r", "")):
                prop = mat(side)
                grip = mat(key) @ x[prefix + "mount"]
                distance = np.linalg.norm(
                    prop[:, :3, 3] - x[prefix + "origin"][:-1:4], axis=1
                )
                rot = np.max(abs(prop[:, :3, :3] - x[prefix + "rotation"][:-1:4]))
                require(
                    distance.max() < 1e-5
                    and rot < 1e-5
                    and np.max(abs(grip - prop)) < 1e-5,
                    "mount",
                )
                result[side] = dict(max_mm=distance.max() * 1000, matrix=rot)
            shield_at_hit = mat("Left")[6]
            target = x["target"] - shield_at_hit[:3, 3]
            result["aim_deg"] = np.degrees(
                np.arccos(
                    np.dot(target / np.linalg.norm(target), shield_at_hit[:3, 2]).clip(
                        -1, 1
                    )
                )
            )
            require(result["aim_deg"] < 5, "target")
        else:
            require(
                all(set(f["objects"]) == {"gun", "cord", "target"} for f in frames),
                "kit",
            )
            gun = parts.matrix(frames, "gun")
            pos = parts.matrix(frames, "target")[:, :3, 3]
            muzzle = gun[:, :3, 3] + gun[:, :3, :3] @ reel.hook.MUZZLE
            nodes = x["nodes"][:-1:4]
            cord = (
                np.array([f["lines"]["cord"] for f in frames])
                .reshape(len(frames), 12, 2, 8, 3)
                .mean(axis=3)
            )
            require(
                np.allclose(cord[:, :, 0], nodes[:, :-1], atol=1e-5)
                and np.allclose(cord[:, :, 1], nodes[:, 1:], atol=1e-5),
                "cord",
            )
            require(
                np.allclose(muzzle, nodes[:, 0], atol=1e-5)
                and np.allclose(pos, nodes[:, -1], atol=1e-5)
                and pos[10, 2] - pos[-1, 2] > 0.5,
                "haul",
            )
            result.update(cue=pos[10].tolist(), end=pos[-1].tolist())
        print({x: v for x, v in result.items() if x != "rotation_error"})
        result["skin"] = analyze(d, a, body, path)
        report[k] = result
        digits.OUT = OUT
        digits.confirm("663", k)
        (OUT / "audit.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
