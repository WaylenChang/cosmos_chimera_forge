"""Mount the two measured combat revisions on the existing props."""

from pathlib import Path
import sys
import json
import tempfile
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion690_stage as prev
import motion609_stage as cannon
import motion452_stage as blade
import motion692_stance as arc
import motion626_parts as parts
import motion569_digits as digits
import motion450_replace as replacement
from motion430_stage import MODEL, ENTRY, room, require
from motion429_preview import capture
from motion457_stage import assemble
from motion445_skin import analyze, skin_mesh
from human_deformation import read

OUT = prev.OUT.with_name("motion696")
STAGE = prev.STAGE.with_name("motion696")
META = STAGE / "696.json"
PORT = 19508
URL = f"http://127.0.0.1:{PORT}"
SWORD = "chr_atk_sword_1h_sweep"
NAMES = [SWORD, cannon.ARC]
SOURCES = {
    cannon.ARC: OUT.parent / "motion692/stance/body" / (cannon.ARC + "_141.npz"),
    SWORD: OUT.parent / "motion691/body" / (SWORD + "_109.npz"),
}


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    poses = {k: dict(np.load(p)) for k, p in SOURCES.items()}
    blocks = replacement.tracks(poses, substeps=4)
    glb = replacement.replace(prev.STAGE / MODEL, blocks, "696", substeps=4)
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        test = Path(folder) / MODEL
        test.write_bytes(glb)
        replacement.verify(test, prev.STAGE / MODEL, blocks)
    js = arc.mount((prev.STAGE / "studio.js").read_text(encoding="utf8"))
    require(
        js.count("690 · 攀台肘向") == 2 and js.count("const props609=") == 1,
        "parent script",
    )
    js = js.replace("690 · 攀台肘向", "696 · 劍盾與重弩").encode()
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
                    lambda js: blade.events(js).replace(
                        "0,4,f-3,f-1,f,f+1,f+3,n-1",
                        "0,2,5,7,8,9,10,11,12,13,14,15,16,17,19,22,24,n-1",
                    )
                )
                if k == SWORD
                else cannon.camera,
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
        if k == SWORD:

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

        else:
            require(all(list(f["objects"]) == ["heavy"] for f in frames), "one weapon")
            m = parts.matrix(frames, "heavy")
            e = json.loads((SOURCES[k].parent / "events.json").read_bytes())[k]
            tip = m[:, :3, 3] + m[:, :3, :3] @ e["muzzle_local_m"]
            require(
                np.allclose(tip, np.array(e["muzzle_world_m_30"])[:-1], atol=1e-5)
                and np.allclose(
                    m[:, :3, 2], np.array(e["unit_forward_30"])[:-1], atol=1e-5
                ),
                "orientation",
            )
            cue = e["attack"]
            pts = np.array(cue["control_points_m"])
            vec = pts[1] - pts[0]
            require(
                np.allclose(pts[0], tip[18], atol=1e-5)
                and np.allclose(vec / np.linalg.norm(vec), m[18, :3, 2], atol=1e-5)
                and np.allclose(pts[-1], cue["target_m"]),
                "trajectory",
            )
            result.update(hit=cue["target_m"], tip=tip[18].tolist())
        print({x: v for x, v in result.items() if x != "rotation_error"})
        result["skin"] = analyze(d, a, body, path)
        report[k] = result
        digits.OUT = OUT
        digits.confirm("696", k)
        (OUT / "audit.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
