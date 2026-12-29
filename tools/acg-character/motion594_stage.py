"""Retain a single equipped banner with a revised planted stance and an unchanged panel."""

import json
import sys
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.spatial.transform import Rotation
import motion587_stage as prev
import motion586_stage as first
import motion466_stage as rig
import motion530_stage as shared
from motion430_stage import room, require, release, MODEL, ENTRY as ENTRY
from motion450_replace import tracks, replace, verify
from motion457_stage import assemble

STAGE = prev.STAGE.with_name("motion594")
OUT = prev.OUT.with_name("motion594")
META = STAGE / "594.json"
PORT = 19406
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
KEY = first.KEY
LABELS = first.LABELS
SOURCE = OUT.parent / "motion589/body"


def camera(js):
    return first.camera(js).replace("[-1.21,.38,3]", "[0,0,3]")


def create(study):
    require(OUT.name == STAGE.name == "motion594", "names")
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        shared.checked(SOURCE, folder, KEY, 36)
        path = Path(folder) / (KEY + ".npz")
        with np.load(path) as raw, np.load(first.OUT / path.name) as old:
            require(
                np.array_equal(raw["banner_position"], old["banner_position"]),
                "cloth changed",
            )
            x = dict(raw)
        part = tracks({KEY: x}, substeps=SUBSTEPS)
        glb = replace(prev.STAGE / MODEL, part, "594", substeps=SUBSTEPS)
        dest = Path(folder) / MODEL
        dest.write_bytes(glb)
        verify(dest, prev.STAGE / MODEL, part)
        js = (prev.STAGE / "studio.js").read_text(encoding="utf-8")
        mark = "const props586="
        require(
            js.count(mark) == 1 and js.count("function apply586(") == 1, "single owner"
        )
        start = js.index(mark) + len(mark)
        props, length = json.JSONDecoder().raw_decode(js[start:])
        require(
            set(props["tracks"]) == {KEY}
            and len(props["tracks"][KEY]["pose"]) == len(x["time"]) == 141,
            "banner keys",
        )
        props["tracks"][KEY]["pose"] = np.c_[
            x["origin"], Rotation.from_matrix(x["rotation"]).as_quat()
        ].tolist()
        js = (
            js[:start]
            + json.dumps(props, separators=(",", ":"), allow_nan=False)
            + js[start + length :]
        )
        require("587 · 持盾橫掃" in js, "title")
        js = js.replace("587 · 持盾橫掃", "594 · 軍旗側向落點")
        assemble(
            prev,
            STAGE,
            OUT,
            META,
            PORT,
            meta,
            glb,
            js.encode(),
            [],
            replacements=[KEY],
            compact=True,
        )
        shutil.copyfile(path, OUT / path.name)
        (OUT / "trial.json").write_text(
            json.dumps(
                [dict(clip=KEY, trial=True, source=release.digest(path))], indent=2
            )
        )


def report():
    frames = json.loads((OUT / "views" / (KEY + ".json")).read_bytes())["frames"]
    m = (
        np.array([f["objects"]["banner"] for f in frames])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
    low = m[:, :3, 3] - m[:, :3, 1] * 0.88
    c = np.array([f["cloth"] for f in frames]).reshape(-1, 492, 3)
    with np.load(OUT / (KEY + ".npz")) as x:
        error = float(np.max(abs(c - x["banner_position"][:-1:4, 456:])))
        require(
            error < 1e-5
            and np.allclose(low[20:], x["impact"], atol=1e-5)
            and np.allclose(c[28:], c[28], atol=1e-5),
            "placement",
        )
        require(all(list(f["objects"]) == ["banner"] for f in frames), "single banner")
    rows = dict(
        frame=20,
        base=low.tolist(),
        panel_error_m=error,
        vertical_span_m=np.ptp(c[:, :, 1], axis=1).tolist(),
    )
    print("Banner", low[20], error)
    (OUT / "plant.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], first.config, camera, create)
    if "--preview" in sys.argv:
        report()
