"""Monitor both Amemori-only captures and verify the live players after exit."""

import ctypes
import html
import json
import subprocess
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

import psutil
from check_strap76 import root

jobs = [("final", "verify.cjs", 6), ("motion", "continuous.cjs", 4)]


def rows(name):
    f = root / name / "rows.jsonl"
    if not f.exists():
        return []
    return [
        json.loads(x)
        for x in f.read_bytes().splitlines(keepends=True)
        if x.endswith(b"\n")
    ]


def publish(state, detail=""):
    data = [
        "<!doctype html><meta charset=utf-8><title>雨森 76</title><style>body{max-width:900px;margin:4em auto;font:16px system-ui;color:#234;background:#f6f6f2}td,th{padding:7px 13px;border-bottom:1px solid #ccd}pre{white-space:pre-wrap}</style>"
    ]
    if not detail:
        data.append('<meta http-equiv="refresh" content="8">')
    data.append(
        f"<h1>雨森 73 服裝 · 背帶 76　{state}</h1><p>{datetime.now():%Y-%m-%d %H:%M:%S}</p>"
    )
    data.append(
        '<a href="http://127.0.0.1:18676/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit">開啟試穿間</a>'
    )
    for (name, _, n), title in zip(jobs, ["定點抽測", "走跑逐幀檢查 · 30 Hz"]):
        results = rows(name)
        data.append(
            f"<h2>{title}　{len(results)}/{n}</h2><table><tr><th>動作</th><th>造型</th><th>有相交的幀 / 全部</th><th>相交三角形對數</th></tr>"
        )
        for r in results:
            f = r["fit"]
            data.append(
                f"<tr><td>{html.escape(r['clip'])}</td><td>{html.escape(r['style'])}</td><td>{sum(bool(x['results']) for x in f)} / {len(f)}</td><td>{sum(v[0] for x in f for v in x['results'].values())}</td></tr>"
            )
        data.append("</table>")
    data.append(
        "<p>完成代表檢查流程結束。相交對數無法判定穿透深度。</p><pre>"
        + html.escape(detail)
        + "</pre>"
    )
    tmp = root / "status.tmp"
    tmp.write_text("".join(data), encoding="utf8")
    tmp.replace(root / "status.html")


def check(active):
    seen = {}
    while active:
        for name, worker in list(active.items()):
            n = next(n for label, _, n in jobs if name == label)
            k = len(rows(name))
            if name not in seen or seen[name][0] != k:
                seen[name] = (k, time.monotonic())
            if time.monotonic() - seen[name][1] > 360:
                raise TimeoutError(name + " stalled for six minutes")
            if not worker.is_running():
                if k != n or (root / (name + ".err")).stat().st_size:
                    raise RuntimeError(name + " stopped, see " + name + ".err")
                del active[name]
        publish("檢查中")
        if active:
            time.sleep(6)
    result = subprocess.run(
        [
            sys.executable,
            "-B",
            str(Path(__file__).with_name("check_strap76.py")),
            "--live",
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if result.returncode:
        raise RuntimeError(result.stderr)
    publish("已完成", result.stdout)


def alert(message, probe=False):
    (root / ("alert-test.log" if probe else "failure.log")).write_text(
        message, encoding="utf8"
    )
    if not probe:
        ctypes.windll.user32.MessageBoxW(
            None, message[-650:], "雨森背帶 76 檢查中斷", 0x10010
        )


if __name__ == "__main__":
    if sys.argv[1] == "--test":
        alert("test", True)
        assert ctypes.windll.user32.MessageBoxW and (root / "alert-test.log").is_file()
        print("Alert log and Windows notification API available")
    else:
        try:
            active = {}
            for (name, script, n), arg in zip(jobs, sys.argv[1:], strict=True):
                pid = int(arg)
                if len(rows(name)) == n and not psutil.pid_exists(pid):
                    continue
                worker = psutil.Process(pid)
                if not any(x.endswith("strap76/" + script) for x in worker.cmdline()):
                    raise ValueError("Worker mismatch")
                active[name] = worker
            check(active)
        except Exception:
            detail = traceback.format_exc()
            try:
                publish("檢查中斷", detail)
            finally:
                alert(detail)
            raise
