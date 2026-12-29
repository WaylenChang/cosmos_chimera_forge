"""Exercise the original 428 skin and common 603 rig checks in an isolated directory."""

from unittest.mock import patch
import sys
from motion692_body import CLIP, OUT, PLAN
import motion603_verify as v
import motion603_clearance as c
import motion603_feet as f


def verify(which):
    if which == "hands":
        for module in [c, f]:
            with patch.multiple(module, OUT=OUT, KEY={CLIP: PLAN}, CLIPS=[CLIP]):
                module.run()
    elif which in ("full", "views"):
        with patch.multiple(v, OUT=OUT, KEY={CLIP: PLAN}, CLIPS=[CLIP]):
            data = v.setup(CLIP)
            if which == "full":
                v.audit(CLIP, *data)
            else:
                v.views(CLIP, *data)
    else:
        raise ValueError(which)


if __name__ == "__main__":
    verify(sys.argv[1])
