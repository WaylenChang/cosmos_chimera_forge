"""Use the measured octagonal staff contact in the existing 619 provider."""

from pathlib import Path
import sys
import json
import tempfile
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion683_stage as prev
import motion619_stage as staff
import motion672_clearance as arc
import motion626_parts as parts
import motion569_digits as digits
import motion450_replace as replacement
from motion430_stage import MODEL, ENTRY, room, require
from motion429_preview import capture
from motion457_stage import assemble
from motion445_skin import analyze, skin_mesh
from human_deformation import read

OUT = prev.OUT.with_name("motion685")
STAGE = prev.STAGE.with_name("motion685")
META = STAGE / "685.json"
PORT = 19497
URL = f"http://127.0.0.1:{PORT}"
NAMES = [staff.ARC]
SOURCES = {
    staff.ARC: OUT.parent / "motion672/clearance/body" / (staff.ARC + "_133.npz")
}


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    poses = {k: dict(np.load(p)) for k, p in SOURCES.items()}
    blocks = replacement.tracks(poses, substeps=4)
    glb = replacement.replace(prev.STAGE / MODEL, blocks, "685", substeps=4)
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        test = Path(folder) / MODEL
        test.write_bytes(glb)
        replacement.verify(test, prev.STAGE / MODEL, blocks)
    js = arc.mount((prev.STAGE / "studio.js").read_text(encoding="utf8"))
    require(
        js.count("683 · 滾身支撐") == 2 and js.count("const props619=") == 1,
        "parent script",
    )
    js = js.replace("683 · 滾身支撐", "685 · 長杖曲射").encode()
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
            capture(k, root=OUT, stage=STAGE, manifest=META, transform=staff.camera)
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
        require(all(list(f["objects"]) == ["staff"] for f in frames), "one staff")
        m = parts.matrix(frames, "staff")
        tip = m[:, :3, 3] + m[:, :3, :3] @ staff.tools.FOCUS
        require(
            np.allclose(tip, x["muzzle"][:-1:4], atol=1e-5)
            and np.allclose(m[:, :3, 2], x["aim"][:-1:4], atol=1e-5),
            "orientation",
        )
        t = float(x["flight_time"])
        hit = tip[18] + t * x["velocity"] - [0, 4.905 * t * t, 0]
        require(
            np.allclose(hit, x["target"], atol=1e-4) and m[18, 2, 2] > 0.5, "target"
        )
        result.update(hit=hit.tolist(), time=t, tip=tip[18].tolist())
        print({x: v for x, v in result.items() if x != "rotation_error"})
        result["skin"] = analyze(d, a, body, path)
        report[k] = result
        digits.OUT = OUT
        digits.confirm("685", k)
        (OUT / "audit.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
