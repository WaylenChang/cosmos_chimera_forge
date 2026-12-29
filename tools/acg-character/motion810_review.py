"""Serial browser work in one existing profile. Log every attempt, keep misses."""

import os
import sys
import subprocess
from pathlib import Path
from motion810_stage import STAGE, OUT, TAG, META, URL, ENTRY, verify, read, write, src
import motion794_review as monitor

HERE = Path(__file__).resolve().parent
monitor.OUT, monitor.LOG, monitor.__file__ = OUT, OUT / "review.log", __file__


def film(*, spear_only=False):
    import motion798_film as movie

    folder = OUT / ("review-spear" if spear_only else "review")
    folder.mkdir(exist_ok=True)
    for name in ("trial.json", "verified.json"):
        write(folder / name, read(OUT / name))
    source = (src.OUT / "review/views.js").read_text("utf8")
    # Track world travel on the runs. Keep the fixed side view for the wheel.
    source = source.replace(
        "const center=new THREE.Vector3(0,row.height,row.depth).applyMatrix4(v.clone.matrixWorld);",
        """const track=row.mode==='run'?new THREE.Vector3().setFromMatrixPosition(v.bones.get('Hips').matrixWorld).applyMatrix4(v.clone.matrixWorld.clone().invert()).z:0;
     const center=new THREE.Vector3(0,row.height,row.depth+track).applyMatrix4(v.clone.matrixWorld);""",
    )
    (folder / "views.js").write_text(source, "utf8")
    movie.PLAN = [
        ("adv_sword_2h_run", "大劍　持武奔跑", 1.55, 0.93, -0.42),
        ("adv_axe_hammer_2h_run", "大槌　持武奔跑", 1.40, 0.94, -0.28),
        ("atk_sword_2h_front", "大劍　縱劈", 2.01, 1.37, 0.60),
        ("atk_axe_hammer_2h_front", "大槌　馬步縱劈", 1.96, 1.31, 0.36),
        ("atk_axe_2h_front", "大斧　馬步縱劈", 2.02, 1.31, 0.36),
        ("atk_sword_2h_sweep", "大劍　橫掃", 2.37, 1.08, 0.22),
        ("atk_sword_2h_whirlwind", "大劍　旋風斬", 2.41, 1.1, 0),
        ("atk_dual_flurry", "雙持　舞空輪斬", 2.51, 1.9, 0.62),
        ("atk_sword_shield_guard_sweep", "劍盾　橫掃", 2.04, 1.05, 0.47),
        ("def_sword_2h_block", "大劍　胸前格擋", 1.82, 1.08, 0.50),
        ("def_dual_block", "雙持　胸前格擋", 1.53, 1.05, 0.25, "twin", "twin"),
        ("def_spear_2h_block", "長槍　胸前格擋", 1.99, 1.08, 0.39),
        ("def_bow_line_block", "長弓　胸前格擋", 1.60, 1.1, 0.22),
    ]
    if TAG == "810f":
        movie.PLAN.insert(2, ("adv_spear_2h_run", "長槍　持武奔跑", 2.12, 0.98, 0.69))
        movie.PLAN.insert(11, ("def_sword_2h_parry", "大劍　撥擋", 1.86, 1.08, 0.50))
    if spear_only:
        movie.PLAN = [row for row in movie.PLAN if row[0] == "adv_spear_2h_run"]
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
    for task in os.environ["TASKS810"].split(","):
        monitor.log("Start", task)
        if task == "verify":
            from motion810_verify import check

            check()
            from motion810_grips import audit

            audit(TAG)
        elif task == "spear-view":
            film(spear_only=True)
        elif task == "film":
            film()
            subprocess.run(
                [
                    sys.executable,
                    "-X",
                    "utf8",
                    "-B",
                    str(HERE / "motion810_film_check.py"),
                ],
                check=True,
                timeout=120,
            )
        else:
            verify()
            mode = "control" if task == "control" else "live"
            before = set(OUT.glob(mode + "-*/timing.json"))
            r = subprocess.run(
                ["node", str(HERE / "motion810_check.cjs"), mode, *task.split("+")],
                timeout=399,
            )
            if r.returncode not in (0, 2):
                raise RuntimeError(r.returncode)
            (path,) = set(OUT.glob(mode + "-*/timing.json")) - before
            monitor.log(path.parent.name, read(path)["summary"])
            from motion810_timing import report

            report(TAG)
        monitor.log("Completed", task)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        os.environ["TASKS810"] = ",".join(
            sys.argv[1:]
            or [
                "verify",
                "正前方斬擊+縱劈與馬步+雙持舞空輪斬+格擋中線+持武步伐",
                "film",
            ]
        )
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
