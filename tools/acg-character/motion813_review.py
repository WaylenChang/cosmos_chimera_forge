"""Serial, monitored browser comparisons. A rate failure stays in the record."""

from unittest.mock import patch
import json
import os
import sys
import threading
import time
import psutil
import motion794_review as monitor
import motion812_evidence as audit
from motion813_probe import run
from motion813_stage import TAG, HOME, OUT, read, write, verify, parent

LABEL = os.environ.get("BATCH813", "timing")
DEST = OUT / LABEL
monitor.OUT, monitor.LOG, monitor.__file__ = DEST, DEST / "review.log", __file__


def load(done, rows):
    psutil.cpu_percent()
    while not done.wait(0.5):
        rows.append([round(time.time(), 3), psutil.cpu_percent()])


def worker():
    monitor.log("Verifying", TAG)
    verify()
    tasks = json.loads(os.environ["TASK813"])
    if any(x.startswith("base/") for x in tasks):
        parent.verify()
    results = []
    for name in tasks:
        target = "812f" if name.startswith("base/") else TAG
        task = name.split("/")[-1]
        monitor.log("Starting", target, task)
        samples = []
        done = threading.Event()
        thread = threading.Thread(target=load, args=(done, samples), daemon=True)
        thread.start()
        try:
            folder = run(task, target)
        finally:
            done.set()
            thread.join()
        write(folder / "host.json", samples)
        entry = dict(tag=target, task=task, receipt=folder.name)
        if (folder / "summary.json").exists():
            entry.update(read(folder / "summary.json"))
            with patch.multiple(audit, HOME=HOME):
                entry["screen"] = audit.timing(target, entry)
            cpu = sorted(x[1] for x in samples)
            entry["cpu"] = dict(median=cpu[len(cpu) // 2], peak=cpu[-1])
            monitor.log(
                "Recorded",
                task,
                folder.name,
                "Cold",
                round(entry["cold"]["fps"], 5),
                "Worst",
                round(entry["cold"]["worst"], 3),
                "Late",
                entry["cold"]["late"],
                "Continuous",
                entry["continuous"],
                "Host",
                entry["cpu"],
            )
        else:
            monitor.log("Recorded", task, folder.name)
        results.append(entry)
        write(DEST / "review.json", results)
    monitor.log("Complete", len(results), "runs")


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        if not sys.argv[1:]:
            raise ValueError("Supply tests")
        DEST.mkdir(exist_ok=False)
        os.environ["TASK813"] = json.dumps(sys.argv[1:])
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
