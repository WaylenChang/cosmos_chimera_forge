"""Compare strike mechanics, shield loss and bow shots from serial fitting captures."""

import json
import sys
from PIL import Image
import numpy as np
from motion429_preview import capture
from motion429_rig import require
import motion450_stage as archery
import motion452_stage as cuts
import motion457_stage as shield
from motion446_film import transform, encode

OUT = shield.OUT.with_name("motion461")
LABELS = {**archery.LABELS, **cuts.LABELS, "chr_shield_break": "盾破"}


def view(js):
    return (
        js.replace(
            "const focus=at('Hips').lerp(at('Head'),.12);",
            "const focus=at('Hips').lerp(at('Head'),.17);focus.z+=.26;",
        )
        .replace(
            "[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]",
            "[-1.15,.25,3],[-3,.12,0],[-.7,.5,-2],[-2,1.12,1]",
        )
        .replace("side?.156:1.22", "side?.178:1.56")
    )


def detail(js):
    code = transform(js, view=view)
    code = code.replace(
        "eye.lookAt(center);eye.updateMatrixWorld();",
        """
       if(side){
          const tool=v.gear433?.[side];
          if(tool){
             const q=tool.getWorldQuaternion(new THREE.Quaternion());
             const dir=side==='Left'?[2,1.2,-1.52]:[2,.53,-.46];
             eye.position.set(...dir).applyQuaternion(q).normalize().multiplyScalar(3).add(center);
             eye.up.set(0,1,0).applyQuaternion(q);
          }else{
             eye.position.set(...(side==='Left'?[2,.55,-1]:[-2,.8,1])).normalize().multiplyScalar(3).add(center);
          }
          eye.near=2.839;eye.far=3.19;eye.updateProjectionMatrix();
       }
       eye.lookAt(center);eye.updateMatrixWorld();
    """,
    )
    first = code.index("const title=")
    last = code.index("const heading=", first)
    return (
        (code[:first] + "const title=" + json.dumps(LABELS) + "[clip];" + code[last:])
        .replace("左手    /    握弓", "左手  /  局部剖視")
        .replace("右手    /    控弦", "右手  /  局部剖視")
    )


def main():
    OUT.mkdir(exist_ok=True)
    studies = [cuts, shield, archery]
    if "--blade" in sys.argv:
        studies = studies[:2]
    pieces = []
    for study in studies:
        root = (
            OUT if study != archery else OUT.with_name("motion460")
        ) / study.OUT.name
        root.mkdir(exist_ok=True)
        trial = (study.OUT / "trial.json").read_bytes()
        (root / "trial.json").write_bytes(trial)
        for row in json.loads(trial):
            k = row["clip"]
            dest = root / "views" / (k + ".json")
            if not dest.is_file():
                capture(
                    k,
                    root=root,
                    stage=study.STAGE,
                    manifest=study.META,
                    transform=detail,
                )
            receipt = json.loads(dest.read_bytes())
            before = json.loads((study.OUT / "views" / (k + ".json")).read_bytes())
            n = receipt["n"]
            require(
                receipt["cols"] == list(range(n))
                and len(receipt["frames"]) == n == before["n"],
                "frame count",
            )
            for x, y in zip(receipt["frames"], before["frames"]):
                require(
                    all(
                        np.allclose(x["joints"][key], y["joints"][key], atol=1e-6)
                        for key in y["joints"]
                    ),
                    "joint playback",
                )
            pieces.append((dest.with_suffix(".jpg"), n))
            with Image.open(pieces[-1][0]) as sheet:
                idx = before["cols"][4]
                x = idx % 6 * 1280
                y = idx // 6 * 720
                sheet.crop((x, y, x + 1280, y + 720)).save(
                    OUT / (k + ".jpg"), quality=93
                )
    target = "blade" if "--blade" in sys.argv else "combat"
    encode(OUT / ("amemori-" + target + ".mp4"), pieces)


if __name__ == "__main__":
    main()
