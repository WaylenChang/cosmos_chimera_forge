"""Play the three target-corrected trials with their measured weapon tracks."""

import sys
import motion716_stage as prev

OUT = prev.OUT.with_name("motion723")
STAGE = prev.STAGE.with_name("motion723")
META = STAGE / "723.json"
PORT = 19535
URL = f"http://127.0.0.1:{PORT}"


def sources():
    return {
        k: (
            n,
            OUT.parent / ("motion721" if n == 495 else "motion722") / "body" / p.name,
        )
        for k, (n, p) in prev.sources().items()
        if n == 631 or (n == 495 and k.startswith("chr_atk_"))
    }


if __name__ == "__main__":
    if "--preview" in sys.argv:
        prev.preview(sys.modules[__name__])
    else:
        prev.build(prev, sys.modules[__name__])
