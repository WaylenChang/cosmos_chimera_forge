"""Run and validate the complete 418 catalog with an independent worker and watchdog."""

from pathlib import Path
import csv
import json
import os
import sys
import threading
import time

import audit418
import compare417
import stage418
from watch407 import guard, publish


def report(folder):
    before = compare417.ARCHIVE / compare417.CONTROL
    compare417.ROOM = stage418.ROOM
    compare417.ENTRY = stage418.URL + stage418.release.ENTRY
    compare417.PROXIES = set()
    compare417.check(folder)
    assert (before / "mount.json").exists()
    result = json.loads((folder / "trace.json").read_bytes())
    full = json.loads((folder / "comparison.json").read_bytes())
    assert full["summary"]["clips"] == 159 and full["summary"]["ticks"] == 5723
    assert full["summary"]["gear"] == 88
    values = []
    for name, c in result["clips"].items():
        if not c["gear"] and "skin" not in c:
            continue
        assert len(c["skin"]) == c["n"]
        for j, row in enumerate(c["skin"]):
            for obj, side, groups in row:
                for digit, (gap, inside, count) in groups.items():
                    values.append((name, j, obj, side, digit, gap, inside, count))
    with (folder / "hands.csv").open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(
            [
                [
                    "動作",
                    "步",
                    "模型",
                    "側",
                    "部位",
                    "到握柄面最小餘量 mm",
                    "柄內點",
                    "取樣點",
                ],
                *values,
            ]
        )
    path = folder / "actions.csv"
    with path.open(encoding="utf-8-sig") as f:
        table = list(csv.reader(f))
    table[0][6] = "418 自動"
    table[0].extend(
        [
            "全身圖",
            "格次",
            "握姿圖與格次",
            "五指最小餘量 mm",
            "五指最大間距 mm",
            "柄內皮膚點數",
        ]
    )
    for i, r in enumerate(table[1:]):
        item = result["clips"][r[0]]
        v = [x for x in values if x[0] == r[0]]
        digits = [x[5] for x in v if x[4] != "Hand"]
        r.extend(
            [
                f"sheet{i // 30}.jpg",
                i % 30 + 1,
                " / ".join(
                    f"grip{j // 20}.jpg #{j % 20 + 1}" for j in item.get("details", [])
                ),
                min(digits, default=""),
                max(digits, default=""),
                sum(x[6] for x in v) if v else "",
            ]
        )
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(table)
    fingers = [x for x in values if x[4] != "Hand"]
    full["grip"] = {
        "digitSamples": len(fingers),
        "worstGap": max(fingers, key=lambda x: x[5]),
        "minGap": min(fingers, key=lambda x: x[5]),
        "inside": sum(x[6] for x in values),
        "handSamples": len(values) // 6,
        "closeups": result["details"],
    }
    (folder / "review418.json").write_text(json.dumps(full, indent=2))
    return full


def work():
    job = Path(os.environ["AMEMORI_JOB"])
    publish("核對 416 底稿與 418 裝備", [])
    pin = stage418.check()["inputs"]["studio.js"]
    script = audit418.run
    finished = threading.Event()

    def live(folder):
        log = folder / "progress.log"
        prev = ""
        while not finished.wait(2):
            if not log.exists():
                continue
            lines = log.read_text().splitlines()
            if not lines or lines[-1] == prev:
                continue
            prev = lines[-1]
            publish("逐步檢查動作與握姿", lines[-8:])

    def run(candidate, parity, room, strip, edit):
        def launch(code, probe, folder):
            (job / "capture.txt").write_text(folder.name)
            threading.Thread(target=live, args=(folder,), daemon=True).start()
            return edit(code, probe, folder)

        return script(candidate, parity, room, strip, launch)

    audit418.run = run
    try:
        folder = audit418.scan([])
    finally:
        finished.set()
    publish("驗證每個動作的步數、裝備與手部紀錄", [folder.name])
    full = report(folder)
    import index418

    index418.build(folder)
    assert full["player"]["studio.js"] == pin == stage418.check()["inputs"]["studio.js"]
    publish(
        "159 個動作量測完成",
        [folder.name, str(full["summary"]), str(full["grip"])],
        done=True,
    )


if __name__ == "__main__":
    if "--watch" in sys.argv:
        job = stage418.ROOM.parent / ("review418_" + str(time.time_ns()))
        job.mkdir()
        print(job, flush=True)
        guard(job, "review418.py")
    elif len(sys.argv) > 1:
        print(report(stage418.ROOM / sys.argv[1]))
    else:
        work()
