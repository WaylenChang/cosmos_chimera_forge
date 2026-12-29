"""Original 428 aimed hold, independent of the initial shoulder profile."""

import sys
import json
from motion430_stage import ENTRY as ENTRY
import motion745_stage as mount
import motion762_stage as prev
from motion763_prop import make
from motion752_body import SPECS

OUT = prev.OUT.with_name("motion764")
STAGE = prev.STAGE.with_name("motion764")
META = STAGE / "764.json"
PORT = 19576
URL = f"http://127.0.0.1:{PORT}"
TITLE = "764 · 雨森 428 武器動作"
SOURCES = {
    k: (763, OUT.parent / f"motion763/body/{k}_{s[0] * 4 - 3}.npz")
    for k, s in SPECS.items()
    if s[2] in ("marksman", "sniper")
}
CAMERAS = {k: 609 for k in SOURCES}
if __name__ == "__main__":
    module = sys.modules[__name__]
    if "--preview" in sys.argv:
        mount.preview(module, SOURCES)
    else:
        mount.build(
            module,
            prev,
            prev.TITLE,
            TITLE,
            SOURCES,
            {609: {style: make(style)[0] for style in ("marksman", "sniper")}},
        )
        rows = json.loads((OUT / "trial.json").read_bytes())
        for r in rows:
            k = r["clip"]
            r.update(
                camera=609,
                event=SPECS[k][1],
                addition=True,
                muzzle=make(r["held"])[1].tolist(),
            )
        (OUT / "trial.json").write_text(json.dumps(rows, indent=2))
