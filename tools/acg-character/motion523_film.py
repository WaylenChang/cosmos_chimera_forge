"""Render a silent review reel with 522 gloves on the 518 playback catalog."""

import json
import numpy as np
from PIL import Image
import motion522_stage as room
import motion513_film as heavy
import motion520_film as field
from motion429_rig import require
from motion429_preview import capture
from motion446_film import encode

OUT = room.OUT.with_name("motion523")


def main():
    OUT.mkdir(exist_ok=True)
    heavy.WIDE = True
    for title, stages, renderer in [
        ("heavy", [heavy.last, heavy.swords], heavy),
        ("field", [field.spears, field.kitchen, field.last], field),
    ]:
        pieces = []
        for stage in stages:
            for k in stage.LABELS:
                if stage == heavy.swords and k == heavy.last.HAMMER:
                    continue
                ref = json.loads((stage.OUT / "views" / (k + ".json")).read_bytes())
                n = ref["n"]
                path = OUT / stage.OUT.name
                path.mkdir(exist_ok=True)
                (path / "trial.json").write_bytes(
                    (stage.OUT / "trial.json").read_bytes()
                )
                dest = path / "views" / (k + ".json")

                def detail(js):
                    code = renderer.film(js, stage, 0, n)
                    return code.replace(
                        "return {clip,frames",
                        "return {clip,frames,gloves:v.leather517.size",
                    )

                if not dest.exists():
                    capture(
                        k,
                        root=path,
                        stage=room.STAGE,
                        manifest=room.META,
                        transform=detail,
                    )
                data = json.loads(dest.read_bytes())
                require(
                    data["cols"] == list(range(n)) and data["gloves"] == 12, "capture"
                )
                for a, b in zip(data["frames"], ref["frames"], strict=True):
                    for part in ["joints", "objects"]:
                        require(
                            a[part].keys() == b[part].keys()
                            and all(
                                np.max(np.abs(np.array(a[part][name]) - v)) < 1e-6
                                for name, v in b[part].items()
                            ),
                            part + " drift",
                        )
                    require(a.get("foodVisible") == b.get("foodVisible"), "visibility")
                with Image.open(dest.with_suffix(".jpg")) as sheet:
                    i = {
                        heavy.last.HAMMER: 8,
                        heavy.last.SWEEP: 18,
                        field.last.KEY: 22,
                        field.kitchen.KEY: 15,
                    }.get(
                        k,
                        12
                        if k.endswith(("block", "front"))
                        and stage != heavy.swords
                        or k.endswith("block")
                        else 16
                        if k.endswith("sweep")
                        else 14,
                    )
                    x = i % 6 * 1280
                    y = i // 6 * 720
                    sheet.crop((x, y, x + 1280, y + 720)).save(
                        OUT / (k + ".jpg"), quality=95
                    )
                pieces.append((dest.with_suffix(".jpg"), n))
        encode(OUT / ("amemori-522-" + title + ".mp4"), pieces)


if __name__ == "__main__":
    main()
