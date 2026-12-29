"""One monitored serial suite per room. A missed gate is a result, a stopped job alerts."""

import os, sys, subprocess, json
from pathlib import Path
import motion794_review as monitor
from motion812_stage import TAG, OUT, verify, read, write

HERE = Path(__file__).parent.resolve()
monitor.OUT, monitor.LOG, monitor.__file__ = OUT, OUT / "review.log", __file__


def worker():
    monitor.log("Verifying", TAG)
    verify()
    tasks = json.loads(os.environ["TASK812"])
    results = []
    for task in tasks:
        env = dict(os.environ)
        args = ["node", str(HERE / "motion812_check.cjs"), TAG]
        if task == "switch":
            env["SHOTS812"] = "move"
        elif task != "walk":
            args.append(task)
        monitor.log("Starting", task)
        before = set(OUT.glob("check-*"))
        subprocess.run(args, check=True, timeout=220, env=env)
        (new,) = set(OUT.glob("check-*")) - before
        assert read(new / "errors.json") == []
        rec = (
            read(new / "summary.json")
            if task != "switch"
            else dict(selections=len(read(new / "switches.json")))
        )
        results.append(dict(task=task, receipt=new.name, **rec))
        write(OUT / "review.json", results)
        monitor.log("Recorded", task, new.name, rec)
    monitor.log("Complete", len(results), "runs")


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        os.environ["TASK812"] = json.dumps(
            sys.argv[1:]
            or [
                "walk",
                "重錘起步與煞停",
                "大劍起跳與蹲起",
                "雙持閃避與衝刺",
                "步槍轉位",
                "格擋中線",
                "switch",
            ]
        )
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
