"""Focused physics receipts against the matched deferred 412 player, then render checks."""
import json
import os
import time

import numpy as np
from PIL import Image

from focus412 import PRIORITY, run as focus
from measure328 import read, run
from measure332 import native_pair
from stage414 import ROOM, PORT, check, release
import stage412
import stage414
from focus411 import catalog
from watch407 import publish

CONTROL = ("focus412_1798191539481237500", "focus412_1798192057349059100")


def verify_receipt(folder, stage):
    manifest = stage.inputs()[0]["inputs"]
    release.require(read(folder, "served") == {
        "studio.js": manifest["studio.js"],
        "amemori_sumiha-astra_fit.glb": manifest["amemori_sumiha.glb"],
    }, "Served input drift")


def audit(folder, control, names):
    verify_receipt(folder, stage414)
    verify_receipt(control, stage412)
    for key in ("catalog", "mount"):
        release.require(read(folder, key) == read(control, key), key + " changed")
    reports = []
    for name, old, new in zip(names, read(control, "result"), read(folder, "result"), strict=True):
        release.require(old["name"] == new["name"] == name and
                        old["id"] == new["id"] and old["duration"] == new["duration"], "Action drift")
        diff = []
        for i, (a, b) in enumerate(zip(old["rows"], new["rows"], strict=True)):
            release.require(set(a) == set(b), "Missing physical evidence")
            for key in a:
                if key == "fit412":
                    x, y = a[key], b[key]
                    for k in x:
                        if k != "earlyMs412" and x[k] != y[k]:
                            diff.append([i, key, k])
                    release.require(y["trial"] == y["used"] + y["veto"] and y["used"] <= y["accepted412"]
                                    and y["veto"] <= y["retry412"], "Invalid preview accounting")
                    release.require(not y["stalled"] and y["sent"] == y["done"] + y["local"],
                                    "Incomplete waist job")
                elif key != "fitMs" and a[key] != b[key]:
                    diff.append([i, key])
        total = lambda k: sum(r["fit412"][k] for r in new["rows"])
        release.require(total("done") > 0 and total("write") > 0, "Inactive concurrent path")
        index = next(i for i, (_, n, _) in enumerate(catalog) if n == name)
        file = f"{index}.jpg"
        left, right = [np.array(Image.open(p / file).convert("RGB"), dtype=np.int16) for p in (control, folder)]
        delta = np.abs(left-right)
        reports.append(dict(action=name, steps=len(new["rows"]), differences=diff, retries=total("retry412"),
                            waist=total("done"), local=total("local"), tried=total("trial"),
                            accepted=total("used"), vetoed=total("veto"),
                            jpegPixels=int(np.any(delta, axis=2).sum()), jpegMax=int(delta.max())))
    (folder / "versus412.json").write_text(json.dumps(reports, indent=2))
    print(folder, reports, flush=True)
    return reports


def history(room, toggle):
    def probe(code, program, out):
        plan = "['climb_move',12],['run',6],['walk',3]"
        # Keep continuous fixed ticks past the wrap. The trace path forces
        # synchronous waist integration on both sides of a lane transition.
        alt = program.replace(plan, "['climb_move',35]")
        if toggle:
            alt = alt.replace("now=start+1000*i/fps;",
                              "window.trace318=(i===28||i===29)?{}:null;now=start+1000*i/fps;")
            alt = alt.replace("return {strip:", "return {transfer:window.transfer413,strip:")
        release.require(alt != program and json.dumps(program) in code, "History probe drift")
        return code.replace(json.dumps(program), json.dumps(alt))
    return run(True, True, room, True, probe)


def main():
    rows = []
    receipt = os.environ.get("TIMING414")
    if receipt:
        release.require(receipt.startswith("timing") and receipt[6:].isdigit(), "Invalid timing name")
        data = read(ROOM, receipt)
        release.require([r["version"] for r in data["trials"]] == [412,414,414,412], "Timing order")
        rows.extend(data["trials"])
        rows.append(f"攀爬 · 平均 FPS {data['means']['412']:.3f} → {data['means']['414']:.3f} · {data['relative']:+.2%}")
    start = time.monotonic()
    publish("414 · 驗證兩個房間的模型與播放器", rows)
    stage412.check(live=True)
    check(live=True)
    failures = []
    for j, names in enumerate([PRIORITY[:1], PRIORITY[1:]]):
        publish("414 · 逐步量測 " + "、".join(names), rows)
        result = focus(names, room=ROOM, port=PORT, transfer=True)
        data = audit(ROOM/result["folder"], stage412.ROOM/CONTROL[j], names)
        for a in data:
            rows.append(f"{a['action']} · {a['steps']} 步，與 412 不同的量測欄位 {len(a['differences'])}，"
                        f"提前求解採用 {a['accepted']}，作廢 {a['vetoed']}，施壓重算 {a['retries']}，"
                        f"獨立 JPEG 差異 {a['jpegPixels']} 像素")
            if a["differences"]:
                failures.append(a["action"])
        rows.append(f"{result['folder']} · {result['elapsed']:.1f} s")
    from watch407 import write
    from pathlib import Path
    write(Path(os.environ["AMEMORI_JOB"]), "active.txt", "")
    publish("414 · 原生畫面與姿勢，攀爬、跑步及走路", rows)
    before = set(ROOM.glob("match*"))
    a, b = native_pair(ROOM)
    (native,) = set(ROOM.glob("match*"))-before
    release.require(a["draw"] == b["draw"] and a["raw"] == b["raw"], "Native draw drift")
    rows.append(f"24 組原生畫面及繪製資料相同 · {native.name}")
    publish("414 · 比較 412 與 414 連續跨循環及腰部執行緒切換", rows)
    control, test = history(stage412.ROOM, False), history(ROOM, True)
    x, y = read(control, "result"), read(test, "result")
    release.require(read(control, "mount") == read(test, "mount"), "History mount drift")
    verify_receipt(control, stage412)
    verify_receipt(test, stage414)
    release.require(y["transfer"]["restored"] >= 2 and y["transfer"]["done"] >= 30, "Missing lane transition")
    release.require(len(x["snapshots"]) == 36 and x["snapshots"] == y["snapshots"], "Wrap history mismatch")
    rows.append(f"跨循環 36 組姿勢與幾何相同 · {control.name} / {test.name}")
    release.require(not failures, f"Physics differences: {failures}")
    rows.append(f"用時 {time.monotonic()-start:.1f} s")
    publish("414 · 比對結束，維持 326", rows, done=True)


if __name__ == "__main__":
    main()
