"""Render the combined 594 rehearsal in the original room with synchronized grip views."""

import json
import re
from PIL import Image
import numpy as np
import motion594_stage as room
import motion587_stage as swing
import motion585_stage as raised
import motion582_stage as ground
import motion579_stage as guard
import motion572_stage as staff
from motion520_film import film
from motion429_rig import require
from motion429_preview import capture
from motion446_film import encode

OUT = room.OUT.with_name("motion599")


def main():
    OUT.mkdir(exist_ok=True)
    groups = {
        "guard": [
            (guard, guard.BLOCK, 11),
            (guard, guard.HIT, 2),
            (guard, guard.LOW, 13),
            (guard, guard.BREAK, 17),
            (swing, swing.KEY, 12),
        ],
        "field": [
            (raised, raised.POLE, 12),
            (raised, raised.AXE, 16),
            (staff, staff.LINE, 14),
            (staff, staff.CONE, 14),
            (staff, staff.ARC, 18),
            (room, room.KEY, 28),
            (ground, ground.TRAP, 22),
        ],
    }
    for name, items in groups.items():
        pieces = []
        for stage, key, i in items:
            ref = json.loads((stage.OUT / "views" / (key + ".json")).read_bytes())
            n = ref["n"]
            path = OUT / stage.OUT.name
            path.mkdir(exist_ok=True)
            (path / "trial.json").write_bytes((stage.OUT / "trial.json").read_bytes())
            dest = path / "views" / (key + ".json")

            def detail(js):
                s = film(js, stage, 0, n)
                if stage == swing:
                    s = s.replace("[-1.7,-.64,-1]", "[2.91,.66,.48]")
                if stage == guard:
                    s = s.replace("[-1.7,-.64,-1]", "[-1,-.64,2.4]")
                if stage == room:
                    s = s.replace("[3,.25,.26]", "[3,.14,-.43]")
                scale = {
                    room: 2.22,
                    guard: 1.75,
                    staff: 1.74,
                    ground: 1.63,
                    raised: 1.85,
                    swing: 1.74,
                }[stage]
                s, count = re.subn(r"side\?\.\d+:1\.\d+", f"side?.232:{scale}", s)
                require(count == 1, "view scale")
                if stage == room:
                    s = s.replace(
                        "center.y+=.18;eye.position.y+=.18",
                        "center.y+=.29;eye.position.y+=.29",
                    )
                if stage in (raised, staff, swing):
                    s = s.replace(
                        "eye.lookAt(center);",
                        "if(!side){center.y+=.12;eye.position.y+=.12}eye.lookAt(center);",
                    )
                return s.replace(
                    "return {clip,frames",
                    "return {clip,frames,gloves:v.leather517.size",
                )

            if not dest.exists():
                capture(
                    key,
                    root=path,
                    stage=room.STAGE,
                    manifest=room.META,
                    transform=detail,
                )
            data = json.loads(dest.read_bytes())
            require(
                data["cols"] == list(range(n)) and data["gloves"] == 12, "dense capture"
            )
            for a, b in zip(data["frames"], ref["frames"], strict=True):
                for field in ["joints", "objects"]:
                    require(
                        a[field].keys() == b[field].keys()
                        and all(
                            np.max(np.abs(np.array(a[field][k]) - v)) < 1e-6
                            for k, v in b[field].items()
                        ),
                        key + " " + field,
                    )
                if stage == room:
                    require(a["cloth"] == b["cloth"], "cloth parity")
            with Image.open(dest.with_suffix(".jpg")) as sheet:
                x = i % 6 * 1280
                y = i // 6 * 720
                sheet.crop((x, y, x + 1280, y + 720)).save(
                    OUT / (key + ".jpg"), quality=95
                )
            pieces.append((dest.with_suffix(".jpg"), n))
        encode(OUT / ("amemori-594-" + name + ".mp4"), pieces)


if __name__ == "__main__":
    main()
