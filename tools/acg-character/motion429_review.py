"""Bounded baseline capture with a single reused CDP session and independent watchdog."""

import base64
import csv
import html
import json
import os
from pathlib import Path
import shutil
import sys
import time
import io

from PIL import Image, ImageStat
import stage428
import watch407
from measure328 import run, read

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "Art/_incoming/motion429"
FIRST = [
    "chr_" + s
    for s in "atk_unarmed_fist_front run command_attack command_overload idle atk_sword_shield_guard_front atk_sword_1h_front craft_forge mine_pick".split()
]


def plan():
    contract = json.loads(
        (ROOT / "Data/character-anims/character-anims.json").read_bytes()
    )
    events = {}
    for mode in contract:
        for clip in mode["clips"]:
            events.setdefault(
                "chr_" + clip["action_id"], [e["frame"] for e in clip["events"]]
            )
    with (OUT / "hands/hands.csv").open(encoding="utf-8-sig") as f:
        names = {c["clip"] for c in csv.DictReader(f)} - {"chr_sleeve_cycle"}
    if len(names) != 158 or not set(events) <= names or not set(FIRST) <= names:
        raise ValueError("Catalog drift")
    return {
        k: events.get(k, [])
        for k in FIRST
        + sorted(
            names - set(FIRST),
            key=lambda s: (s.startswith(("chr_atk_", "chr_wpn_")), s),
        )
    }


def capture(job, name, events):
    room = job / "control"
    probe = (job / "motion429_views.js").read_text(encoding="utf8")
    probe = probe.replace("CLIP429", json.dumps(name)).replace(
        "EVENT429", json.dumps(events[0] if events else None)
    )

    def edit(code, old, output):
        return code.replace(json.dumps(old), json.dumps(probe)).replace(
            "result.summary||[result.marks[0].steps,result.marks.at(-1).steps]",
            "result.clip",
        )

    folder = run(True, True, room, False, edit)
    for k, v in read(folder, "served").items():
        if v != stage428.release.digest(room / k.replace("-astra_fit", "")):
            raise ValueError("HTTP drift")
    r = read(folder, "result")
    if (
        r["clip"] != name
        or len(r["frames"]) != r["n"]
        or not all(len(f["joints"]) == 53 for f in r["frames"])
    ):
        raise ValueError((name, len(r["frames"][0]["joints"])))
    data = base64.b64decode(r.pop("jpeg").split(",")[1], validate=True)
    im = Image.open(io.BytesIO(data)).convert("L")
    r["low_contrast"] = []
    for i, j in enumerate(r["cols"]):
        for row in range(4):
            cell = im.crop((318 * i, 328 * row + 24, 318 * i + 318, 328 * row + 315))
            if ImageStat.Stat(cell).stddev[0] < 4:
                r["low_contrast"].append((j, row))
    (job / (name + ".jpg")).write_bytes(data)
    r["receipt"] = folder.name
    watch407.write(job, name + ".json", json.dumps(r, allow_nan=False))
    return r["n"], len(r["low_contrast"])


def worker(job):
    tasks = plan()
    pin = stage428.check()["inputs"]
    room = job / "control"
    room.mkdir()
    for f in ["amemori_sumiha.glb", "studio.js", "verify.cjs"]:
        shutil.copyfile(stage428.ROOM / f, room / f)
        if stage428.release.digest(room / f) != pin[f]:
            raise ValueError(f)
    shutil.copyfile(HERE / "motion429_views.js", job / "motion429_views.js")
    watch407.write(
        job, "manifest.json", json.dumps(dict(inputs=pin, events=tasks), indent=2)
    )
    rows = []
    for k, ev in tasks.items():
        watch407.publish(f"{len(rows)} / {len(tasks)} · {k}", rows)
        n, weak = capture(job, k, ev)
        rows.append(dict(clip=k, steps=n, flagged=weak))
    watch407.publish("158 / 158 · 基準擷取完成，待逐項目視", rows, True)


def page(folder, worker, info, failure="", complete=False):
    rows = info["rows"]
    refresh = "" if failure or complete else '<meta http-equiv="refresh" content="12">'
    title = html.escape(failure or info["stage"])
    lines = "".join(
        f'<tr><td><a href="{r["clip"]}.jpg">{r["clip"]}</a><td>{r["steps"]}<td>{r["flagged"]}<td><a href="{r["clip"]}.json">JSON</a>'
        for r in reversed(rows)
    )
    watch407.write(
        folder,
        "status.html",
        f"""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">{refresh}
<meta name="viewport" content="width=device-width,initial-scale=1"><title>雨森 428 | 動作盤點</title>
<style>body{{background:#10232c;color:#f1fcfa;max-width:860px;margin:4vh auto;padding:1rem;font:16px/1.6 system-ui}}small,th{{color:#a8c3cc}}a{{color:#6cdfca}}table,progress{{width:100%}}progress{{accent-color:#69e1ab}}td,th{{text-align:left;padding:8px;border-bottom:1px solid #34505c}}div{{overflow:auto}}</style>
<header>雨森 428　／　全身與雙手　／　原版試衣間</header><h2>{title}</h2>
<progress value="{len(rows)}" max="158"></progress><p>{sum(r["steps"] for r in rows):,} 步　·　已擷取 {len(rows)} 段　·　目視驗收另計</p>
<small>{time.strftime("%Y-%m-%d %H:%M:%S")}　監控 {os.getpid()}　工作 {worker}　<a href="worker.log">日誌</a>　<a href="progress.json">進度</a></small>
<p>從起點按 30 Hz 逐步重播。點動作看正面、側面、左手、右手。低對比格可能遮擋。僅記錄原始表現，不代表新動作或即時效能通過。</p>
<div><table><tr><th>動作<th>步數<th>低對比格<th>骨架{lines}</table></div></html>""",
    )


if __name__ == "__main__":
    if "AMEMORI_JOB" in os.environ:
        worker(Path(os.environ["AMEMORI_JOB"]))
    else:
        mode = sys.argv[1]
        if mode not in ["test", "run"]:
            raise ValueError(mode)
        folder = OUT / (mode + str(time.time_ns()))
        folder.mkdir()
        print(folder, flush=True)
        watch407.page = page
        watch407.guard(folder, Path(__file__).name, mode == "test")
        if mode == "test":
            for f in ["alarm.txt", "status.html"]:
                if "exited (7)" not in (folder / f).read_text(encoding="utf8"):
                    raise ValueError(f)
            print("Verified failure alert and error page")
