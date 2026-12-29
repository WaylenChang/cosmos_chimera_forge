"""Two-hand pickup support and continuous hammer grip with separate original 428 curves."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion580_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion568_prop as trap
import motion576_prop as hammer
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion582")
OUT = prev.OUT.with_name("motion582")
META = STAGE / "582.json"
PORT = 19394
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
IDLE = "chr_wpn_axe_hammer_2h_idle"
TRAP = "chr_trap_place"
LABELS = {TRAP: "雙手放置陷阱", IDLE: "雙手重錘待機"}
SPEC = {TRAP: (568, 40, "trap"), IDLE: (576, 60, "hammer")}


def config(k, x):
    return SPEC[k][2], {}


def camera(js):
    return (
        rig.detail(
            js,
            "582",
            "...(clip.endsWith('idle')?[0,8,16,24,32,40,48,54,n-1]:[0,5,10,14,17,19,20,21,22,23,24,26,28,32,35,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-.8,.32,3],[3,.6,.56],[1.85,.86,1.3],[-1.2,.97,1.4]",
        )
        .replace("side?.175:1.31", "side?.169:1.42")
    )


def reuse(inject):
    marker = "const props582="
    start = inject.index(marker) + len(marker)
    data, end = json.JSONDecoder().raw_decode(inject[start:])
    data["parts"].pop("hammer")
    inject = (
        inject[:start]
        + json.dumps(data, allow_nan=False, separators=(",", ":"))
        + inject[start + end :]
    )
    return inject.replace(
        "props582.parts[k]", "(k==='hammer'?props510.parts.hammer:props582.parts[k])"
    ).replace(
        "g.computeVertexNormals();",
        f"if(k==='hammer')g.translate(0,{-hammer.PIVOT},0);g.computeVertexNormals();",
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, (tag, n, _) in SPEC.items():
            shared.checked(OUT.parent / f"motion{tag}/body", folder, k, n)
        rig.build(
            study,
            prev,
            "582",
            "580 · 側袋配色與盾防",
            "582 · 放置陷阱與重錘待機",
            dict(hammer=hammer.geometry(), **trap.geometry()),
            config,
            Path(folder),
            [],
            213,
            customize=reuse,
            substeps=SUBSTEPS,
        )


def report():
    frames = json.loads((OUT / "views" / (TRAP + ".json")).read_bytes())["frames"]
    m = (
        np.array([f["objects"]["trap"] for f in frames])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
    height = (
        np.min((m[:, :3, :3] @ trap.geometry()["trap"][0].T)[:, 1, :], axis=1)
        + m[:, 1, 3]
    )
    with np.load(OUT / (TRAP + ".npz")) as x:
        require(
            np.allclose(m[22, :3, 3], x["impact"], atol=1e-6)
            and np.allclose(m[20:], m[20], atol=1e-5),
            "rest",
        )
        require(np.min(height) > -0.001 and np.max(abs(height[20:])) < 0.001, "floor")
    rows = dict(
        first_rest=20,
        effect=22,
        location=m[22, :3, 3].tolist(),
        minimum_y_m=height.tolist(),
    )
    print("Trap", rows["location"], height.min())
    (OUT / "floor.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
