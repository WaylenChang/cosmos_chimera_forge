"""Chain the complete field audit and native pressure probe to a supervised run."""

import os
from pathlib import Path
import sys
import time

import psutil

from audit412 import audit
import deep412
import mine412
import paired412
from measure328 import read
from stage412 import ROOM, release
from watch407 import guard, publish


def follow(folder):
    pids = read(folder, "pids")
    release.require(pids["script"] == "perf412.py", "Unexpected worker")
    try:
        process = psutil.Process(pids["worker"])
        release.require(any(s.endswith("perf412.py") for s in process.cmdline()), "PID changed")
    except psutil.NoSuchProcess:
        process = None
    start = time.monotonic()
    while process:
        current = read(folder, "progress")
        publish(current["stage"], current["rows"])
        try:
            status = process.wait(timeout=20)
        except psutil.TimeoutExpired:
            release.require(
                not (folder / "alarm.txt").exists() and time.monotonic() - start < 900,
                "Prior queue alarm or timeout. Check for surviving Node probes.",
            )
        else:
            release.require(status in (None, 0), "Prior run failed")
            break
    info = read(folder, "progress")
    release.require(info["done"] and not (folder / "alarm.txt").exists(), "Incomplete 412 queue")
    for proc in psutil.process_iter(["name", "ppid"]):
        if proc.info["name"] == "node.exe" and proc.info["ppid"] == pids["worker"]:
            raise RuntimeError("Predecessor left a browser probe")
    rows = info["rows"].copy()
    publish("412 · 比對 326 完整逐步欄位", rows)
    # The archived direct probe and live player differ at the mining shoulder.
    # Preserve the archive discrepancy and explicitly check the matching live route.
    publish("412 · 原版 326 採礦，使用相同播放路徑", rows)
    mine = mine412.run(326)
    rows.append("採礦對照採用 326 即時路徑 · " + mine.name + " · 舊存檔差異保留")
    audit(complete=True, mining=mine)
    rows.append("逐步量測欄位相同。縮圖像素差異另外記錄。")
    publish("412 · 深蹲入口，兩個獨立房間逐步比對", rows)
    paired412.main()
    result = deep412.main()
    rows.append("深蹲入口原生畫面及繪製資料相同 · " + result["receipts"][1])
    publish("412 · 驗證完成，效能結論見表格", rows, done=True)


if __name__ == "__main__":
    if "AMEMORI_QUEUE412" in os.environ:
        follow(Path(os.environ["AMEMORI_QUEUE412"]))
    else:
        source = Path(sys.argv[1]).resolve()
        release.require(
            source.parent == ROOM.parent and source.name.startswith("review412_"), "Unknown queue"
        )
        dest = ROOM.parent / ("verify412_" + str(time.time_ns()))
        dest.mkdir()
        os.environ["AMEMORI_QUEUE412"] = str(source)
        print(dest, flush=True)
        guard(dest, "finish412.py")
