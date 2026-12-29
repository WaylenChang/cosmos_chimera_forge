"""Refresh the local dashboard while the named independent contact sweep runs."""

import sys
import time
import json
import traceback
import psutil
from motion651_dashboard import build
from motion668_review import ART
from watch407 import alarm, write

OUT = ART / "motion676"


def monitor(pid):
    proc = psutil.Process(pid)
    if not any(a.endswith("motion676_candidate.py") for a in proc.cmdline()):
        raise ValueError("Unexpected process")
    prev = -1
    tick = time.monotonic()
    while True:
        alive = proc.is_running()
        files = list(OUT.glob("chr_*.json"))
        done = sum(1 for p in files if p.stat().st_size > 0)
        try:
            if done != prev or not alive:
                build()
                tick = time.monotonic()
                prev = done
                print(time.ctime(), done, flush=True)
        except json.JSONDecodeError:
            if not alive:
                raise
            time.sleep(1)
            continue
        if not alive and done != 94:
            raise RuntimeError(f"Worker stopped after {done} of 94.")
        if time.monotonic() - tick > 225:
            raise RuntimeError("No new contact reports for 225 seconds.")
        write(
            OUT,
            "monitor.json",
            json.dumps(
                dict(
                    worker=pid,
                    updated=time.ctime(),
                    reports=done,
                    state="running" if alive else "complete",
                )
            ),
        )
        if not alive:
            break
        time.sleep(12)


if __name__ == "__main__":
    if sys.argv[1] == "--test":
        probe = OUT / "monitor-test"
        probe.mkdir(exist_ok=True)
        alarm(probe, "Failure notification diagnostic", test=True)
        print((probe / "alarm.txt").read_text())
    else:
        try:
            monitor(int(sys.argv[1]))
        except BaseException:
            why = traceback.format_exc()
            write(OUT, "monitor.json", json.dumps(dict(state="interrupted", error=why)))
            alarm(OUT, why)
            raise
