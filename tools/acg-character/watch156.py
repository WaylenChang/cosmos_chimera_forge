"""Supervise one continuous material survey in the existing Chrome session."""

from pathlib import Path
import ctypes
import html
import json
import os
import re
import subprocess
import sys
import time
import traceback
import psutil
from resume_amemori import ROOT

version = os.environ.get("CLOTH_SURVEY_VERSION", "156")
survey_module='survey'+version
room = ROOT / ("rain82cloth" + version)
# 313 extends the 309 measurement schema with signed extension.
if version in {"313","314","315"}:version="309"
if version!="312" and version not in {"156", "160", "161", "163", "168", "184", "198", "212","229","242","265","294","307","309"}:
    raise ValueError(version)
name = sys.argv[1]
if not re.fullmatch("[a-z0-9]+", name):
    raise ValueError(name)
paired = version=="312"
if paired and name!="cycle312":raise ValueError(name)
if paired:
    from cycle312 import PairProgress
    progress=PairProgress()
wrap_review = version=="309" and name=="wrap309"
job = room / name
page = job / "status.html"
log = job / "progress.log"
failed = job / "failure.txt"
done = job / "complete.json"


if version in {"198","212","229","242","265","294","307","309"}:
    from progress198 import Progress
    if version in {"212","229","242","265","294","307","309"}:
        from progress212 import MotionProgress
        if version in {"242","265","294","307","309"}:
            from progress242 import MountedProgress
            if version in {"294","307","309"}:
                from survey294 import WaistProgress
                if version=="309":
                    if wrap_review:
                        from wrap309 import WrapProgress
                        progress=WrapProgress()
                    else:
                        from importlib import import_module
                        progress=import_module(survey_module).PieceProgress()
                else:
                    progress=WaistProgress()
            else:
                progress=MountedProgress()
        else:
            progress=MotionProgress()
    else:
        progress=Progress()


def status(title, terminal=False):
    tail = log.read_text().splitlines()[-8:] if log.exists() else []
    content = '<!doctype html><meta charset="utf-8"><title>雨森 156 布料檢查</title>'
    if not terminal:
        content += '<meta http-equiv="refresh" content="10">'
    content += "<style>body{font:17px/1.6 system-ui;background:#15202b;color:#e8f3fa;max-width:950px;margin:5vh auto}pre{white-space:pre-wrap;overflow-wrap:anywhere}a{color:#ace}</style>"
    content += "<h1>雨森 156 · 全動作布料檢查</h1><h2>" + html.escape(title) + "</h2>"
    content += (
        "<p>"
        + time.strftime("%Y-%m-%d %H:%M:%S")
        + " · 預設服裝 · 30 Hz 逐步重播 · 不代表即時效能或驗收</p>"
    )
    if (paired or version in {"198","212","229","242","265","294","307","309"}) and not failed.exists():
        content+=progress.update(job)
    content += "<pre>" + html.escape(chr(10).join(tail)) + "</pre>"
    if done.exists():
        content += "<pre>" + html.escape(done.read_text()) + "</pre>"
    content += '<a href="progress.log">進度</a> · <a href="clips.jsonl">量測紀錄</a>'
    content = content.replace("雨森 156", "雨森 " + survey_module[6:])
    if wrap_review or paired:
        content=content.replace("全動作布料檢查","跨循環布料檢查")
    tmp = page.with_suffix(".tmp")
    tmp.write_text(content, encoding="utf8")
    tmp.replace(page)


def alert(msg, test=False):
    target = job / "alert-test.txt" if test else failed
    target.write_text(msg, encoding="utf8")
    if not test:
        try:
            status("中斷 · " + msg[-420:], True)
        finally:
            ctypes.windll.user32.MessageBoxW(
                None,
                msg[-560:] + chr(10) + str(job),
                "Amemori cloth survey stopped",
                0x10010,
            )


def guard(pid):
    try:
        parent = psutil.Process(pid)
        (job / "watchdog.pid").write_text(str(os.getpid()))
        while not (done.exists() or failed.exists()):
            if not parent.is_running():
                raise RuntimeError(
                    "Supervisor terminated. Check worker.pid before restarting."
                )
            if page.exists() and time.time() - page.stat().st_mtime > 120:
                raise RuntimeError("Supervisor heartbeat stopped.")
            time.sleep(6)
    except BaseException:
        alert(traceback.format_exc())
        raise


