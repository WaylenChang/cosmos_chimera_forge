"""Two-handed incoming guard. The axe and spear have separate fulcrums and palm rolls."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion582_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion512_prop as spear
import motion583_prop as axe
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion585")
OUT = prev.OUT.with_name("motion585")
META = STAGE / "585.json"
PORT = 19397
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
AXE = "chr_wpn_axe_hammer_2h_block"
POLE = "chr_wpn_spear_2h_block"
LABELS = {AXE: "雙刃巨斧架防", POLE: "雙手長槍架防"}
SPEC = {AXE: (583, 34, "axe"), POLE: (578, 30, "spear")}


def config(k, x):
    return SPEC[k][2], {}


def camera(js):
    return (
        rig.detail(js, "585", "0,3,6,8,10,12,14,16,18,20,23,26,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-.8,.32,3],[3,.6,.56],[1.85,.86,1.3],[-1.2,.97,1.4]",
        )
        .replace("side?.175:1.31", "side?.157:1.64")
    )


def reuse(inject):
    marker = "const props585="
    start = inject.index(marker) + len(marker)
    data, end = json.JSONDecoder().raw_decode(inject[start:])
    data["parts"].pop("spear")
    inject = (
        inject[:start]
        + json.dumps(data, allow_nan=False, separators=(",", ":"))
        + inject[start + end :]
    )
    return inject.replace(
        "props585.parts[k]", "(k==='spear'?props516.parts.spear:props585.parts[k])"
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, (tag, n, _) in SPEC.items():
            shared.checked(OUT.parent / f"motion{tag}/body", folder, k, n)
        rig.build(
            study,
            prev,
            "585",
            "582 · 放置陷阱與重錘待機",
            "585 · 長槍與巨斧架防",
            dict(spear=spear.geometry(), axe=axe.geometry()),
            config,
            Path(folder),
            [],
            213,
            customize=reuse,
            substeps=SUBSTEPS,
        )


def report():
    checks = {}
    for k, (_, _, part) in SPEC.items():
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        m = (
            np.array([f["objects"][part] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        xyz = (spear if part == "spear" else axe).geometry()[0]
        shaft = m[:, :3, 1]
        normal = m[:, :3, 2]
        low = np.min((m[:, :3, :3] @ xyz.T)[:, 1, :], axis=1) + m[:, 1, 3]
        print(k, float(low.min()), normal[len(m) // 2], shaft[len(m) // 2])
        require(float(low.min()) >= -0.001, "floor")
        checks[k] = dict(
            lowest_m=low.tolist(), shaft=shaft.tolist(), blade=normal.tolist()
        )
    (OUT / "stance.json").write_text(json.dumps(checks, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
