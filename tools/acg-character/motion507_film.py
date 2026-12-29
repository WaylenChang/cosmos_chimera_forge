"""Review mounted pick and anvil work, preserving actual contacts."""

from functools import partial
import json
from PIL import Image
import numpy as np
import motion496_stage as last
import motion501_stage as forge
from motion429_preview import capture
from motion429_rig import require
from motion446_film import transform, encode

OUT = last.OUT.with_name("motion507")


def film(js, stage, lo, hi):
    code = transform(js, view=stage.camera)
    label = json.dumps(stage.LABELS)
    heading = "['雨森    /    '+title,'側面   /   第 '+j+' 幀','左手','右手'][row]"
    if stage == last:
        code = (
            code.replace(
                "[1.6,.65,3],[3,.16,0],[1,.15,2],[-1,.12,2.4]",
                "[1.6,.55,3],[3,.16,.23],[1.3,1.35,1.8],[-2,.58,.96]",
            )
            .replace("center.z+=.22;", "center.z+=.34;")
            .replace("side?.17:1.49", "side?.165:row?1.6:1.46")
        )
    else:
        code = code.replace(
            "[-1.2,.7,3],[3,.5,.85],[1.1,.95,2],[-1,.58,2.4]",
            "[-1.6,1.4,3],[-3,.45,.48],[2,.24,1.21],[-1.6,.95,.75]",
        ).replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side)center.z+=.23;",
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
        .replace("[0,462,920,920]", "[0,450,908,908]")
        .replace("side?360:458", "side?372:row?454:446")
    )


def main():
    OUT.mkdir(exist_ok=True)
    pieces = []
    for stage in [last, forge]:
        for k in stage.LABELS:
            if k.endswith("_b"):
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
                    i = 16 if stage == last else 18
                    x = i % 6 * 1280
                    y = i // 6 * 720
                    sheet.crop((x, y, x + 1280, y + 720)).save(
                        OUT / (k + str(lo) + ".jpg"), quality=95
                    )
                pieces.append((dest.with_suffix(".jpg"), hi - lo))
    encode(OUT / "amemori-workshop.mp4", pieces)


if __name__ == "__main__":
    main()
