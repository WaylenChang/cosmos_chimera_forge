"""Fixed-step dressed review in the shared test browser, after baseline captures."""

from functools import partial
from pathlib import Path
import json
import os
import subprocess
import sys
import time
import watch407
from motion429_batch import page
from motion429_preview import capture, read
from motion430_stage import STAGE, MANIFEST, OUT, prev, require


def review(
    source, *, root=OUT, studio=STAGE, metadata=MANIFEST, prior="428", transform=None
):
    names = [r["clip"] for r in read(root, "trial")]
    require(len(set(names)) == len(names) == 93, "wrong trial")
    # Check receipt first so a completed PID cannot be mistaken for a new job.
    for attempt in range(360):
        if read(source, "progress")["done"]:
            break
        require(not (source / "alarm.txt").exists(), "check baseline worker")
        watch407.publish(f"已排程，等待 {prior} 釋出測試瀏覽器", [])
        time.sleep(20)
    require(read(source, "progress")["done"], "incomplete baseline")
    rows = []
    path = root / "views"
    pins = json.loads(metadata.read_bytes())["inputs"]
    for name in names:
        watch407.publish(f"{len(rows)} / 93 · {name}", rows)
        if not (path / (name + ".json")).exists():
            try:
                capture(
                    name,
                    root=root,
                    stage=studio,
                    manifest=metadata,
                    transform=transform,
                )
            except subprocess.CalledProcessError:
                watch407.publish(f"{name} · 首次失敗，從頭重播一次", rows)
                time.sleep(3)
                capture(
                    name,
                    root=root,
                    stage=studio,
                    manifest=metadata,
                    transform=transform,
                )
        d = read(path, name)
        require(
            read(studio / d["folder"], "served")
            == {
                "studio.js": pins["studio.js"],
                "amemori_sumiha-astra_fit.glb": pins["amemori_sumiha.glb"],
            },
            name + " pin",
        )
        require(
            d["entry"] == d["clip"] == name
            and d["available"] == names
            and len(d["frames"]) == d["n"]
            and all(
                len(f["joints"]) == 53 and abs(f["time"] - i / 30) < 1e-5
                for i, f in enumerate(d["frames"])
            )
            and (path / (name + ".jpg")).is_file(),
            name + " replay",
        )
        rows.append(dict(clip=name, steps=d["n"]))
    watch407.publish("93 / 93 · 已擷取，待目視", rows, True)


if __name__ == "__main__":
    if "AMEMORI_JOB" in os.environ:
        review(prev.OUT / os.environ["CONTROL430"])
    else:
        test = sys.argv[1] == "test"
        require(test or sys.argv[1] == "run", "mode")
        if not test:
            src = prev.OUT / sys.argv[2]
            require(
                src.parent == prev.OUT
                and read(src, "pids")["script"] == "motion429_resume.py",
                "source",
            )
            os.environ["CONTROL430"] = src.name
        job = OUT / (
            "drill" + str(time.time_ns())
            if test
            else "capture" + (sys.argv[3] if len(sys.argv) > 3 else "")
        )
        job.mkdir()
        watch407.page = partial(
            page,
            label="430",
            total=93,
            subtitle="空手試播",
            intro="51 段既有與情境動作、5 段空拳及 37 段擴充候選。",
            index="../../motion429/index.html",
        )
        watch407.guard(job, Path(__file__).name, test)
        if test:
            require(
                all(
                    "exited (7)" in (job / name).read_text(encoding="utf8")
                    for name in ["status.html", "alarm.txt"]
                ),
                "guard drill",
            )
            print("Verified failure drill")
