"""Preserve the existing hand socket, single tube and release-only dart."""

from pathlib import Path
import sys
import json
import tempfile
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion697_stage as prev
import motion628_stage as pipe
import motion626_parts as parts
import motion569_digits as digits
import motion450_replace as replacement
from motion430_stage import MODEL, ENTRY, room, require
from motion429_preview import capture
from motion457_stage import assemble
from motion445_skin import analyze, skin_mesh
from human_deformation import read

OUT = prev.OUT.with_name("motion698")
STAGE = prev.STAGE.with_name("motion698")
META = STAGE / "698.json"
PORT = 19510
URL = f"http://127.0.0.1:{PORT}"
NAMES = list(pipe.LENGTHS)
SOURCES = {
    k: OUT.parent / "motion694/body" / (k + f"_{4 * n - 3}.npz")
    for k, n in pipe.LENGTHS.items()
}


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    poses = {k: dict(np.load(p)) for k, p in SOURCES.items()}
    blocks = replacement.tracks(poses, substeps=4)
    glb = replacement.replace(prev.STAGE / MODEL, blocks, "698", substeps=4)
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        test = Path(folder) / MODEL
        test.write_bytes(glb)
        replacement.verify(test, prev.STAGE / MODEL, blocks)
    js = (prev.STAGE / "studio.js").read_text(encoding="utf8")
    require(
        js.count("697 · 立旗支撐") == 2 and js.count("const props628=") == 1, "owner"
    )

    def set_tube(k, track):
        require(k in NAMES and track["held"] == "tube", "single tube")
        x = poses[k]
        track["mount"] = x["mount"].T.flatten().tolist()
        track["pose"] = parts.rigid(x["origin"], x["rotation"])["pose"]
        if k == pipe.SHOT:
            require(set(track["parts"]) == {"dart"}, "one projectile")
            track["parts"]["dart"] = parts.rigid(
                x["dart_origin"], x["dart_rotation"], x["dart_visible"]
            )

    js = (
        parts.extra(js, "628", set_tube)
        .replace("697 · 立旗支撐", "698 · 吹箭與軍旗")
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
            capture(k, root=OUT, stage=STAGE, manifest=META, transform=pipe.camera)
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
        m = parts.matrix(frames, "tube")
        mouth = m[:, :3, 3] + m[:, :3, 1] * pipe.tools.MOUTH
        muzzle = m[:, :3, 3] + m[:, :3, 1] * pipe.tools.TIP
        require(
            np.allclose(muzzle, x["muzzle"][:-1:4], atol=1e-5)
            and np.allclose(-m[:, :3, 1], x["aim"][:-1:4], atol=1e-5),
            "direction",
        )
        if k == pipe.SHOT:
            gap = np.linalg.norm(mouth[14] - x["contact"][56])
            dart = parts.matrix(frames, "dart")
            require(
                gap < 0.003
                and all(f["dart"] == (i >= 14) for i, f in enumerate(frames))
                and np.allclose(dart[:, :3, 3], x["dart_origin"][:-1:4], atol=1e-5),
                "release",
            )
            result.update(
                lip_reference_mm=float(gap * 1000),
                tip=muzzle[14].tolist(),
                target=x["target"].tolist(),
            )
        else:
            require(all(list(f["objects"]) == ["tube"] for f in frames), "idle")
        print({x: v for x, v in result.items() if x != "rotation_error"})
        result["skin"] = analyze(d, a, body, path)
        report[k] = result
        digits.OUT = OUT
        digits.confirm("698", k)
        (OUT / "audit.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
