"""Serial diagnostics in the existing CDP session, supervised by watch407."""

import os
import sys
import time
import json
from pathlib import Path
import audit416
import compare426
import trace423
import stage426 as stage
import probe416
import time415
import check419
from watch407 import guard, publish
from measure328 import read


def run():
    job = Path(os.environ["AMEMORI_JOB"])
    publish("核對模型與播放器", [])
    pin = stage.check()["inputs"]["studio.js"]
    trace423.stage = check419.stage = stage
    rows = []

    def receipt(folder):
        assert (
            read(folder, "served")["studio.js"]
            == pin
            == stage.release.digest(stage.ROOM / "studio.js")
        )
        with (job / "receipts.txt").open("a") as f:
            print(folder.name, file=f)

    def live(name, folder=None):
        publish("1× 即時 " + name, rows)
        if folder is None:
            folder = time415.measure(stage.ROOM, name, 20000, 96, insets=True)
        else:
            time415.summary(folder, name, insets=True)
        receipt(folder)
        m = read(folder, "timing415")
        assert m["clip"] == "chr_" + name
        rows.append(
            f"{name}　最慢 {m['worst']:.1f} ms　積欠峰值 {1000 * m['peak']:.0f} ms"
        )
        rows.append(
            dict(
                version=name,
                count=m["frames"],
                fps=m["fps"],
                hz=m["hz"],
                p95=m["p95"],
                debt=m["end"] - m["start"],
                passed=m["passed"],
                folder=folder.name,
            )
        )

    def contact(names, folder=None):
        publish("接觸檢查 " + str(names), rows)
        if folder is None:
            folder = probe416.evaluate({"chr_" + n: None for n in names}, stage, False)
        receipt(folder)
        clips = read(folder, "result")
        assert {c["name"] for c in clips} == {"chr_" + n for n in names}
        refs = {}
        for k in [
            "control416_1798250129899590900",
            "control416_1798250346332953800",
            "control416_1798250379260931200",
        ]:
            assert read(stage.base.ROOM / k, "served")["studio.js"] == stage.PIN
            for key in ("mount", "catalog"):
                assert read(stage.base.ROOM / k, key) == read(folder, key)
            refs.update({c["name"]: c for c in read(stage.base.ROOM / k, "result")})
        result = audit416.paths(clips, folder, refs)
        for clip in clips:
            m = result[clip["name"]]
            m["meanAbsAreaPct"] = sum(
                abs(q["areaPct"]) for r in clip["rows"] for q in r["walls"]
            ) / (4 * len(clip["rows"]))
            changes = []
            for j, (old, new) in enumerate(
                zip(refs[clip["name"]]["rows"], clip["rows"], strict=True)
            ):
                for i, (u, v) in enumerate(
                    zip(old["walls"], new["walls"], strict=True)
                ):
                    diff = sum(v[k] - u[k] for k in ("opposed", "reversed"))
                    if diff > 0:
                        changes.append((diff, j, i))
            m["wallIncreases"] = sorted(changes, reverse=True)
            m["widthMaxMm"] = max(q[1] for row in clip["rows"] for q in row["strain"])
            m["widthMinMm"] = min(q[0] for row in clip["rows"] for q in row["strain"])
        for p in folder.glob("vs415-*.json"):
            p.replace(p.with_name(p.name.replace("vs415-", "vs425-")))
        (folder / "summary426.json").write_text(json.dumps(result, indent=2))
        for name, m in result.items():
            rows.append(
                f"{name}　{m['poses']} 姿勢　袖臂 {m['arm']}　裙腿 {m['leg']}　袖面警示 {m['wall']}　袖長誤差 {m['sleeveLength']:.1f} mm　橫向伸長 {m['widthMaxMm']:.1f} mm　新增接觸組合 {m['newlyAffected']}"
            )

    def trace(plan, reference):
        publish("逐步回放 " + str(plan), rows)
        folder = trace423.capture(stage, plan)
        receipt(folder)
        ref = stage.base.ROOM / reference
        assert read(ref, "served")["studio.js"] == stage.PIN
        assert read(ref, "mount") == read(folder, "mount")
        load_changes = []
        for a, b in zip(
            read(ref, "result")["snapshots"],
            read(folder, "result")["snapshots"],
            strict=True,
        ):
            for key in ("clip", "j", "clock", "phase", "bones", "calls"):
                assert a[key] == b[key], (key, a["clip"], a["j"])
            assert [p[0] for p in a["panels"]] == [p[0] for p in b["panels"]]
            if a["loads"] != b["loads"]:
                load_changes.append((a["clip"], a["j"]))
        (folder / "load_changes.json").write_text(json.dumps(load_changes))
        for name, m in trace423.report(folder).items():
            rows.append(
                f"{name}　袖尖形變 {m['tip'][1]:.2f} mm/步　袖根距離 {max(m['gapMaxMm']):.5f} mm　反折 {m['reverse']}"
            )

    trace([("walk", 34), ("run", 34)], "match1798250111223672100")
    compare426.build(stage.ROOM / (job / "receipts.txt").read_text().splitlines()[0])
    contact(("run", "walk"))
    trace(
        [("getup", 33), ("atk_axe_1h_dash", 30), ("climb_move", 34)],
        "match1798250323018376400",
    )
    contact(("climb_move",))
    contact(("getup", "atk_axe_1h_dash"))
    publish("裝備重掛", rows)
    receipt(check419.remount())
    live("walk")
    live("run")
    live("climb_move")
    live("getup")
    live("atk_axe_1h_dash")
    stage.check()
    if any(isinstance(r, dict) and not r["passed"] for r in rows):
        publish("量測完成，部分動作即時效能未達標", rows, done=True)
        return
    publish("量測完成，碰撞與畫面另行驗收", rows, done=True)


if __name__ == "__main__":
    if "--watch" in sys.argv:
        job = stage.ROOM.parent / ("review426_" + str(time.time_ns()))
        job.mkdir()
        print(job, flush=True)
        guard(job, "perf426.py")
    else:
        run()
