"""Replace the scythe in the paired hook, leaving the chain path untouched."""

import json
import sys
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.spatial.transform import Rotation
import motion628_stage as prev
import motion627_stage as first
import motion466_stage as rig
import motion530_stage as shared
from motion430_stage import room, require, release, MODEL, ENTRY as ENTRY
from motion450_replace import tracks, replace, verify
from motion457_stage import assemble

STAGE = prev.STAGE.with_name("motion632")
OUT = prev.OUT.with_name("motion632")
META = STAGE / "632.json"
PORT = 19444
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
KEY = first.REAP
LABELS = {KEY: "大鐮收割與回身"}
SOURCE = OUT.parent / "motion631/body"


def camera(js):
    return first.camera(js).replace(
        "0,3,5,7,9,11,13,14,15,16,17,18,19,20,22,25,27,n-1",
        "0,5,9,12,15,16,17,18,20,21,22,23,24,25,26,28,30,n-1",
    )


def create(study):
    require(OUT.name == STAGE.name == "motion632", "names")
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        shared.checked(SOURCE, folder, KEY, 34)
        path = Path(folder) / (KEY + ".npz")
        with np.load(path) as raw:
            x = dict(raw)
        part = tracks({KEY: x}, substeps=SUBSTEPS)
        glb = replace(prev.STAGE / MODEL, part, "632", substeps=SUBSTEPS)
        dest = Path(folder) / MODEL
        dest.write_bytes(glb)
        verify(dest, prev.STAGE / MODEL, part)
        js = (prev.STAGE / "studio.js").read_text(encoding="utf-8")
        mark = "const props627="
        require(
            js.count(mark) == 1 and js.count("function apply627(") == 1, "single owner"
        )
        start = js.index(mark) + len(mark)
        props, length = json.JSONDecoder().raw_decode(js[start:])
        require(
            set(props["tracks"]) == {KEY, first.CHAIN}
            and len(props["tracks"][KEY]["pose"]) == len(x["time"]) == 133,
            "scythe keys",
        )
        props["tracks"][KEY]["pose"] = np.c_[
            x["origin"], Rotation.from_matrix(x["rotation"]).as_quat()
        ].tolist()
        js = (
            js[:start]
            + json.dumps(props, separators=(",", ":"), allow_nan=False)
            + js[start + length :]
        )
        require("628 · 吹箭瞄準射擊" in js, "title")
        js = js.replace("628 · 吹箭瞄準射擊", "632 · 大鐮回身")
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
        np.array([f["objects"]["scythe"] for f in frames])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )

    def bundle(path):
        js = (path / "studio.js").read_text(encoding="utf-8")
        marker = "const props627="
        require(js.count(marker) == 1, "one active hook")
        return json.JSONDecoder().raw_decode(js[js.index(marker) + len(marker) :])[0]

    before, after = bundle(prev.STAGE), bundle(STAGE)
    require(
        before["tracks"][first.CHAIN] == after["tracks"][first.CHAIN]
        and before["parts"] == after["parts"],
        "chain drift",
    )
    e = json.loads((SOURCE / "events.json").read_bytes())[KEY]["contact"]
    tip = m[:, :3, 3] + m[:, :3, :3] @ e["local_m"]
    require(np.allclose(tip[17], e["point_m"], atol=1e-5), "inner edge")
    require(
        all(list(f["objects"]) == ["scythe"] for f in frames) and tip[17, 2] > 1.1,
        "one scythe",
    )
    rows = dict(
        frame=17,
        point=tip[17].tolist(),
        chain_preserved=True,
        velocity_30hz=((tip[18] - tip[16]) * 15).tolist(),
    )
    print(rows)
    (OUT / "impact.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], first.config, camera, create)
    if "--preview" in sys.argv:
        report()
