"""Additional 30 Hz hand-mounted playback check across attach and release."""

import numpy as np
import json
from motion540_verify import (
    OUT,
    SRC,
    read,
    h,
    THROW,
    CATCH,
    interp,
    fk,
    examine,
    require,
)


def run():
    _, doc, arr = read(SRC)
    core = json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
    result = {}
    for clip, n, start, end in [(THROW, 24, 9, 12), (CATCH, 18, 4, 7)]:
        seq = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        window = interp(seq, core, start, end)
        m, _ = fk(doc, arr, window)
        fixed = m["RightHand"] @ seq["mount"]
        held = (window["time"] <= 10 / 30) if n == 24 else (window["time"] >= 6 / 30)
        window["origin"][held] = fixed[held, :3, 3]
        window["rotation"][held] = fixed[held, :3, :3]
        result[clip] = examine(doc, arr, clip, window, "Right", False, True)
    (OUT / "comparison_mount.json").write_text(
        json.dumps(result, indent=2), encoding="utf8"
    )
    require(not any(result.values()), "Mounted comparison")


if __name__ == "__main__":
    run()
