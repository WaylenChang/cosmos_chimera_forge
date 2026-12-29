"""Mount the calibrated braced plant with one unfolding standard."""

from pathlib import Path
import sys
import json
import tempfile
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion696_stage as prev
import motion594_stage as banner
import motion626_parts as parts
import motion569_digits as digits
import motion450_replace as replacement
from motion430_stage import MODEL, ENTRY, room, require
from motion429_preview import capture
from motion457_stage import assemble
from motion445_skin import analyze, skin_mesh
from human_deformation import read

OUT = prev.OUT.with_name("motion697")
STAGE = prev.STAGE.with_name("motion697")
META = STAGE / "697.json"
PORT = 19509
URL = f"http://127.0.0.1:{PORT}"
NAMES = [banner.KEY]
SOURCES = {
    banner.KEY: OUT.parent / "motion695/standoff/body" / (banner.KEY + "_141.npz")
}


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    poses = {k: dict(np.load(p)) for k, p in SOURCES.items()}
    blocks = replacement.tracks(poses, substeps=4)
    glb = replacement.replace(prev.STAGE / MODEL, blocks, "697", substeps=4)
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        test = Path(folder) / MODEL
        test.write_bytes(glb)
        replacement.verify(test, prev.STAGE / MODEL, blocks)
    js = (prev.STAGE / "studio.js").read_text(encoding="utf8")
    require(
        js.count("696 · 劍盾與重弩") == 2 and js.count("const props586=") == 1, "owner"
    )

    def set_banner(k, track):
        require(k == banner.KEY and track["held"] == "banner", "single banner")
        x = poses[k]
        with np.load(banner.OUT / (k + ".npz")) as base:
            require(
                np.array_equal(base["banner_position"], x["banner_position"]),
                "unchanged surface",
            )
        track["pose"] = parts.rigid(x["origin"], x["rotation"])["pose"]

    js = (
        parts.extra(js, "586", set_banner)
        .replace("696 · 劍盾與重弩", "697 · 立旗支撐")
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
            capture(k, root=OUT, stage=STAGE, manifest=META, transform=banner.camera)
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
        require(all(list(f["objects"]) == ["banner"] for f in frames), "one standard")
        m = parts.matrix(frames, "banner")
        low = m[:, :3, 3] - m[:, :3, 1] * 0.88
        fabric = np.array([f["cloth"] for f in frames]).reshape(-1, 492, 3)
        err = float(np.max(np.abs(fabric - x["banner_position"][:-1:4, 456:])))
        require(
            err < 1e-5
            and np.allclose(low[20:], x["impact"], atol=1e-5)
            and np.allclose(fabric[28:], fabric[28], atol=1e-5),
            "plant",
        )
        result.update(hit=low[20].tolist(), panel_error_m=err)
        print({x: v for x, v in result.items() if x != "rotation_error"})
        result["skin"] = analyze(d, a, body, path)
        report[k] = result
        digits.OUT = OUT
        digits.confirm("697", k)
        (OUT / "audit.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
