"""Bounded 808 review. Use the existing fitting browser in serial."""

import base64
import io
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import motion794_review as monitor
import motion808_stage as stage
from motion808_stage import ENTRY, META, OUT, STAGE, URL, base, read, verify, write

if os.environ.get("ROOM808") in ("808b", "808c", "808d", "808e"):
    import motion808b_stage as study

    STAGE, OUT, URL, META, verify = (
        study.STAGE,
        study.OUT,
        study.URL,
        study.META,
        study.verify,
    )

HERE = Path(__file__).resolve().parent
monitor.OUT, monitor.LOG, monitor.__file__ = OUT, OUT / "review.log", __file__
log = monitor.log


def parity():
    import motion803_review as old
    from motion808_stage import np
    from PIL import Image

    monitor.OUT, monitor.LOG, monitor.__file__ = OUT, OUT / "review.log", __file__
    with patch.multiple(old, Before=base, STAGE=STAGE, OUT=OUT, log=log):
        run = old.run

        def compare(a, b, c, d, edit):
            def same(code, probe, folder):
                return (
                    edit(code, probe, folder)
                    .replace("atk_sword_2h_front", "atk_spear_2h_ranged")
                    .replace("atk_spear_2h_jump", "atk_banner_2h_ranged")
                )

            return run(a, b, c, d, same)

        with patch.object(old, "run", compare):
            old.parity()
    result = read(OUT / "parity.json")

    def images(stage, key):
        folder = stage / result[key]
        served = read(folder / "served.json")
        for k, v in served.items():
            assert base.digest(stage / k.replace("-astra_fit", "")) == v
        for data in read(folder / "result.json")["images"]:
            yield np.array(
                Image.open(io.BytesIO(base64.b64decode(data.split(",")[1]))), dtype=int
            )

    deltas = []
    for i, (a, b) in enumerate(
        zip(images(base.STAGE, "control"), images(STAGE, "trial"), strict=True)
    ):
        if np.array_equal(a, b):
            continue
        delta = b - a
        deltas.append(
            dict(
                image=i,
                changes=[
                    [int(x), int(y), int(ch), int(delta[y, x, ch])]
                    for y, x, ch in np.argwhere(delta != 0)
                ],
            )
        )
    write(OUT / "pixel-difference.json", dict(images=i + 1, deltas=deltas))


def film():
    import motion798_film as movie

    folder = OUT / "framed"
    folder.mkdir(exist_ok=True)
    for k in ["verified.json", "trial.json"]:
        source = (
            "export-source.json" if k == "verified.json" and STAGE != stage.STAGE else k
        )
        write(folder / k, read(OUT / source))
    src = (base.OUT.with_name("room807") / "framed/views.js").read_text("utf8")
    (folder / "views.js").write_text(src, "utf8")
    movie.PLAN = [
        ("atk_sword_2h_sweep", "大劍　蓄力橫掃", 2.12, 1.02, 0.20),
        ("atk_axe_hammer_2h_front", "重錘　縱劈回彈", 1.99, 1.10, 0.32),
        ("atk_dash_r", "雙持　右起連斬", 2.28, 1.04, 0.27),
        ("atk_dash_l", "雙持　左起連斬", 2.28, 1.04, 0.27),
        ("atk_sword_shield_guard_dash", "劍盾　衝刺橫掃", 2.42, 1.04, 0.25),
        ("atk_sword_shield_guard_jump", "劍盾　跳躍縱劈", 1.91, 1.29, 0.51),
    ]
    movie.OUT, movie.STAGE, movie.META, movie.URL, movie.ENTRY = (
        folder,
        STAGE,
        META,
        URL,
        ENTRY,
    )
    movie.REV = 808
    movie.__file__ = str(folder / "views.py")
    movie.film()


def worker():
    verify()
    for action in os.environ["TASKS808"].split(","):
        log("Start", action)
        if action == "film":
            film()
        elif action == "parity":
            parity()
        else:
            mode = action if action in ("steps", "custom", "control") else "live"
            p = subprocess.run(
                ["node", str(HERE / "motion808_check.cjs"), mode, *action.split("+")],
                timeout=410,
            )
            if p.returncode not in (0, 2):
                raise RuntimeError((action, p.returncode))
            if mode in ("live", "control"):
                receipt = max(
                    OUT.glob(mode + "-*/timing.json"),
                    key=lambda x: x.stat().st_mtime_ns,
                )
                s = read(receipt)["summary"]
                for r in s.get("tests", [s]):
                    log(receipt.parent.name, r)
                if not s["pass"]:
                    log("Strict interval missed", action)
        log("Completed", action)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        os.environ.setdefault("ROOM808", stage.TAG)
        os.environ["TASKS808"] = ",".join(
            sys.argv[1:] or ["大劍防守+雙持連斬+單手劍盾連斬", "parity", "film"]
        )
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
