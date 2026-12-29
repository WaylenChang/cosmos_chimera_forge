"""Check upgraded hammer and inherited sword under identical room conditions."""

from functools import partial
import sys
import json
from PIL import Image
import numpy as np
import motion510_stage as last
import motion499_stage as swords
from motion429_preview import capture
from motion429_rig import require
from motion446_film import transform, encode

WIDE = "--wide" in sys.argv
OUT = last.OUT.with_name("motion515" if WIDE else "motion513")


def film(js, stage, lo, hi):
    code = transform(js, view=stage.camera)
    label = json.dumps(stage.LABELS)
    heading = "['雨森    /    '+title,'側面   /   第 '+j+' 幀','左手','右手'][row]"
    code = (
        code.replace(
            "[1.6,.7,3],[-3,.25,.48],[1.1,.65,2],[-1,.3,2.4]",
            "[1.38,.57,3],[-3,.27,.18],clip.endsWith('block')?[2.5,1,-1.8]:[2.4,1.15,.45],[-2.3,1.02,.32]",
        )
        .replace(
            "center.z+=.22;center.y+=.13",
            "center.z+=.28;center.y=clip.endsWith('block')?.91:1.11",
        )
        .replace("side?.16:1.68", "side?.285:(clip.endsWith('block')?1.41:1.93)")
    )
    if not WIDE:
        code = code.replace(
            "side?.285:(clip.endsWith('block')?1.41:1.93)",
            "side?.205:(clip.endsWith('block')?1.15:1.56)",
        ).replace(
            "center.y=clip.endsWith('block')?.91:1.11",
            "center.y=clip.endsWith('block')?.92:1.08",
        )
    code = (
        code.replace("[0,462,920,920]", "[0,642,0,642]")
        .replace("[0,0,0,360]", "[0,0,488,488]")
        .replace("side?360:458,H=side?356:720", "638,H=side?232:486")
    )
    code = code.replace(
        "const sw=canvas.height*W/H;",
        "const sw=Math.min(canvas.width,canvas.height*W/H),sh=sw*H/W;",
    ).replace("/2,0,sw,canvas.height,X,Y,W,H", "/2,(canvas.height-sh)*.5,sw,sh,X,Y,W,H")
    require("W=638" in code and "sw,sh" in code, "layout")
    code = code.replace(
        "ctx.fillStyle='#14283d';ctx.fillRect(X,Y,W,34);",
        "ctx.fillStyle='#14283d';ctx.fillRect(X,Y,side?82:W,34);",
    )
    first = code.index("const title=")
    end = code.index("     cols.push(j);", first)
    code = (
        code[:first]
        + "const title="
        + label
        + "[clip],heading="
        + heading
        + ";ctx.fillText(heading,X+12,Y+24);}\n"
        + code[end:]
    )
    return (
        code.replace(
            "Array.from({length:n},(_,i)=>i)",
            f"Array.from({{length:{hi - lo}}},(_,i)=>i+{lo})",
        )
        .replace("Math.ceil(n/6)", f"Math.ceil({hi - lo}/6)")
        .replace("(j%6)", "(cols.length%6)")
        .replace("Math.floor(j/6)", "Math.floor(cols.length/6)")
    )


def main():
    OUT.mkdir(exist_ok=True)
    pieces = []
    for stage in [last, swords]:
        for k in stage.LABELS:
            if stage == swords and k == last.HAMMER:
                continue
            ref = json.loads((stage.OUT / "views" / (k + ".json")).read_bytes())
            n = ref["n"]
            sections = [(0, n)]
            if stage is last:
                sections = [(i, min(n, i + 75)) for i in range(0, n, 75)]

            for lo, hi in sections:
                path = OUT / (stage.OUT.name + "_" + str(lo))
                path.mkdir(exist_ok=True)
                (path / "trial.json").write_bytes(
                    (stage.OUT / "trial.json").read_bytes()
                )
                dest = path / "views" / (k + ".json")
                if not dest.exists():
                    capture(
                        k,
                        root=path,
                        stage=last.STAGE,
                        manifest=last.META,
                        transform=partial(film, stage=stage, lo=lo, hi=hi),
                    )
                data = json.loads(dest.read_bytes())
                require(
                    data["cols"] == list(range(lo, hi)) and len(data["frames"]) == n,
                    "capture",
                )
                for a, b in zip(data["frames"], ref["frames"], strict=True):
                    for field in ("joints", "objects", "other"):
                        for key, v in b.get(field, {}).items():
                            require(
                                np.allclose(a[field][key], v, atol=1e-6), "replay drift"
                            )
                    if b["line"] is not None:
                        require(
                            a["visible"] == b["visible"]
                            and np.allclose(a["line"], b["line"], atol=1e-6),
                            "flow drift",
                        )
                with Image.open(dest.with_suffix(".jpg")) as sheet:
                    i = (
                        12
                        if k.endswith("block")
                        else 8
                        if k == last.HAMMER
                        else stage.EVENT[k][0]
                    )
                    x = i % 6 * 1280
                    y = i // 6 * 720
                    sheet.crop((x, y, x + 1280, y + 720)).save(
                        OUT / (k + str(lo) + ".jpg"), quality=95
                    )
                pieces.append((dest.with_suffix(".jpg"), hi - lo))
    encode(OUT / "amemori-heavy-510.mp4", pieces)


if __name__ == "__main__":
    main()
