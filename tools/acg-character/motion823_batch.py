"""One persistent diagnostic worker, a progress watchdog and a desktop warning."""

import os
import sys
import subprocess
import json
import time
from pathlib import Path
from motion823_stage import TAG, OUT, HERE, verify, read
import motion794_review as watchdog
import motion822_mounted as mounted
from motion823_presets import finish
from unittest.mock import patch


def preset(path):
    with patch.object(mounted, "OUT", OUT):
        return mounted.preset(path)


FIRST = int(os.getenv("FIRST822", 0))
END = int(os.getenv("END822", 91))
assert 0 <= FIRST < END <= 91
batch = OUT / ("combos" if FIRST == 0 and END == 91 else f"combos-{FIRST}-{END}")
watchdog.OUT = batch
watchdog.LOG = batch / "progress.log"
watchdog.__file__ = str(Path(__file__).resolve())


def worker():
    watchdog.log("Checking live room", TAG)
    verify()
    records = []
    start = time.monotonic()

    def publish(state):
        seconds = time.monotonic() - start
        row = dict(
            stage=TAG,
            state=state,
            first=FIRST,
            completed=len(records),
            expected=END - FIRST,
            handoffs=sum(len(r["checks"]) for r in records),
            flagged=sum(r["flags"] for r in records),
            elapsedSeconds=round(seconds),
            estimatedRemainingSeconds=round(
                seconds * (END - FIRST - len(records)) / len(records)
            )
            if records
            else None,
            latest=records[-1]["title"] if records else None,
            details="results.json",
        )
        for name, data in (("results", records), ("status", row)):
            tmp = batch / (name + ".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), "utf8")
            tmp.replace(batch / (name + ".json"))

    publish("running")
    env = dict(os.environ, ALL822="1")
    env.pop("MENU822", None)
    try:
        with subprocess.Popen(
            ["node", "motion823_views.cjs", TAG],
            cwd=HERE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env=env,
            text=True,
            encoding="utf8",
        ) as child:
            watchdog.log("Browser probe PID", child.pid)
            receipt = None
            for line in child.stdout:
                msg = line.strip()
                watchdog.log(msg)
                if msg.startswith("RECEIPT "):
                    receipt = Path(msg[8:]).resolve()
                    assert receipt.parent.parent == OUT
                    row = preset(receipt)
                    assert row["index"] == FIRST + len(records)
                    records.append(row)
                    publish("running")
                    watchdog.log(
                        "Completed",
                        len(records),
                        "/",
                        END - FIRST,
                        row["title"],
                        "review",
                        row["flags"],
                        "/",
                        len(row["checks"]),
                    )
            assert child.wait() == 0 and len(records) == END - FIRST
            assert receipt and not read(receipt.parent / "errors.json")
        if FIRST == 0 and END == 91:
            watchdog.log("Checking all worker counters and pairing 415 windows")
            finish(records)
        publish("complete")
        watchdog.log("All presets recorded. Check flags separately.")
    except BaseException:
        publish("failed")
        raise


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        batch.mkdir(exist_ok=False)
        try:
            watchdog.watch()
        except BaseException:
            status = batch / "status.json"
            if status.exists():
                data = read(status)
                data["state"] = "interrupted or failed"
                status.write_text(
                    json.dumps(data, ensure_ascii=False, indent=1), "utf8"
                )
            watchdog.alert()
            raise
