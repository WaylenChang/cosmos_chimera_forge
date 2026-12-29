"""Three synchronous right-hand releases with one in-flight instance each."""

import base64
import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion605_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion596_prop as tools
import motion596_body as body
from human_deformation import read
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion606")
OUT = prev.OUT.with_name("motion606")
META = STAGE / "606.json"
PORT = 19418
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True
CARD = "chr_throw_card"
BEAD = "chr_throw_bead"
CUBE = "chr_throw_cube"
LABELS = {CARD: "雙指飛牌", BEAD: "低手拋珠", CUBE: "旋鎖投方塊"}
SOURCE = OUT.parent / "motion596/body"


def config(k, x):
    return k.split("_")[-1], {}


def camera(js):
    return (
        rig.detail(
            js,
            "606",
            "...[0,3,6,9,...Array.from({length:8},(_,j)=>j+({chr_throw_card:12,chr_throw_bead:15,chr_throw_cube:18})[clip]-4),n-4,n-1]",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-.92,.31,3],[-3,.45,.12],[2,.4,1.3],[-1.78,.83,1.2]",
        )
        .replace("side?.175:1.31", "side?.137:1.28")
        .replace(
            "frames.push({objects,",
            """
        const active=[];
        v.clone.traverseVisible(m=>{if(m.isMesh&&(m.userData.prop431||/^Capture(Card|Bead|Cube)$/.test(m.name)))active.push(m.name)});
        frames.push({objects,active,held:v.studioProp.parent===v.bones.get('RightHand'),turn:kit.cube?[...kit.cube.geometry.attributes.position.array]:null,""",
        )
    )


def timing(raw):
    mark = b" function throwTime(clip,t){"
    require(raw.count(mark) == 1, "legacy clock")
    return raw.replace(
        mark,
        mark
        + b"\n  if(asset?.model.userData.rainProfile==='amemori_sumiha'&&props606.tracks[clip.name])return t;",
    )


def animate(inject):
    a = inject.index("const props606=") + len("const props606=")
    payload, end = json.JSONDecoder().raw_decode(inject[a:])
    _, doc, arr = read(body.SOURCE)
    B = body.calibration(doc, arr)[0]
    for k, t in payload["tracks"].items():
        name = t["held"]
        m = np.eye(4)
        m[:3, :3] = B["RightHand"][:3, :3].T @ body.BASIS
        m[:3, 3] = m[:3, :3] @ np.array(body.SPEC[name][0]) / 1000
        t["mount"] = m.T.flatten().tolist()
        t["cut"] = body.ITEMS[name][1] * 4
        t["pose"] = t["pose"][t["cut"] :]
    inject = (
        inject[:a]
        + json.dumps(payload, separators=(",", ":"), allow_nan=False)
        + inject[a + end :]
    )
    with np.load(SOURCE / (CUBE + "_129.npz")) as x:
        p = x["cube_position"]
        require(p.shape == (129, len(tools.geometry()["cube"][0]), 3), "lock")
        stream = base64.b64encode(p.astype("<f4").tobytes()).decode()
    return (
        inject.replace(
            "v.kit606=kit;",
            """
       if(kit.cube){kit.cube.userData.turn=decode('_CUBE_',Float32Array);kit.cube.frustumCulled=false}
       v.kit606=kit;""".replace("_CUBE_", stream),
        )
        .replace("Math.min(data.pose.length-1", "Math.min(data.cut+data.pose.length-1")
        .replace(
            "j=Math.min(i+1,data.pose.length-1)",
            "j=Math.min(i+1,data.cut+data.pose.length-1)",
        )
        .replace(
            "const a=data.pose[i],b=data.pose[j],m=v.kit606[data.held];",
            """
       const m=v.kit606[data.held],w=v.bones.get('RightHand');
       if(x<data.cut-.00001){
         if(m.parent!==w)w.add(m);
         m.matrix.fromArray(data.mount);m.matrix.decompose(m.position,m.quaternion,m.scale);
       }else{
         if(m.parent!==v.clone)v.clone.add(m);
         const a=data.pose[Math.max(0,i-data.cut)],b=data.pose[Math.max(0,j-data.cut)];
       """,
        )
        .replace(
            "m.updateWorldMatrix(true,false);",
            """
       }
       if(data.held==='cube'){
         const pos=m.geometry.attributes.position,verts=m.userData.turn,count=pos.array.length;
         for(let k=0;k<count;k++)pos.array[k]=verts[i*count+k]*(1-u)+verts[j*count+k]*u;
         pos.needsUpdate=true;m.geometry.computeVertexNormals();
       }
       m.updateWorldMatrix(true,false);""",
        )
    )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k in LABELS:
            shared.checked(SOURCE, folder, k, body.ITEMS[config(k, None)[0]][0] + 1)
        rig.build(
            study,
            prev,
            "606",
            "605 · 短刃與單手魔杖",
            "606 · 飛牌、拋珠與投方塊",
            tools.geometry(),
            config,
            Path(folder),
            [],
            213,
            substeps=4,
            customize=animate,
            postprocess=timing,
        )


def report():
    rows = {}
    for k in LABELS:
        part = config(k, None)[0]
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        require(all(f["active"] == ["Kit606" + part] for f in frames), "exclusive")
        m = (
            np.array([f["objects"][part] for f in frames])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        with np.load(OUT / (k + ".npz")) as x:
            require(
                np.array_equal(x["held"][:-1:4], [f["held"] for f in frames]),
                "hand release",
            )
            cut = round(float(x["release"]) * 30)
            dt = (np.arange(len(frames) - cut) / 30)[:, None]
            expected = x["launch"] + x["velocity"] * dt - [0, 4.905, 0] * dt**2
            require(
                np.allclose(m[cut:, :3, 3], expected, atol=1e-5)
                and x["velocity"][2] > 0,
                "flight",
            )
            if part == "cube":
                require(
                    np.allclose(
                        np.array([f["turn"] for f in frames]).reshape(-1, 160, 3),
                        x["cube_position"][:-1:4],
                        atol=1e-6,
                    ),
                    "turn",
                )
            rows[k] = dict(
                frame=cut,
                launch=x["launch"].tolist(),
                velocity=x["velocity"].tolist(),
                end=m[-1, :3, 3].tolist(),
                objects=1,
            )
    print(rows)
    (OUT / "release.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
