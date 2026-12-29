"""Compare the same nine skin pairs at every 432 and explicitly bare 445 step."""

import html
import os
import sys
from pathlib import Path
import time
import json
import watch407

ART = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = ART / "motion453"


def page(folder, worker, info, failure="", complete=False):
    rows = info["rows"]
    meta = "" if complete or failure else '<meta http-equiv="refresh" content="12">'
    body = "".join(
        f"""<tr><td><a href="../pairs/{r["clip"]}.json">{r["clip"]}</a><td>{r["frames"]}<td>{r["old"]}<td>{r["new"]}<td>{r["added"]}<td>{r["increased"]}<td><a href="../../motion445/views/{r["clip"]}.jpg">穿衣</a>"""
        for r in reversed(rows)
    )
    watch407.write(
        folder,
        "status.html",
        f"""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">{meta}<title>雨森 · 雙手與前臂接觸</title>
<style>body{{margin:3vw auto;width:min(960px,94%);font:16px/1.6 system-ui;color:#182c44;background:#eff4f7}}a{{color:#07635c}}table{{background:white;border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:.55em;border-bottom:1px solid #dee6ec}}progress{{width:100%}}</style>
雨森 453　／　<a href="../../motion438/index.html">動作總表</a>　／　<a href="../../motion445/capture/status.html">445 穿衣</a>　／　<a href="worker.log">工作紀錄</a>
<h2>{html.escape(failure or info["stage"])}</h2><progress max="93" value="{len(rows)}"></progress>
<p>432 自動配件與 445 空手的逐幀比較，左、右前臂含手對頭頸、軀幹及兩腿，加雙臂互查，共九組。各欄以「幀 × 部位組」計數。新增指原先為零。增加指原已交穿、相交三角對數提高。只測重建基礎蒙皮，未含手套、修形或衣物，不能替代目視。</p>
<p>監看 {os.getpid()}　工作 {worker}　{time.strftime("%H:%M:%S")}</p><table><tr><th>動作<th>幀數<th>432<th>445<th>新增<th>增加<th>檢視{body}</table></html>""",
    )


def run():
    watch407.publish("核對播放器和模型", [])
    from motion445_skin import read, STAGE, MODEL, analyze, skin_mesh
    from motion429_rig import require
    from motion430_stage import release

    _, d, a = read(STAGE / MODEL)
    parts = skin_mesh(d, a)
    # FK only needs the inverse bind matrices after extracting the fitted mesh.
    bind_id = d["skins"][0]["inverseBindMatrices"]
    bind = {bind_id: a(bind_id).copy()}
    del _
    a = bind.__getitem__
    target = ART / "motion445"
    old = ART / "motion432"
    queue = json.loads((target / "trial.json").read_bytes())
    require(
        queue == json.loads((old / "trial.json").read_bytes()) and len(queue) == 93,
        "scope",
    )
    stages = {"445": STAGE, "432": STAGE.with_name("motion432")}
    inputs = {
        k: json.loads((p / (k + ".json")).read_bytes())["inputs"]
        for k, p in stages.items()
    }
    records = []
    pairs = OUT / "pairs"
    pairs.mkdir(exist_ok=True)
    for trial in queue:
        name = trial["clip"]
        paths = {
            rev: ART / ("motion" + rev) / "views" / (name + ".json") for rev in stages
        }
        for _ in range(200):
            if paths["445"].exists():
                break
            require(not (target / "capture/alarm.txt").exists(), "445 stopped")
            watch407.publish("等待 445 · " + name, records)
            time.sleep(12)
        data = {}
        for rev, path in paths.items():
            r = json.loads(path.read_bytes())
            meta = inputs[rev]
            served = json.loads(
                (stages[rev] / r["folder"] / "served.json").read_bytes()
            )
            require(
                served
                == {
                    "studio.js": meta["studio.js"],
                    "amemori_sumiha-astra_fit.glb": meta[MODEL],
                }
                and r["clip"] == r["entry"] == name
                and (rev == "432" or r.get("bare")),
                "wrong branch",
            )
            require(
                r["n"] == len(r["frames"])
                and all(
                    abs(x["time"] - i / 30) < 1e-5 for i, x in enumerate(r["frames"])
                ),
                "clock",
            )
            watch407.publish(f"{len(records)} / 93 · {name} · {rev}", records)
            cache = pairs / (rev + "_" + name + ".json")
            receipt = release.digest(path)
            if not cache.exists():
                result = analyze(d, a, parts, path)
                watch407.write(
                    pairs, cache.name, json.dumps(dict(source=receipt, result=result))
                )
            saved = json.loads(cache.read_bytes())
            require(saved["source"] == receipt, "input changed")
            data[rev] = saved["result"]
        before, after = data["432"], data["445"]
        require(
            before["frames"] == after["frames"]
            and len(before["crossings"]) == len(after["crossings"]) == 9,
            "pair scope",
        )

        def entries(item):
            return {
                (k, t): count
                for k, v in item["crossings"].items()
                for t, count in v.items()
            }

        p, q = entries(before), entries(after)
        row = dict(
            clip=name,
            frames=before["frames"],
            old=len(p),
            new=len(q),
            added=len(q.keys() - p.keys()),
            increased=sum(q[k] > p[k] for k in q.keys() & p.keys()),
        )
        records.append(row)
        watch407.write(
            pairs,
            name + ".json",
            json.dumps(dict(summary=row, branches=data), indent=1),
        )
    watch407.publish("93 / 93 · 已量測，待目視比對", records, True)


if __name__ == "__main__":
    if "AMEMORI_JOB" in os.environ:
        run()
    else:
        if sys.argv[1] not in ("test", "run"):
            raise ValueError("mode")
        test = sys.argv[1] == "test"
        job = OUT / (
            "drill" + str(time.time_ns()) if test else "resume" + str(time.time_ns())
        )
        job.mkdir(parents=True)
        watch407.page = page
        watch407.guard(job, Path(__file__).name, test)
        if test:
            if not all(
                "exited (7)" in (job / p).read_text(encoding="utf8")
                for p in ["status.html", "alarm.txt"]
            ):
                raise ValueError("drill")
            print("Verified failure drill")
