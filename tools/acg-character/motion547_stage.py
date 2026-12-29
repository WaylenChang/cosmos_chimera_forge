"""A shared wrist bind for the field guide and one locally deforming paper leaf."""

import sys
import json
import base64
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion546_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion539_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion547")
OUT = prev.OUT.with_name("motion547")
META = STAGE / "547.json"
PORT = 19359
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
KEY = "chr_handbook_open"
LABELS = {KEY: "手冊翻閱"}
LENGTHS = {KEY: 60}
SOURCE = OUT.parent / "motion539/body"


def config(key, x):
    return "book", {}


def camera(js):
    return (
        rig.detail(js, "547", "0,4,9,14,18,22,26,30,34,38,42,46,51,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.2,.7,3],[3,.3,.12],[1,.35,2],[-1,2,-1.2]",
        )
        .replace("side?.175:1.31", "side?.19:1.18")
        .replace(
            "frames.push({objects,",
            "frames.push({objects,pageVisible:kit.page.visible,page:[...kit.page.geometry.attributes.position.array],",
        )
    )


def bind(inject):
    inject = shared.rigid(inject, "547", SOURCE, LENGTHS)
    with np.load(SOURCE / (KEY + "_237.npz")) as x:
        require(
            np.allclose(x["mount"], x["left_mount"])
            and np.allclose(x["page_position"][0], tools.geometry()["page"][0]),
            "page bind",
        )
        vertices = x["page_position"].astype("<f4")
        require(np.isfinite(vertices).all() and len(vertices) == 237, "page keys")
        encoded = base64.b64encode(vertices.tobytes()).decode()
        mask = json.dumps(x["page_visible"].astype(bool).tolist())
    a = inject.index("const x=Math.min")
    b = inject.index("if(v===views[0])message.textContent=props547", a)
    code = """
        for(const obj of [kit.book,kit.page]){
            v.bones.get('LeftHand').add(obj);
            obj.matrix.fromArray(data.left_mount);
            obj.matrix.decompose(obj.position,obj.quaternion,obj.scale);
            obj.matrixAutoUpdate=false;
        }
        kit.page.frustumCulled=false;
        kit.page.userData.vertices=decode('_LEAF_',Float32Array);
        kit.page.userData.visible=_SHOW_;
    """.replace("_LEAF_", encoded).replace("_SHOW_", mask)
    return (
        inject[:a]
        .replace("[data.held,...Object.keys(data.set)]", "[data.held,'page']")
        .replace("v.kit547=kit;", code + "v.kit547=kit;")
        + """
    const x=Math.min(236,Math.max(0,v.mixer.existingAction(v.clip).time*120));
    const i=Math.floor(x),j=Math.min(i+1,236),u=x-i;
    const page=v.kit547.page,a=page.geometry.attributes.position,s=page.userData.vertices,n=a.array.length;
    for(let k=0;k<n;k++)a.array[k]=s[i*n+k]*(1-u)+s[j*n+k]*u;
    a.needsUpdate=true;
    page.geometry.computeVertexNormals();
    page.visible=page.userData.visible[Math.floor(x+.00001)];
    page.updateWorldMatrix(true,false);
    v.kit547.book.updateWorldMatrix(true,false);
    """
        + inject[b:]
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        shared.checked(SOURCE, folder, KEY, 60)
        rig.build(
            study,
            prev,
            "547",
            "546 · 回力鏢",
            "547 · 手冊翻閱",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            customize=bind,
            substeps=4,
        )


def report():
    frames = json.loads((OUT / "views" / (KEY + ".json")).read_bytes())["frames"]
    with np.load(OUT / (KEY + ".npz")) as x:
        p = np.array([f["page"] for f in frames]).reshape(len(frames), -1, 3)
        error = np.max(abs(p - x["page_position"][:-1:4]))
        active = np.array([f["pageVisible"] for f in frames])
        require(
            np.array_equal(active, x["page_visible"][:-1:4])
            and all(f["objects"]["page"] == f["objects"]["book"] for f in frames),
            "page ownership",
        )
        require(error < 1e-5, "paper geometry")
        report = dict(
            visible=np.flatnonzero(active).tolist(),
            error_m=float(error),
            vertices=p.shape[1],
        )
        (OUT / "paper.json").write_text(json.dumps(report, indent=2))
        print(report)


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
