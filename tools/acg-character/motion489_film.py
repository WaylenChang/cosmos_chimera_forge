"""Render daily interactions in fixed-step order, with a dedicated handoff window."""

from functools import partial
import json
from PIL import Image
import numpy as np
import motion484_stage as last
import motion476_stage as garden
from motion429_preview import capture
from motion429_rig import require
from motion446_film import transform, encode

OUT = last.OUT.with_name("motion489")


def film(js, stage, lo, hi):
    code = transform(js, view=stage.camera)
    first = code.index("const title=")
    last = code.index("     cols.push(j);", first)
    label = json.dumps(stage.LABELS)
    heading = "['雨森    /    '+title,'側面   /   第 '+j+' 幀','左手','右手'][row]"
    if stage is last:
        code = (
            code.replace(
                "[1.8,-.95,1.7],[-.8,.15,2]",
                "clip.endsWith('2h')?[1.8,-.95,1.7]:[1.25,2.5,1],[-.8,.28,2]",
            )
            .replace("[1.5,.9,3],[3,.55,-.25]", "[1.8,.5,3],[-3,.43,.4]")
            .replace("side?.183:1.27", "side?.191:1.38")
        )
    if stage is garden:
        code = code.replace("[2,.55,2],[-2,.45,1.5]", "[2,.32,.3],[-2,.2,.46]")
    code = (
        code[:first]
        + "const title="
        + label
        + "[clip],heading="
        + heading
        + ";ctx.fillText(heading,X+12,Y+24);}\n"
        + code[last:]
    )
    return (
        code.replace(
            "Array.from({length:n},(_,i)=>i)",
            f"Array.from({{length:{hi - lo}}},(_,i)=>i+{lo})",
        )
        .replace("Math.ceil(n/6)", f"Math.ceil({hi - lo}/6)")
        .replace("(j%6)", "(cols.length%6)")
        .replace("Math.floor(j/6)", "Math.floor(cols.length/6)")
        .replace("[0,462,920,920]", "[0,450,908,908]")
        .replace("side?360:458", "side?372:row?454:446")
        .replace("side?.236:1.34", "side?.236:1.47")
        .replace("[-2.3,.3,1.7],[3,.21,0]", "[-2.3,.3,2.3],[3,.21,0]")
        .replace("side?.175:1.31", "side?.165:1.24")
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side)center.z+=.14;",
        )
    )


def main():
    OUT.mkdir(exist_ok=True)
    pieces = []
    for stage in [last, garden]:
        for k in stage.LABELS:
            if k.endswith("_b"):
                continue
            ref = json.loads((stage.OUT / "views" / (k + ".json")).read_bytes())
            n = ref["n"]
            sections = [(0, n)]
            if stage is last:
                sections = [(i, min(n, i + 75)) for i in range(0, n, 75)]
            if stage is garden:
                sections = [(0, n)]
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
                        stage=stage.STAGE,
                        manifest=stage.META,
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
                    i = (hi - lo) // 2
                    x = i % 6 * 1280
                    y = i // 6 * 720
                    sheet.crop((x, y, x + 1280, y + 720)).save(
                        OUT / (k + str(lo) + ".jpg"), quality=95
                    )
                pieces.append((dest.with_suffix(".jpg"), hi - lo))
    encode(OUT / "amemori-expansion.mp4", pieces)


if __name__ == "__main__":
    main()
