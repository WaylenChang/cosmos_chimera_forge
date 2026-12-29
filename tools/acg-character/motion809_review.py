"""Bounded, serial 809 study on the existing room browser."""

import os
import sys
import subprocess
from pathlib import Path
import motion794_review as monitor
from motion809_stage import STAGE, META, OUT, URL, TAG, ENTRY, verify, read, write

HERE = Path(__file__).resolve().parent
monitor.OUT, monitor.LOG, monitor.__file__ = OUT, OUT / "review.log", __file__


def film():
    import motion798_film as movie

    folder = OUT / ("review" if TAG == "809c" else "framed")
    folder.mkdir(exist_ok=True)
    for k in ["verified.json", "trial.json"]:
        write(folder / k, read(OUT / k))
    source = (OUT.with_name("room807") / "framed/views.js").read_text("utf8")
    source = source.replace(
        "wheel||cross?[0,0,4]:[1.38,.44,3.8]", "wheel||cross?[0,0,4]:[2.2,.56,3.4]"
    )
    (folder / "views.js").write_text(source, "utf8")
    # Center on both the trailing point at entry and the forward reach at impact.
    hammer_z, banner_z = (0.245, 0.245) if TAG == "809c" else (0.46, 0.58)
    movie.PLAN = [
        ("atk_sword_2h_sweep", "大劍　踏步橫掃", 2.30, 1.03, 0.30),
        ("atk_sword_2h_front", "大劍　正面縱劈", 1.86, 1.42, 0.75),
        ("atk_dash", "重錘　衝刺橫掃", 2.82, 1.06, hammer_z),
        ("atk_axe_2h_dash", "長斧　衝刺橫掃", 2.64, 1.06, hammer_z),
        ("atk_banner_2h_dash", "軍旗　衝刺橫掃", 3.38, 1.10, banner_z),
        ("atk_spear_2h_front", "長槍　弓步突刺", 2.10, 0.96, 1.05),
        ("atk_spear_2h_dash", "長槍　衝刺突刺", 3.32, 1.04, 0.64),
        ("atk_sword_shield_guard_sweep", "劍盾　弓步橫掃", 1.92, 1.02, 0.58),
        ("atk_dash_r", "雙持　衝刺交錯斬", 2.63, 1.03, 0.46),
        ("atk_dual_flurry", "雙持　舞空輪斬", 2.45, 1.94, 0.62),
        ("def_sword_2h_block", "大劍　胸前格擋", 1.69, 1.06, 0.40),
        ("def_dual_block", "雙持　胸前格擋", 1.72, 1.06, 0.41),
        ("def_ranged_line_block", "步槍　胸前格擋", 1.35, 1.03, 0.19),
        ("def_bow_line_block", "長弓　胸前格擋", 1.52, 1.09, 0.21),
    ]
    if TAG == "809c":
        movie.PLAN.extend(
            [
                ("adv_sword_shield_guard_roll", "劍盾　側翻閃避", 1.93, 1.00, 0.65),
                ("adv_axe_1h_roll", "斧盾　側翻閃避", 1.93, 1.00, 0.65),
            ]
        )
    # Older dash IDs include an axe alias named axe_hammer. Validate the
    # take against its actual prop and localized title before encoding.
    rows = {r["clip"]: r for r in read(OUT / "trial.json")}
    held = {
        "大劍": "sword",
        "重錘": "hammer",
        "長斧": "axe",
        "軍旗": "banner",
        "長槍": "spear",
        "劍盾": "sword",
        "雙持": "right",
        "步槍": "rifle",
        "長弓": "bow",
        "斧盾": "axe",
    }
    for suffix, title, *_ in movie.PLAN:
        row = rows["chr_" + suffix]
        assert row["held"] == held[title.split()[0]], (title, row["label"])
    movie.OUT, movie.STAGE, movie.META, movie.URL, movie.ENTRY = (
        folder,
        STAGE,
        META,
        URL,
        ENTRY,
    )
    movie.REV = TAG.upper()
    movie.__file__ = str(folder / "views.py")
    movie.film()


def worker():
    verify()
    for task in os.environ["TASKS809"].split(","):
        monitor.log("Start", task)
        if task == "film":
            film()
        else:
            r = subprocess.run(
                ["node", str(HERE / "motion809_check.cjs"), "live", *task.split("+")],
                timeout=404,
            )
            if r.returncode not in [0, 2]:
                raise RuntimeError(r.returncode)
            log = max(
                OUT.glob("live-*/timing.json"), key=lambda p: p.stat().st_mtime_ns
            )
            monitor.log(log.parent.name, read(log)["summary"])
        monitor.log("Completed", task)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        os.environ["TASKS809"] = ",".join(sys.argv[1:] or ["film"])
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
