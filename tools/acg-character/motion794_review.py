"""One bounded worker for the final fitted player, with local status and exit detection."""

import datetime
import os
import sys
import subprocess
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "Art/_incoming/motion794"
REV = os.environ.get("MOTION794_BUILD", "796")
OUT = ROOT / ("room" + REV)
LOG = OUT / "review.log"


def log(*parts):
    line = " ".join(map(str, parts))
    with LOG.open("a", encoding="utf8") as f:
        print(
            datetime.datetime.now().isoformat(timespec="seconds"),
            line,
            file=f,
            flush=True,
        )


def live():
    from motion794_stage import STAGE, META, read, write
    from measure328 import run
    import numpy as np

    k = "chr_atk_sword_2h_whirlwind_loop"

    warm = "--warm" in sys.argv

    def edit(code, original, folder):
        return (
            code.replace(
                "steps-init<90", "steps-init<660" if warm else "steps-init<360"
            )
            .replace("gait=climb_move", "gait=" + k[4:])
            .replace("'chr_climb_move'", repr(k))
        )

    folder = run(True, False, STAGE, False, edit)
    r = read(folder / "result.json")
    assert r["clip"] == k and r["view"] == [1160, 820, 1]
    pins = read(META)["inputs"]
    assert all(
        pins[key.replace("-astra_fit", "")] == v
        for key, v in read(folder / "served.json").items()
    )
    samples = r["marks"]
    start, end = samples[0], samples[-1]
    dt = (end["now"] - start["now"]) / 1000
    steps = np.diff([s["steps"] for s in samples])
    gaps = np.diff([s["now"] for s in samples])
    assert dt >= 20 and np.all(np.diff([s["paints"] for s in samples]) == 1)
    result = dict(
        clip=k,
        folder=folder.name,
        seconds=dt,
        initial_debt=start["debt"],
        final_debt=end["debt"],
        debt_growth=end["debt"] - start["debt"],
        fresh=float(np.count_nonzero(steps) / dt),
        physics=float(steps.sum() / dt),
        single_step=bool(np.all(steps == 1)),
        p95_ms=float(np.percentile(gaps, 95)),
        max_ms=float(max(gaps)),
        draws=r["draws"],
    )
    result["gate"] = (
        result["single_step"]
        and abs(result["fresh"] - 30) <= 0.09
        and max(start["debt"], end["debt"]) < 1 / 30
        and result["debt_growth"] <= 0.001
    )
    write(OUT / ("warm.json" if warm else "timing.json"), result)
    log("Live measurements", result)


def work():
    from motion794_stage import STAGE, META, URL, ENTRY, read, m
    from motion794_view import check
    from motion794_switch import check as switch

    log("Checking live hashes", URL)
    m.room.verify(STAGE, True, read(META), URL, ENTRY)
    rows = {r["clip"]: r for r in read(OUT / "trial.json")}
    _, d, a = m.read(STAGE / m.MODEL)
    focus = [
        "sword_2h_front",
        "axe_hammer_2h_front",
        "sword_2h_sweep",
        "sword_2h_whirlwind",
        "dual_cross",
        "dual_flurry",
        "sword_shield_guard_jump",
        "sword_shield_guard_sweep",
        "bow_line_jump",
        "ranged_line_dash",
        "staff_2h_whirlwind_loop",
        "dual_spin",
        "axe_1h_dash",
    ]
    for i, part in enumerate(focus):
        k = "chr_atk_" + part
        log(i + 1, "/", len(focus), "Replay", k)
        check(k, rows[k], d, a)
    log("Checking entry, interruption, alternate weapons and idle")
    switch(False)
    log("Measuring sustained 1x playback")
    live()
    log("Checks completed. Inspect timing gate and images separately.")


def watch():
    log("Starting monitor", os.getpid())
    with (OUT / "review-output.log").open("a", encoding="utf8") as f:
        p = subprocess.Popen(
            [sys.executable, "-X", "utf8", "-u", "-B", __file__, "--worker"],
            cwd=HERE,
            stdout=f,
            stderr=subprocess.STDOUT,
        )
        log("Worker", p.pid)
        while p.poll() is None:
            if time.time() - LOG.stat().st_mtime > 440:
                log("No progress for 440s. Check for surviving browser children.")
                raise TimeoutError("Review stalled")
            time.sleep(3)
        if p.returncode:
            raise RuntimeError("Review worker exited with code " + str(p.returncode))
    log("Worker exited successfully")


def alert():
    log("FAILED", traceback.format_exc())
    script = """Add-Type -AssemblyName System.Windows.Forms
    $n=New-Object System.Windows.Forms.NotifyIcon
    $n.Icon=[Drawing.SystemIcons]::Warning
    $n.Visible=$true
    $n.ShowBalloonTip(8000,'Amemori review','The local animation check stopped. See review.log.',[System.Windows.Forms.ToolTipIcon]::Warning)
    Start-Sleep -Seconds 9
    $n.Dispose()"""
    subprocess.run(
        ["powershell.exe", "-NoProfile", "-WindowStyle", "Hidden", "-Command", script],
        timeout=20,
    )


if __name__ == "__main__":
    if "--worker" in sys.argv:
        work()
    elif "--live" in sys.argv or "--warm" in sys.argv:
        live()
    else:
        try:
            watch()
        except BaseException:
            alert()
            raise
