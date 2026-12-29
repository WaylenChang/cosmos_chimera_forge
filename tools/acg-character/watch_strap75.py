"""Watch one already running, isolated strap75 gait capture on Windows."""

import ctypes
import html
import json
import sys
import time
import traceback
from datetime import datetime

import psutil
from check_strap75 import ROOT, motion


def rows():
    lines = (ROOT / "gait/rows.jsonl").read_bytes().splitlines(keepends=True)
    return [json.loads(line) for line in lines if line.endswith(b"\n")]


def publish(state, records, detail=""):
    parts = [
        '<!doctype html><meta charset="utf-8">',
        "<title>背帶試穿 75</title>",
        "<style>body{margin:4em auto;max-width:900px;font:16px system-ui;color:#234;background:#f6f6f2}td,th{border-bottom:1px solid #cad3da;padding:8px 18px;text-align:left}pre{white-space:pre-wrap}</style>",
    ]
    if state == "檢查中":
        parts.append('<meta http-equiv="refresh" content="8">')
    parts.append(
        f"<h1>背帶試穿 75　{state}</h1><p>已完成 {len(records)} / 12 組　{datetime.now():%Y-%m-%d %H:%M:%S}</p>"
    )
    parts.append(
        '<p><a href="http://127.0.0.1:18675/">開啟展示間</a>　<a href="gait.log">播放紀錄</a>　<a href="review/comparison.json">72 個姿勢比較</a></p>'
    )
    parts.append(
        "<p>每秒取樣 30 幀，包含結尾。相交數為衣料與背帶、肩墊的三角形對數，無法代表穿透深度。</p>"
    )
    parts.append(
        "<table><tr><th>角色</th><th>造型</th><th>動作</th><th>有相交的幀 / 總幀</th><th>相交對數</th></tr>"
    )
    for r in records:
        fit = r["fit"]
        hits = sum(bool(f["results"]) for f in fit)
        pairs = sum(v[0] for f in fit for v in f["results"].values())
        parts.append(
            f"<tr><td>{html.escape(r['role'])}</td><td>{html.escape(r['style'])}</td><td>{html.escape(r['clip'])}</td><td>{hits} / {len(fit)}</td><td>{pairs}</td></tr>"
        )
    parts.append("</table><pre>" + html.escape(detail) + "</pre>")
    if (ROOT / "gait/motion.json").is_file():
        parts.append('<a href="gait/motion.json">逐幀接觸與變形量</a>')
    tmp = ROOT / "status.tmp"
    tmp.write_text("".join(parts), encoding="utf8")
    tmp.replace(ROOT / "status.html")


def watch(pid):
    worker = psutil.Process(pid)
    if not any(arg.endswith("strap75/continuous.cjs") for arg in worker.cmdline()):
        raise RuntimeError("Unexpected worker")
    last = -1
    while True:
        data = rows()
        if len(data) != last:
            updated = time.monotonic()
            last = len(data)
        if time.monotonic() - updated > 300:
            raise TimeoutError("No new gait samples for 5 minutes")
        publish("檢查中", data)
        try:
            code = worker.wait(6)
        except psutil.TimeoutExpired:
            continue
        if code or len(rows()) != 12:
            raise RuntimeError(f"Capture ended early, exit {code}. See gait.err")
        motion("gait", True)
        publish(
            "檢查完成",
            rows(),
            "模型與播放器內容已核對。檢查完成不代表所有姿勢都沒有相交。",
        )
        return


def alert(message, probe=False):
    path = ROOT / ("watch-test.log" if probe else "failure.log")
    path.write_text(message, encoding="utf8")
    if not probe:
        ctypes.windll.user32.MessageBoxW(
            None, message[-650:], "背帶試穿 75 檢查中斷", 0x10010
        )


if __name__ == "__main__":
    if sys.argv[1] == "--test":
        alert("Failure handler test", True)
        assert ctypes.windll.user32.MessageBoxW and (ROOT / "watch-test.log").is_file()
        print("Failure log and Windows dialog API available")
    else:
        try:
            watch(int(sys.argv[1]))
        except Exception:
            error = traceback.format_exc()
            try:
                publish("檢查中斷", rows(), error)
            finally:
                alert(error)
            raise
