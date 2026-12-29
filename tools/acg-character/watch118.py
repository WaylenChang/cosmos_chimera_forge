"""Supervise paired cloth trials in one existing Chrome session."""

import ctypes
import datetime
import html
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path
import psutil
from resume_amemori import ROOT
from fold118 import plans

here = Path(__file__).resolve().parent
job = ROOT / "sleeve118"
job.mkdir(exist_ok=True)
log = job / "progress.log"


def alert(msg, test=False):
    (job / ("alert-test.log" if test else "failure.log")).write_text(
        msg, encoding="utf8"
    )
    if not test:
        ctypes.windll.user32.MessageBoxW(
            None, msg[-700:], "Amemori sleeve comparison stopped", 0x10010
        )


def stage(v):
    return ROOT / f"rain82silk{v}"


def status(label, done=False):
    rows = []
    for v in [117, *plans]:
        path = stage(v)
        steps = [
            key
            for key in ["checkhit", "check", "scan"]
            if (path / key / "result.json").exists()
        ]
        link = (
            f'<a href="../{path.name}/review.html">{v} 比較頁</a>'
            if (path / "review.html").exists()
            else str(v)
        )
        totals = ""
        if (path / "contacts.json").exists():
            counts = json.loads((path / "contacts.json").read_bytes())["counts"]
            totals = "".join(
                f"<td>{sum(g.get(k, [0, 0])[1] for g in counts.values()):,}</td>"
                for k in ["self", "opposite", "Knife pleat", "Fingerless glove"]
            )
        rows.append(f"<tr><td>{link}</td><td>{len(steps)} / 3</td>{totals}</tr>")
    tail = (
        log.read_text(encoding="utf8", errors="replace")[-2200:] if log.exists() else ""
    )
    page = '<!doctype html><meta charset="utf-8"><title>雨森袖襬測試</title>'
    if not done:
        page += '<meta http-equiv="refresh" content="10">'
    page += "<style>body{background:#12202c;color:#e8eff5;font:16px/1.6 system-ui;max-width:940px;margin:40px auto}a{color:#94ecd6}td,th{padding:9px;border-bottom:1px solid #496276;text-align:right}pre{white-space:pre-wrap;overflow-wrap:anywhere}table{width:100%}</style>"
    page += (
        "<h1>雨森・袖襬測試</h1><p>"
        + html.escape(label)
        + "　"
        + datetime.datetime.now().strftime("%H:%M:%S")
        + "</p><p>各版依序測試接觸、連續動作與全部 159 段動作。相交數取八段動作各四個姿勢，須另查新增接觸與動態變化。試作不會自動採用。</p>"
    )
    page += (
        "<table><tr><th>版本</th><th>進度</th><th>同片</th><th>袖片之間</th><th>裙褶</th><th>手套</th></tr><tr><td>114</td><td>對照</td><td>144,968</td><td>22,487</td><td>65,444</td><td>0</td></tr>"
        + "".join(rows)
        + "</table><pre>"
        + html.escape(tail)
        + "</pre>"
    )
    tmp = job / "status.tmp"
    tmp.write_text(page, encoding="utf8")
    tmp.replace(job / "status.html")


def run(cmd, env=None):
    print(datetime.datetime.now(), cmd, flush=True)
    subprocess.run(cmd, env=env, timeout=430, check=True)


def script(name, *args):
    return [sys.executable, "-B", str(here / name), *map(str, args)]


def worker():
    for v in plans:
        run(script("silk115.py", "--version", v, "--prepare", "--build"))
        path = stage(v)
        with (path / "server.log").open("x") as stream:
            server = subprocess.Popen(
                script("silk115.py", "--version", v, "--serve"), stderr=stream
            )
        (path / "server.pid").write_text(str(server.pid))
        time.sleep(2)
        if server.poll() is not None:
            raise RuntimeError(f"Server {v} failed")
        if v == 118:
            deadline = time.monotonic() + 320
            while not (stage(117) / "scan/result.json").exists():
                if time.monotonic() > deadline:
                    raise TimeoutError("Missing 117 screen")
                time.sleep(3)
        for key, mode in [("checkhit", "CONTACT"), ("check", "DENSE"), ("scan", None)]:
            env = os.environ.copy()
            for flag in ["DENSE", "CONTACT", "BASE114"]:
                env.pop(flag, None)
            if mode:
                env[mode] = "1"
            env["OUT"] = key
            run(
                [
                    "node",
                    str(path / ("verify.cjs" if mode else "screen.cjs")),
                    "detail",
                ],
                env,
            )
            if mode:
                run(script("audit115.py", v))
            else:
                run(script("screen115.py", v))
            if key != "checkhit":
                run(script("review115.py", v))
    (job / "complete.txt").write_text(
        "Verified paired captures. Visual review pending."
    )


def supervise():
    alert("Failure notification test", True)
    with log.open("x", encoding="utf8") as stream:
        p = subprocess.Popen(
            script(Path(__file__).name, "worker"),
            stdout=stream,
            stderr=subprocess.STDOUT,
        )
        (job / "worker.pid").write_text(str(p.pid))
        guard = subprocess.Popen(script(Path(__file__).name, "guard", os.getpid()))
        (job / "guard.pid").write_text(str(guard.pid))
        while p.poll() is None:
            status("測試中，每 10 秒更新")
            time.sleep(6)
        if p.returncode or not (job / "complete.txt").exists():
            raise RuntimeError(
                "Worker stopped. "
                + log.read_text(encoding="utf8", errors="replace")[-520:]
            )
        status("完成，尚未採用", True)
        (job / "done").touch()


if __name__ == "__main__":
    if "worker" in sys.argv:
        worker()
    elif "guard" in sys.argv:
        parent = psutil.Process(int(sys.argv[-1]))
        while (
            parent.is_running()
            and not (job / "done").exists()
            and not (job / "failure.log").exists()
        ):
            time.sleep(7)
        if not (job / "done").exists() and not (job / "failure.log").exists():
            try:
                status("監控中斷", True)
            finally:
                alert("Sleeve supervisor interrupted. Inspect " + str(job))
    else:
        try:
            supervise()
        except BaseException:
            msg = traceback.format_exc()
            try:
                status("中斷，請檢查記錄", True)
            finally:
                alert(msg)
            raise
