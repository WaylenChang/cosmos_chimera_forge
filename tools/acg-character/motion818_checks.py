"""Run bounded offline checks on the reopened room. Preserve each attempt."""

import os
import subprocess
import sys
from motion818_stage import STAGE, OUT, TAG, HOME
import motion794_review as monitor

HERE = os.path.dirname(os.path.abspath(__file__))
monitor.OUT = OUT / "checks"
monitor.LOG = monitor.OUT / "review.log"
monitor.__file__ = __file__


def worker():
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["PYTHONPATH"] = HERE
    checks = [
        ["motion818_audit.py"],
        ["motion818_audit.py", "--pose"],
        ["motion818_trail.py"],
        [str(HOME / "guards" / "check.py"), TAG],
        ["motion818_brace.py", str(STAGE), "--skin"],
        ["motion818_contact.py"],
    ]
    for cmd in checks:
        monitor.log("Start", *cmd)
        subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "-u", *cmd],
            cwd=HERE,
            check=True,
            timeout=240,
        )
        monitor.log("Passed", *cmd)
    monitor.log(
        "Completed",
        len(checks),
        "offline scripts. Review numerical results separately.",
    )


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        monitor.OUT.mkdir(exist_ok=False)
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
