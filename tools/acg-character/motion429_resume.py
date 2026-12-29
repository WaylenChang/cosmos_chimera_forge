"""Reuse complete 428 receipts and serialize the rest after 429 has released CDP."""

import ctypes
import os
from pathlib import Path
import shutil
import sys
import subprocess
import time

import watch407
import motion429_review as base
import motion429_compare as compare
from motion429_rig import require

OUT = base.OUT
EXP = OUT / "expansion/capture"


def restore(source, target):
    meta = base.read(source, "manifest")
    events = base.plan()
    progress = base.read(source, "progress")
    rows = progress["rows"]
    names = [r["clip"] for r in rows]
    require(
        events == meta["events"]
        and names == list(events)[: len(names)]
        and not progress["done"],
        "invalid checkpoint",
    )
    require(base.stage428.check()["inputs"] == meta["inputs"], "428 changed")
    require(
        (source / "motion429_views.js").read_bytes()
        == (base.HERE / "motion429_views.js").read_bytes(),
        "probe changed",
    )
    target.mkdir()
    room = target / "control"
    room.mkdir()
    for file in ["manifest.json", "motion429_views.js", "first9.csv"]:
        shutil.copyfile(source / file, target / file)
    for file in ["amemori_sumiha.glb", "studio.js", "verify.cjs"]:
        shutil.copyfile(source / "control" / file, room / file)
        require(base.stage428.release.digest(room / file) == meta["inputs"][file], file)
    for name in names:
        item = base.read(source, name)
        folder = item["receipt"]
        require(folder.startswith("match") and folder[5:].isdigit(), "receipt")
        (room / folder).mkdir()
        for file in ["mount.json", "served.json"]:
            shutil.copyfile(source / "control" / folder / file, room / folder / file)
        for ext in [".json", ".jpg"]:
            shutil.copyfile(source / (name + ext), target / (name + ext))
    require(
        len(compare.metrics(target, subset=names)) == 2 * len(names),
        "invalid checkpoint",
    )
    watch407.write(
        target, "checkpoint.json", base.json.dumps(dict(source=source.name, rows=rows))
    )
    print("Verified original receipts", len(names), flush=True)


def worker(job):
    rows = base.read(job, "checkpoint")["rows"]
    plan = base.plan()
    try:
        wait = base.read(EXP, "pids")
        require(wait["script"] == "motion429_batch.py", "wrong process")
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.restype = ctypes.c_void_p
        handle = kernel.OpenProcess(0x100000, False, wait["worker"])
        if handle:
            try:
                while True:
                    watch407.publish(
                        f"{len(rows)} / {len(plan)} · 已驗證，等待 429 釋出瀏覽器", rows
                    )
                    rc = kernel.WaitForSingleObject(ctypes.c_void_p(handle), 30000)
                    require(rc in (0, 258), "invalid wait")
                    if rc == 0:
                        break
            finally:
                kernel.CloseHandle(ctypes.c_void_p(handle))
        require(
            base.read(EXP, "progress")["done"],
            "429 capture interrupted, inspect surviving processes",
        )
        require(
            base.stage428.check()["inputs"] == base.read(job, "manifest")["inputs"],
            "428 drift",
        )
        for name, ev in list(plan.items())[len(rows) :]:
            watch407.publish(f"{len(rows)} / {len(plan)} · {name}", rows)
            try:
                n, weak = base.capture(job, name, ev)
            except subprocess.CalledProcessError:
                # The room closes its own tab in finally. Preserve the failed receipt.
                watch407.publish(f"{name} · 首次失敗，從頭重播一次", rows)
                time.sleep(3)
                n, weak = base.capture(job, name, ev)
            rows.append(dict(clip=name, steps=n, flagged=weak))
        watch407.publish("158 / 158 · 比對雙手", rows)
        compare.save(job, False)
        watch407.write(
            job, "analysis.txt", "Complete. See mounted.csv for 316 per-hand records."
        )
        watch407.publish("158 / 158 · 已完成擷取與雙手比對，待目視", rows, True)
    except Exception as error:
        watch407.write(job, "analysis.txt", "Interrupted. " + str(error))
        raise


if __name__ == "__main__":
    if "AMEMORI_JOB" in os.environ:
        worker(Path(os.environ["AMEMORI_JOB"]))
    else:
        old = sys.argv[1]
        require(old.startswith("run") and old[3:].isdigit(), "invalid run id")
        job = OUT / ("resume" + old[3:] + "a")
        restore(OUT / old, job)
        watch407.write(job, "analysis.txt", "Queued after 429. See status.html.")
        watch407.page = base.page
        watch407.guard(job, Path(__file__).name)
