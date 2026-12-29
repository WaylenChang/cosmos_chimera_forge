"""Queue a dressed comparison only after the earlier browser job has released its tab."""

import os
from pathlib import Path
from functools import partial
import sys
import time
import watch407
from motion432_stage import STAGE, OUT, META, base, require
from motion430_batch import review, page, read

if __name__ == "__main__":
    if "AMEMORI_JOB" in os.environ:
        review(
            base.OUT / os.environ["PREVIOUS432"],
            root=OUT,
            studio=STAGE,
            metadata=META,
            prior="430",
        )
    else:
        test = sys.argv[1] == "test"
        require(test or sys.argv[1] == "run", "mode")
        if not test:
            src = base.OUT / sys.argv[2]
            require(
                src.parent == base.OUT
                and read(src, "pids")["script"] == "motion430_batch.py",
                "source",
            )
            require(not (src / "alarm.txt").exists(), "inspect 430 worker")
            os.environ["PREVIOUS432"] = src.name
        job = OUT / (
            "drill" + str(time.time_ns())
            if test
            else "capture" + (sys.argv[3] if len(sys.argv) > 3 else "")
        )
        job.mkdir()
        watch407.page = partial(
            page,
            label="432",
            total=93,
            subtitle="上臂、五指與旋性",
            intro="含上臂軸向校正和新版空拳。",
            index="../../motion429/index.html",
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
