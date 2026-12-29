"""Serialized room checks with a separate desktop watchdog for unattended use."""

import os
from pathlib import Path
import sys
import time
import audit420 as audit
import check419
from watch407 import guard, publish
from measure328 import read


def worker():
    stage = audit.stage
    pin = stage.check()["inputs"]["studio.js"]
    job = Path(os.environ["AMEMORI_JOB"])
    rows = []
    for task in os.environ["PLAN420"].split(","):
        publish(task, rows)
        if task == "remount":
            check419.stage = stage
            folder = check419.remount()
            rows.append("上衣、裙子與背包切換完成")
        elif task == "pair":
            folder = audit.pair()
            rows.append("兩段循環共 65 個姿勢，時間、骨架與接縫符合對照")
        elif task.startswith("live-"):
            folder = audit.live(task[5:])
            result = read(folder, "timing415")
            rows.append(
                dict(
                    version=task[5:],
                    count=result["frames"],
                    fps=result["fps"],
                    hz=result["hz"],
                    p95=result["p95"],
                    debt=result["end"] - result["start"],
                    passed=result["passed"],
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
            for name, data in read(folder, "summary420").items():
                rows.append(
                    f"{name}　{data['poses']} 個姿勢　袖臂 {data['arm']}　裙腿 {data['leg']}　袖長誤差 {data['sleeveLength']:.2f} mm"
                )
        assert (
            read(folder, "served")["studio.js"]
            == pin
            == stage.release.digest(stage.ROOM / "studio.js")
        )
        with (job / "receipts.txt").open("a") as f:
            print(folder.name, file=f)
    stage.check()
    publish("量測完成，請分別確認效能與布料結果", rows, done=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--watch"]:
        root = audit.ROOM.parent / ("review420_" + str(time.time_ns()))
        root.mkdir()
        os.environ["PLAN420"] = ",".join(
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
        guard(root, "perf420.py")
    else:
        worker()