def run():
    if job.exists():
        raise FileExistsError(job)
    if not os.environ.get("ROOM_CDP_PORT"):
        raise ValueError("Use existing Chrome port")
    if paired:
        from cycle312 import stage
        stage()
    if wrap_review:
        from wrap309 import stage
        stage()
    if version in {"294","307","309"}:
        from importlib import import_module
        import_module(survey_module).verify()
    if version=="265":
        from survey265 import verify
        verify()
    if version=="242":
        from survey242 import verify
        verify()
    if version=="229":
        from survey229 import verify
        verify()
    if version=="212":
        from survey212 import verify
        verify()
    if version=="198":
        from cloth198 import digest,base
        expected=dict(source=digest(base/'studio.js'),serial=digest(room/'studio.js'),probe=digest(room/'coverage.js'),poses=162)
        if expected!=json.loads((room/'parity.json').read_bytes()):
            raise ValueError("Serial parity receipt does not match this player")
    (room / (name + ".log")).touch(exist_ok=False)
    with (room / (name + ".log")).open("w") as stream:
        worker = subprocess.Popen(
            [
                "node",
                "cycle312.cjs" if paired else "wrap309.cjs" if wrap_review else "coverage.cjs" if version in {"184", "198", "212","229","242","265","294","307","309"} else "survey.cjs"
                if version in {"160", "161", "163", "168", "184", "198", "212","229","242","265","294","307","309"}
                else "screen.cjs",
                "detail",
            ],
            cwd=room,
            env={**os.environ, "CONTINUOUS": "1", "OUT": name},
            stdout=stream,
            stderr=subprocess.STDOUT,
        )
        for _ in range(100):
            if job.is_dir():
                break
            time.sleep(0.1)
        if not job.is_dir():
            raise RuntimeError("Worker failed to initialize")
        (job / "worker.pid").write_text(str(worker.pid))
        (job / "supervisor.pid").write_text(str(os.getpid()))
        alert("Notification path self-test", True)
        status("啟動中")
        watcher = subprocess.Popen(
            [
                sys.executable,
                "-B",
                str(Path(__file__).resolve()),
                name,
                "guard",
                str(os.getpid()),
            ]
        )
        while worker.poll() is None:
            if watcher.poll() is not None:
                raise RuntimeError("Watchdog stopped")
            if (
                time.time()
                - (log if log.exists() else job / "worker.pid").stat().st_mtime
                > (1260 if paired or version in {"242","265","294","307","309"} else 410)
            ):
                raise RuntimeError(
                    "No progress. Check Chrome and worker.pid before restarting."
                )
            status("檢查中")
            time.sleep(5)
        if worker.returncode:
            raise RuntimeError(
                (room / (name + ".log")).read_text(errors="replace")[-900:]
            )
    data = json.loads((job / "result.json").read_bytes())
    if paired or wrap_review:
        if paired:from cycle312 import finish
        else:from wrap309 import finish
        finish(job,data)
        status("量測結束 · 待審查",True)
        return
    if len({a["id"] for a in data}) != 159:
        raise ValueError("Incomplete coverage")
    worst = {}

    def record(k, value):
        if k not in worst or value > worst[k][0]:
            worst[k] = [round(value, 6), clip["name"], round(row["t"], 4)]

    contacts = {}
    total = 0
    costs = []
    for clip in data:
        if not clip["rows"] or clip["rows"][0]["t"] != 0 or len(clip["rows"]) < 2:
            raise ValueError(clip["name"])
        if abs(clip["rows"][-1]["t"] - clip["duration"]) > 1e-7:
            raise ValueError("Incomplete duration " + clip["name"])
        previous = None
        for row in clip["rows"]:
            if previous is not None and not 0 < row["t"] - previous <= 1 / 30 + 1e-7:
                raise ValueError(clip["name"])
            if version in {"242","265","294","307","309"}:
                for key,(_,hi,step) in row['webbing']['readings'].items():
                    record(key+" rail gap",hi)
                    record(key+" chest travel",step)
            if version in {"229","242","265","294","307","309"}:
                import math
                groups=row["assemblies"]
                if set(groups)!={"bow2","bow3","middle0","middle1","pack0","pack1","console"}:
                    raise ValueError("Incomplete textile coverage")
                for key,values in groups.items():
                    if len(values)!=4 or not all(math.isfinite(v) and v>=0 for v in values):
                        raise ValueError("Invalid textile reading")
                    for label,value in zip(("edge stretch","edge shrink","displacement","span error"),values):
                        record(key+" "+label,value)
            previous = row["t"]
            total += 1
            if version in {"168", "184", "198", "212","229","242","265","294","307","309"} and (
                row["hits"] is None or len(row["hits"]) != 4 or len(row["bottoms"]) != 7
            ):
                raise ValueError("Missing material measurement")
            if version in {"163", "168", "184", "198", "212","229","242","265","294","307","309"} and row["t"] > 0:
                costs.append(row["fitMs"])
                record("fitFrame ms", row["fitMs"])
            if version in {"160", "161", "163", "168", "184", "198", "212","229","242","265","294","307","309"}:
                if row["hits"] is not None:
                    hits = contacts.setdefault(clip["name"], [0, 0, 0])
                    count = sum(map(len, row["hits"]))
                    hits[0] += 1
                    hits[1] += int(count > 0)
                    hits[2] += count
                for low, high, area, folds in row["strain"]:
                    record("transverse length mm", max(abs(low), abs(high)))
                    record("area percent", abs(area))
                    record("adjacent normal reversals", folds)
            if version in {"184", "198", "212","229","242","265","294","307","309"}:
                if len(row["panels"])!=4 or len(row["walls"])!=4:
                    raise ValueError("Missing sleeve measurements")
                for face in row["walls"]:
                    if face["count"]!=4480:
                        raise ValueError("Missing rendered triangles")
                    for key in ("areaPct","thin","reversed","opposed"):
                        record("rendered "+key,abs(face[key]))
            for rim, length, lo, hi, gap, column in row["panels"]:
                record("binding", abs(rim))
                record("sleeve grain", length)
                record("sleeve thickness", gap)
            if version in {"294","307","309"}:
                from survey294 import readings
                for part,measures in readings(row):
                    for metric,value in zip(("outer length","inner length","outer width","inner width","inverted","opposed"),measures):
                        record(part+" "+metric,value)
            for part, (length, gap, count) in row["bottoms"].items():
                record(part + " grain", length)
                if version in {"168", "184", "198", "212","229","242","265","294","307","309"} and part.startswith("Waist_sling"):
                    record(part + " diameter", gap)
                if not part.startswith("Waist_sling"):
                    record(part + " thickness", gap)
    if version in {"184", "198", "212","229","242","265","294","307","309"}:
        if total!=5935 or len(data)!=159:
            raise ValueError("Unexpected coverage")
        if version in {"242","265","294","307","309"}:
            from survey242 import finish
            finish(data)
        reference={"229":"roll229","242":"railsCheck242"}.get(version,"faces")
        if version in {"294","307","309"}:
            expected=import_module(survey_module).inputs()
        elif version=="265":
            from survey265 import inputs
            expected=inputs()
        else:
            expected={name:json.loads((room/reference/name).read_bytes()) for name in ("served.json","mount.json")}
        for filename in ["served.json","mount.json"]:
            if json.loads((job/filename).read_bytes())!=expected[filename]:
                raise ValueError("Unexpected survey input "+filename)
    receipt = {
        "poses": total,
        "clips": len(data),
        "maxima (mm unless marked), clip, seconds": worst,
        "arm samples, affected samples, triangle hits": contacts,
        "served": json.loads((job / "served.json").read_bytes()),
    }
    if costs:
        import statistics

        receipt["offline fitFrame ms, excluding clip start"] = {
            "median": statistics.median(costs),
            "p95": statistics.quantiles(costs, n=100)[94],
            "over 33.33 ms": sum(t > 1000 / 30 for t in costs),
            "samples": len(costs),
        }
    (job / "metrics.json").write_text(json.dumps(receipt, indent=2))
    if version in {"212","229","242","265","294","307","309"}:
        from progress212 import verify_archive
        verify_archive(job,data)
    (job / "metrics.json").replace(done)
    status("量測結束 · 待審查", True)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        guard(int(sys.argv[3]))
    else:
        try:
            run()
        except BaseException:
            if (
                job.is_dir()
                and not failed.exists()
                and not done.exists()
                and (job / "worker.pid").exists()
            ):
                alert(traceback.format_exc())
            raise
