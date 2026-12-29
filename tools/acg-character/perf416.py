"""Run one bounded, current-pose verification queue on the shared test browser."""

import os
from pathlib import Path
import sys
import time

import audit416 as checks
from audit416 import ROOM, read, stage
from watch407 import guard, publish


def run():
    job = Path(os.environ["AMEMORI_JOB"])
    stage.check(live=True)
    pin = stage.release.digest(ROOM / "studio.js")
    rows = []

    def record(path):
        assert (
            read(path, "served")["studio.js"]
            == pin
            == stage.release.digest(ROOM / "studio.js")
        )
        with (job / "receipts.txt").open("a") as receipts:
            print(path.name, file=receipts)

    def geometry(names):
        result = checks.audit(names)
        record(result)
        for name, item in read(result, "summary416").items():
            rows.append(
                f"{name}　{item['poses']} 個姿勢　袖臂 {item['arm']}　裙腿 {item['leg']}　{result.name}"
            )

    recovery = os.environ.get("CONTINUE_416")
    if recovery:
        prior, more = recovery.split(",")
        old = ROOM.parent / prior
        for name in (old / "receipts.txt").read_text().splitlines():
            record(ROOM / name)
        rows.extend(read(old, "progress")["rows"])
        extra = ROOM / more
        record(extra)
        for name, item in read(extra, "summary416").items():
            rows.append(
                f"{name} {item['poses']} poses / sleeve {item['arm']} / thigh {item['leg']}"
            )
        plan = [
            (416, "pet_s"),
            (415, "climb_move"),
            (416, "climb_move"),
            (416, "run"),
            (415, "run"),
            (416, "idle"),
        ]
    else:
        publish("Flexion and recovery", rows)
        geometry(checks.PRIORITY[:1])
        publish("Matched controls and remounts", rows)
        record(checks.paired())
        rows.append("25 matching skeletons, clips and visible lists. Remounts passed.")
        plan = [(416, name) for name in ["climb_move", "run", "idle", "pet_s"]]
    for version, name in plan:
        publish(f"1x {version} {name}", rows)
        room = ROOM if version == 416 else stage.source.ROOM
        folder = checks.measure(room, name)
        if version == 416:
            record(folder)
        else:
            assert read(folder, "served")["studio.js"] == stage.PIN
            with (job / "baseline.txt").open("a") as log:
                print(folder.name, file=log)
        r = read(folder, "timing415")
        rows.append(
            dict(
                version=str(version) + " " + name,
                count=r["frames"],
                fps=r["fps"],
                hz=r["hz"],
                p95=r["p95"],
                debt=r["end"] - r["start"],
                passed=r["passed"],
                folder=folder.name,
            )
        )
    publish("起身、攀爬、採礦與衝刺　逐幀檢查", rows)
    if not recovery:
        geometry(checks.PRIORITY[1:])
    stage.check(live=True)
    publish("量測完成，請分別查看即時效能與布料結果", rows, done=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--watch"]:
        if len(sys.argv) == 4:
            os.environ["CONTINUE_416"] = ",".join(sys.argv[2:])
        else:
            assert len(sys.argv) == 2
            os.environ.pop("CONTINUE_416", None)
        job = ROOM.parent / ("review416_" + str(time.time_ns()))
        job.mkdir()
        print(job, flush=True)
        guard(job, "perf416.py")
    else:
        run()
