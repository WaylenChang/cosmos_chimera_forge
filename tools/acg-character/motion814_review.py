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
from motion814_probe import run, parity
from motion814_stage import TAG, HOME, OUT, read, write, verify, src as parent

LABEL = os.environ.get("BATCH814", "timing")
DEST = OUT / LABEL
monitor.OUT, monitor.LOG, monitor.__file__ = DEST, DEST / "review.log", __file__


def load(done, rows):
    psutil.cpu_percent()
    while not done.wait(0.5):
        rows.append([round(time.time(), 3), psutil.cpu_percent()])


def worker():
    monitor.log("Verifying", TAG)
    verify()
    tasks = json.loads(os.environ["TASK814"])
    if any(x.startswith("base/") for x in tasks):
        parent.verify()
    results = []
    for name in tasks:
        target = "813b" if name.startswith("base/") else TAG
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
        if task == "parity":
            parity(folder)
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
        if task in ("audit:alert", "audit:joins"):
            from motion814_results import motion

            write(DEST / "joins.json", motion(folder))
        if "cold" in entry:
            from motion814_results import summary

            total = summary(DEST)
            monitor.log(
                "Ordered intervals",
                total["intervals"],
                "Long gaps",
                total["late"],
                "Continuous sequences",
                total["continuous"],
                "/",
                len(total["tests"]),
            )
    verify()
    monitor.log("Complete", len(results), "runs")


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        if not sys.argv[1:]:
            raise ValueError("Supply tests")
        DEST.mkdir(exist_ok=False)
        os.environ["TASK814"] = json.dumps(sys.argv[1:])
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
