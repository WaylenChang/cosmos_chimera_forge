"""Independent five-action extension to 754. The existing 213 motions stay byte-identical."""

import json
import sys
import numpy as np
import motion754_stage as prev
from motion745_stage import preview
from motion429_expand import append_glb
from motion430_stage import ENTRY as ENTRY, require, continuous
from motion457_stage import assemble
from motion744_stage import digest
from motion750_progress import publish

OUT = prev.OUT.with_name("motion755")
STAGE = prev.STAGE.with_name("motion755")
META = STAGE / "755.json"
PORT = 19567
URL = f"http://127.0.0.1:{PORT}"
TITLE = "755 · 五種槍械擴充"
ROCKET = "chr_atk_rocket_launcher_2h_line"
SOURCES = {
    k: (752, OUT.parent / f"motion752/body/{k}_{4 * s[0] - 3}.npz")
    for k, s in list(prev.SPECS.items())[8:]
}
SOURCES[ROCKET] = (747, OUT.parent / f"motion747/body/{ROCKET}_133.npz")
SOURCES[prev.small.REVOLVER] = (
    748,
    OUT.parent / f"motion748/body/{prev.small.REVOLVER}_93.npz",
)


def build():
    meta, raw, d, a, js = prev.setup(prev, sys.modules[__name__], prev.TITLE, TITLE)
    names = json.loads((OUT.parent / "motion429/rig.json").read_bytes())["core"]
    trial = []
    groups = {}
    clips = {}
    for k, (n, path) in SOURCES.items():
        q = dict(np.load(path))
        tag, style, geo, frame = prev.spec(k, n, q, path)
        groups.setdefault(tag, {})[k] = (style, geo, q)
        clips[k] = (
            q["time"].astype("<f4"),
            q["hip"].astype("<f4"),
            {b: continuous(q[b]).astype("<f4") for b in names},
        )
        trial.append(
            dict(
                clip=k,
                trial=True,
                source=digest(path),
                design=n,
                held=style,
                camera=tag,
                event=frame,
                addition=True,
            )
        )
    for tag, rows in groups.items():
        js = prev.update(js, tag, rows, True)
    require(len(names) == 53 and len(clips) == 5, "scope")
    glb = append_glb(
        d, raw, clips, expected_count=213, study="AGC 428 optional firearm motion"
    )
    assemble(prev, STAGE, OUT, META, PORT, meta, glb, js.encode(), list(clips))
    (OUT / "trial.json").write_text(json.dumps(trial, indent=2))
    publish()


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview(sys.modules[__name__], SOURCES)
    else:
        build()
