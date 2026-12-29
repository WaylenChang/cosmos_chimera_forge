"""Re-run the 610 geometry tests with isolated 712 results and the same reference observations."""

import sys
from pathlib import Path
from motion712_melee import OUT, BASE
import motion610_events as events
import motion610_verify as verify
from motion429_rig import require


def run(case, names, mode):
    dst = OUT / case
    require(dst.parent == OUT and Path(case).name == case and dst.is_dir(), "trial")
    verify.OUT = events.OUT = dst / "body"
    evidence = BASE / "motion610/landmarks.json"
    # Event timing and video references remain authoritative in 610.
    if mode == "events":
        events.CLIPS = names
        events.inspect(evidence)
        return
    for name in names:
        require(name in verify.CLIPS, "case")
        (verify.views if mode == "views" else verify.audit)(name, *verify.setup(name))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[3:] or verify.CLIPS, sys.argv[2])
