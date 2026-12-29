"""Serialized room checks with a separate desktop watchdog for unattended use."""

import os
from pathlib import Path
import sys
import time
import audit421 as audit
import check419
import walk421
from watch407 import guard, publish
from measure328 import read


def worker():
    stage = audit.stage
    pin = stage.check()["inputs"]["studio.js"]
    job = Path(os.environ["AMEMORI_JOB"])
    rows = []
    if prior := os.environ.get("AMEMORI_AFTER"):
        previous = job.parent / prior
        assert previous.parent == job.parent and previous.is_dir()
        deadline = time.monotonic() + 1200
        while True:
            if (previous / "alarm.txt").exists() or time.monotonic() > deadline:
                raise RuntimeError(f"Inspect the prior browser worker in {previous}")
            state = read(previous, "progress")
            if state["done"]:
                break
            publish(f"等候共用瀏覽器 · {prior} · {state['stage']}", rows)
            time.sleep(10)
    for task in os.environ["PLAN421"].split(","):
        publish(task, rows)
        if task == "trace-walk":
            folder = walk421.walk()
            values = read(folder, "walk")
            rows.append(f"走路 35 姿勢 · 袖尖最小下垂 {values['drop'][0]:.1f} mm · 末端反折 {values['reverse']} 次")
        elif task == "remount":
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
            for name, data in read(folder, "summary421").items():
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
    if any(isinstance(row, dict) and not row["passed"] for row in rows):
        publish("即時播放未達標，請檢查量測明細", rows)
        raise RuntimeError("Live 30 Hz gate failed. See progress.json")
    publish("量測完成，請分別確認效能與布料結果", rows, done=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--watch"]:
        root = audit.ROOM.parent / (f"review{audit.stage.VERSION}_" + str(time.time_ns()))
        root.mkdir()
        os.environ["PLAN421"] = ",".join(
            sys.argv[2:]
            or [
                "trace-walk",
                "live-walk",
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
        guard(root, "perf421.py")
    else:
        worker()
