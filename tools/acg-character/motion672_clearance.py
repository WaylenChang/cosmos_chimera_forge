"""Independent recovery clearance branch. Original 672 payload stays reproducible."""

import sys
from unittest.mock import patch
from contextlib import ExitStack
import motion672_body as body
import motion672_audit as audit
import motion672_check as check
import motion672_verify as verify
import motion672_upper as upper

OUT = body.OUT / "clearance"
PLAN = {k: list(v) for k, v in body.PLAN.items()}
# Give the arm room on the way down. The brace, emission and initial recoil
# retain their authored poses. Offset is measured in metres in actor +X.
for key, offset, elbow in [
    (0, 0.015, 0.21),
    (21, 0.002, 0.03),
    (24, 0.023, 0.25),
    (28, 0.026, 0.27),
    (33, 0.015, 0.21),
]:
    PLAN[key][6] += offset
    PLAN[key][13] += elbow


def mount(script):
    with patch.object(body, "OUT", OUT):
        return body.mount(script)


def main(mode):
    OUT.mkdir(exist_ok=True)
    jobs = {
        "build": body.build,
        "upper": upper.main,
        "check": check.main,
        "verify": verify.main,
    }
    with ExitStack() as stack:
        stack.enter_context(patch.object(body, "PLAN", PLAN))
        for module in [body, audit, check, verify, upper]:
            stack.enter_context(patch.object(module, "OUT", OUT))
        jobs[mode]()


if __name__ == "__main__":
    main(sys.argv[1])
