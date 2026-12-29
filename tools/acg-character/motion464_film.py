"""Review all four rod actions, including hand support, line release and lift."""

import json
from PIL import Image
import numpy as np
from motion429_preview import capture
from motion429_rig import require
import motion458_stage as fishing
from motion446_film import transform, encode

OUT = fishing.OUT.with_name("motion464")


def detail(js):
    code = transform(js, view=fishing.detail)
    first = code.index("const title=")
    last = code.index("const heading=", first)
    return (
        (
            code[:first]
            + "const title="
            + json.dumps(fishing.LABELS)
            + "[clip];"
            + code[last:]
        )
        .replace("左手    /    握弓", "左手    /    輔助")
        .replace("右手    /    控弦", "右手    /    持竿")
        .replace("[0,462,920,920]", "[808,0,808,1046]")
        .replace("[0,0,0,360]", "[0,0,422,422]")
        .replace(
            "side?360:458,H=side?356:720", "side?234:row?804:472,H=side?298:row?720:418"
        )
        .replace("side?.176:row===1?2.84:1.6", "side?.19:row===1?2.54:1.14")
        .replace("center.z+=1.02;center.y+=.12", "center.z+=1.04;center.y+=.5")
        .replace("[-1,.34,3]", "[-1.5,.34,3]")
    )


def main():
    OUT.mkdir(exist_ok=True)
    studies = [fishing]
    pieces = []
    for study in studies:
        root = OUT / study.OUT.name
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
                require(
                    x["visible"] == y["visible"]
                    and np.allclose(x["line"], y["line"], atol=1e-6)
                    and all(
                        np.allclose(x["gear"][key], y["gear"][key], atol=1e-6)
                        for key in y["gear"]
                    ),
                    "fishing playback",
                )
            pieces.append((dest.with_suffix(".jpg"), n))
            with Image.open(pieces[-1][0]) as sheet:
                idx = before["cols"][4]
                x = idx % 6 * 1280
                y = idx // 6 * 720
                sheet.crop((x, y, x + 1280, y + 720)).save(
                    OUT / (k + ".jpg"), quality=93
                )
    target = "fishing"
    encode(OUT / ("amemori-" + target + ".mp4"), pieces)


if __name__ == "__main__":
    main()
