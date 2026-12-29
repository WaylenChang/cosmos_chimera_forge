"""One serial 419 review, with the shared progress and failure watchdog."""

import os
from pathlib import Path
import sys
import time

import audit419 as audit
import check419
from watch407 import guard, publish
from measure328 import read


def worker():
    job = Path(os.environ["AMEMORI_JOB"])
    stage = audit.stage
    pin = stage.check()["inputs"]["studio.js"]
    rows = []

    def record(folder):
        assert (
            read(folder, "served")["studio.js"]
            == pin
            == stage.release.digest(audit.ROOM / "studio.js")
        )
        with (job / "receipts.txt").open("a") as f:
            print(folder.name, file=f)

    for task in os.environ["PLAN419"].split(","):
        publish(task, rows)
        if task == "pair":
            a = stage.base.ROOM / "match1798218484046611100"
            b = check419.capture(audit.ROOM)
            check419.compare(a, b)
            record(b)
            rows.append("65 個姿勢的骨架、動作與時間一致，兩層裙片接縫已確認。")
        elif task == "remount":
            record(check419.remount())
            rows.append("裝備、上衣與裙子切換完成。")
        elif task.startswith("live-"):
            folder = audit.live(task[5:])
            record(folder)
            t = read(folder, "timing415")
            rows.append(
                dict(
                    version=task[5:],
                    count=t["frames"],
                    fps=t["fps"],
                    hz=t["hz"],
                    p95=t["p95"],
                    debt=t["end"] - t["start"],
                    passed=t["passed"],
                    folder=folder.name,
                )
            )
        else:
            names = {
                "priority": audit.PRIORITY,
                "walk": ["chr_walk"],
                "control": ["chr_climb_move", "chr_mine_pick", "chr_pet_s"],
            }[task]
            folder = audit.audit(names)
            record(folder)
            for name, item in read(folder, "summary419").items():
                rows.append(
                    f"{name}　{item['poses']} 個姿勢　袖臂 {item['arm']}　裙腿 {item['leg']}　袖長誤差 {item['sleeveLength']:.2f} mm"
                )
    stage.check()
    publish("量測完成，請分別確認效能與布料結果", rows, done=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--watch"]:
        root = audit.ROOM.parent / ("review419_" + str(time.time_ns()))
        root.mkdir()
        os.environ["PLAN419"] = ",".join(
            sys.argv[2:]
            or [
                "priority",
                "pair",
                "remount",
                "live-getup",
                "live-atk_axe_1h_dash",
                "walk",
                "control",
            ]
        )
        print(root, flush=True)
        guard(root, "perf419.py")
    else:
        worker()
