"""Collate accepted artifacts and verify the event grid, mount and skin receipts."""

import json
import shutil
from hashlib import sha256
from unittest.mock import patch
from PIL import Image
from motion742_body import OUT, BASE, body, prop
import motion610_events as events


def run():
    root = OUT.parent
    result = {}
    sheet = Image.new("RGB", (7 * 185, 5 * 185))
    out = root / "body"
    out.mkdir(exist_ok=True)
    ordered = [body.BURST, body.DASH, body.FRONT, body.SWEEP, body.GROUND]
    for row, k in enumerate(ordered):
        src = root / ("F" if k == body.GROUND else "E")
        report = json.loads((src / "skin.json").read_bytes())[k]
        arms = json.loads((src / "angles.json").read_bytes())[k]
        n = report["samples"]
        assert not report["tool_crossings"] and not report["limb_crossings"], (
            k,
            report,
        )
        assert (
            arms["step_max"] < 10 and max(arms[b][4] for b in ["Right", "Left"]) < 0.001
        )
        assert (
            sha256((src / "body" / f"{k}_{n}.npz").read_bytes()).hexdigest()
            == report["sha256"]
        )
        for p in (src / "body").glob(k + "_*.npz"):
            shutil.copyfile(p, out / p.name)
        result[k] = dict(source=src.name, skin=report, arms=arms)
        im = Image.open(src / "hands.jpg")
        j = 0 if k == body.GROUND else row
        sheet.paste(im.crop((0, 185 * j, 7 * 185, 185 * (j + 1))), (0, 185 * row))
        sheet.save(root / "verified.jpg", quality=94)
        (root / "verified.json").write_text(json.dumps(result, indent=1))
        with patch.multiple(events, OUT=out, prop=prop, CLIPS=list(result)):
            events.inspect(BASE / "motion610/landmarks.json")


if __name__ == "__main__":
    run()
