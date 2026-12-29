"""Queue a dressed comparison only after the earlier browser job has released its tab."""

import os
from pathlib import Path
from functools import partial
import sys
import time
import watch407
from motion445_stage import STAGE, OUT, META, HANDS, require, bare
from motion430_batch import review, page, read

if __name__ == "__main__":
    if "AMEMORI_JOB" in os.environ:
        review(
            HANDS / os.environ["PREVIOUS445"],
            root=OUT,
            studio=STAGE,
            metadata=META,
            prior="432",
            transform=bare,
        )
    else:
        test = sys.argv[1] == "test"
        require(test or sys.argv[1] == "run", "mode")
        if not test:
            src = HANDS / sys.argv[2]
            require(
                src.parent == HANDS
                and read(src, "pids")["script"] == "motion432_batch.py",
                "source",
            )
            require(not (src / "alarm.txt").exists(), "inspect 432 worker")
            os.environ["PREVIOUS445"] = src.name
        job = OUT / (
            "drill" + str(time.time_ns())
            if test
            else "capture" + (sys.argv[3] if len(sys.argv) > 3 else "")
        )
        job.mkdir()
        watch407.page = partial(
            page,
            label="445",
            total=93,
            subtitle="空手避碰與手腕",
            intro="讓手指避開身體，手腕跟隨前臂。",
            index="../../motion438/index.html",
        )
        watch407.guard(job, Path(__file__).name, test)
        if test:
            require(
                all(
                    "exited (7)" in (job / name).read_text(encoding="utf8")
                    for name in ["status.html", "alarm.txt"]
                ),
                "guard drill",
            )
            print("Verified failure drill")
