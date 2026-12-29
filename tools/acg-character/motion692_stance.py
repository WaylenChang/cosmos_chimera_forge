"""Repeat from the same 428 controls with space for right ankle flexion during the load."""

from unittest.mock import patch
import sys
import motion692_body as b
import motion692_verify as v

OUT = b.OUT.parent / "stance/body"
PLAN = {i: list(r) for i, r in b.PLAN.items()}
PLAN[8][8:10] = [0.789, 0.005]
PLAN[10][8:10] = [0.786, 0.010]


def mount(script):
    with patch.object(b, "OUT", OUT):
        return b.mount(script)


def run(task):
    with patch.multiple(b, OUT=OUT, PLAN=PLAN), patch.multiple(v, OUT=OUT, PLAN=PLAN):
        if task == "build":
            b.main()
        else:
            v.verify(task)


if __name__ == "__main__":
    run(sys.argv[1])
