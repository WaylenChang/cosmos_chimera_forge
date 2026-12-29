"""Play the planted banner with a single owned panel and two fixed grips."""

import base64
import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion585_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion581_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion586")
OUT = prev.OUT.with_name("motion586")
META = STAGE / "586.json"
PORT = 19398
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
KEY = "chr_sup_war_banner_plant"
LABELS = {KEY: "軍旗頓地展開"}
SOURCE = OUT.parent / "motion581/body"


def config(k, x):
    return "banner", {}


def camera(js):
    return (
        rig.detail(js, "586", "0,4,8,12,15,18,19,20,21,22,23,24,26,28,31,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.21,.38,3],[3,.25,.26],[1.85,.74,1.3],[-1.4,.42,1.4]",
        )
        .replace("side?.175:1.31", "side?.152:1.68")
        .replace(
            "frames.push({objects,",
            "frames.push({objects,cloth:[...kit.banner.geometry.attributes.position.array.slice(456*3)],",
        )
        .replace(
            "eye.lookAt(center);",
            "if(!side){center.y+=.18;eye.position.y+=.18}eye.lookAt(center);",
        )
    )


def animate(inject):
    with np.load(SOURCE / (KEY + "_141.npz")) as x:
        p = x["banner_position"]
        verts = tools.geometry()["banner"][0]
        require(
            p.shape == (141, 948, 3)
            and np.allclose(p[0], verts)
            and np.allclose(p[:, :456], verts[:456]),
            "rigid body",
        )
        stream = base64.b64encode(p[:, 456:].astype("<f4").tobytes()).decode()
    return inject.replace(
        "v.kit586=kit;",
        """
       kit.banner.userData.panel=decode('_CLOTH_',Float32Array);
       kit.banner.frustumCulled=false;
       v.kit586=kit;""".replace("_CLOTH_", stream),
    ).replace(
        "m.updateWorldMatrix(true,false);",
        """
       const pos=m.geometry.attributes.position, verts=m.userData.panel, count=492*3;
       for(let k=0;k<count;k++)pos.array[456*3+k]=verts[i*count+k]*(1-u)+verts[j*count+k]*u;
       pos.needsUpdate=true;
       m.geometry.computeVertexNormals();
       m.updateWorldMatrix(true,false);""",
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        shared.checked(SOURCE, folder, KEY, 36)
        rig.build(
            study,
            prev,
            "586",
            "585 · 長槍與巨斧架防",
            "586 · 軍旗展開",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            customize=animate,
            substeps=SUBSTEPS,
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
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
