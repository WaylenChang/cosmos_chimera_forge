"""Compare the current-pose branch with 405 in mirrored order, in one browser."""

import json
import statistics

from focus412 import run as focus, PRIORITY, validate_fit
from measure328 import read, run
from measure332 import native_pair
from perf407 import preflight, score
from pixels328 import compare
from stage412 import ROOM, check, release
from watch407 import publish


def counters(code, probe, out):
    old = "const metrics=()=>({"
    release.require(probe.count(old) == 1, "Timing probe changed")
    return code.replace(old, old + "stage412:{...window.fitStats412},")


def measure(room, cameras):
    folder = run(True, False, room, True, counters if room == ROOM else None)
    marks = read(folder, "result")["marks"]
    if room == ROOM:
        for a, b in zip(marks, marks[1:]):
            validate_fit({k: x - a["stage412"][k] for k, x in b["stage412"].items()})
            release.require(
                b["waist"]["sharedRows412"] > a["waist"]["sharedRows412"], "No paired waist rows"
            )
    rate = score(folder, cameras)
    n = rate["count"]
    for field in ("waist350", "earlyFit412", "sleeveJoin", "skirt", "rays", "render"):
        rate[field] = (marks[-1].get(field, 0) - marks[0].get(field, 0)) / n
    for group, field in [
        ("worker", "join"),
        ("worker", "work"),
        ("stage412", "retry412"),
        ("stage412", "accepted412"),
        ("waist", "sharedRows412"),
    ]:
        rate[field] = (
            marks[-1].get(group, {}).get(field, 0) - marks[0].get(group, {}).get(field, 0)
        ) / n
    print(json.dumps(rate), flush=True)
    return rate


def history():
    before = set(ROOM.glob("match*"))
    a, b = native_pair(ROOM)
    (native,) = set(ROOM.glob("match*")) - before
    release.require(a["draw"] == b["draw"] and a["raw"] == b["raw"], "Draw inputs or pixel hash changed")
    release.require(b["waist"]["sharedRows412"] > 0, "No current frame sharing")
    test = run(True, True, ROOM, True)
    ref = release.DEST / "match1798160484936589300"
    compare(ref, test)
    report_mount = read(test, "mount")
    release.require(report_mount == read(ref, "mount"), "Independent mount mismatch")
    return native.name, test.name


def main():
    rows = []
    publish("412 · 核對模型及播放器", rows)
    check()
    control = preflight(405)
    release.verify(live=True)
    publish("412 · 原生畫面及獨立歷史比對", rows)
    native, independent = history()
    rows.append(f"24 組原生畫面及繪製資料相同 · {native} · 另比對獨立軌跡 {independent}")
    cameras = {}
    order = (control, ROOM, ROOM, control)
    for i, room in enumerate(order, 1):
        publish(f"412 · 1× 攀爬第 {i}/4 輪 · {room.name}", rows)
        rows.append(measure(room, cameras))
    means = {
        v: statistics.mean(r["fps"] for r in rows if isinstance(r, dict) and r["version"] == v)
        for v in (405, 412)
    }
    rows.append(
        f"405 平均 {means[405]:.4f} FPS · 412 平均 {means[412]:.4f} FPS · "
        f"差異 {means[412] / means[405] - 1:+.2%}"
    )
    publish("412 · 起身、攀爬、採礦及對照動作逐步檢查", rows)
    result = focus(PRIORITY[1:])
    for record in result["actions"]:
        rows.append(
            f"{record['name']} · {record['count']} 步 · 相交新增 {record['added']}，"
            f"解除 {record['removed']} · 新增方向警示位置 {record['newFlags']} · "
            f"壓力重算 {record['fit']['retry412']}"
        )
    rows.append(f"{result['folder']} · {result['elapsed']:.1f} s")
    publish("412 · 量測結束，維持 326", rows, done=True)


if __name__ == "__main__":
    main()
