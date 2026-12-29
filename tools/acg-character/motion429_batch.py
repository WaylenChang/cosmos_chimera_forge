"""Run the remaining 429 previews serially using the study's existing watchdog."""

import html
import json
import os
from pathlib import Path
import sys
import time

import watch407
from motion429_preview import capture, EXP, STAGE, MANIFEST, require, read


def page(
    folder,
    worker,
    info,
    failure="",
    complete=False,
    *,
    label="429",
    total=37,
    subtitle="擴充動作試播",
    intro="33 段候選、4 段轉向替代。",
    index="../../index.html",
):
    meta = "" if failure or complete else '<meta http-equiv="refresh" content="12">'
    links = "".join(
        f'<tr><td><a href="../views/{r["clip"]}.jpg">{r["clip"]}</a><td>{r["steps"]}<td><a href="../views/{r["clip"]}.json">骨架</a>'
        for r in reversed(info["rows"])
    )
    watch407.write(
        folder,
        "status.html",
        f"""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">{meta}
<meta name="viewport" content="width=device-width,initial-scale=1"><title>雨森 {label} · {subtitle}</title>
<style>body{{max-width:820px;background:#101c27;color:#e5edf4;font:16px/1.6 system-ui;margin:4vh auto;padding:1rem}}a{{color:#64dcd2}}th,small{{color:#97b9d3}}table,progress{{width:100%}}td,th{{text-align:left;padding:.55rem;border-bottom:1px solid #30404c}}div{{overflow:auto}}</style>
<header>雨森 {label}　／　{subtitle}</header><h2>{html.escape(failure or info["stage"])}</h2>
<progress max="{total}" value="{len(info["rows"])}"></progress>
<p>{intro}每段從起點逐步重播，抽取正側面、左手與右手。擷取完成後仍須目視判定。</p>
<small>{time.strftime("%Y-%m-%d %H:%M:%S")}　監控 {os.getpid()}　工作 {worker}　<a href="worker.log">日誌</a>　<a href="{index}">動作總表</a></small>
<div><table><tr><th>動作<th>步數<th>紀錄{links}</table></div></html>""",
    )


def review():
    active = [r["clip"] for r in read(EXP, "trial") if r["trial"]]
    require(len(active) == 37 and len(set(active)) == 37, "unexpected list")
    rows = []
    path = EXP / "views"
    pins = json.loads(MANIFEST.read_bytes())["inputs"]
    for name in sorted(active, key=lambda n: not (path / (n + ".json")).is_file()):
        watch407.publish(f"{len(rows)} / 37 · {name}", rows)
        if not (path / (name + ".json")).is_file():
            capture(name)
        result = read(path, name)
        folder = STAGE / result["folder"]
        require(
            read(folder, "served")
            == {
                "studio.js": pins["studio.js"],
                "amemori_sumiha-astra_fit.glb": pins["amemori_sumiha.glb"],
            },
            name + " version",
        )
        require(
            result["entry"] == result["clip"] == name and result["available"] == active,
            name + " selection",
        )
        require(
            len(result["frames"]) == result["n"]
            and all(
                len(f["joints"]) == 53 and abs(f["time"] - i / 30) < 1e-5
                for i, f in enumerate(result["frames"])
            ),
            name + " grid",
        )
        require((path / (name + ".jpg")).is_file(), name + " image")
        rows.append(dict(clip=name, steps=result["n"]))
    watch407.publish("37 / 37 · 已擷取，待目視", rows, True)


if __name__ == "__main__":
    if "AMEMORI_JOB" in os.environ:
        review()
    else:
        test = sys.argv[1] == "test"
        require(test or sys.argv[1] == "run", "expected test or run")
        job = EXP / ("drill" + str(time.time_ns()) if test else "capture")
        job.mkdir()
        watch407.page = page
        watch407.guard(job, Path(__file__).name, test)
        if test:
            require(
                all(
                    "exited (7)" in (job / name).read_text(encoding="utf8")
                    for name in ["status.html", "alarm.txt"]
                ),
                "guard drill",
            )
            print("Guard failure notification path verified")
