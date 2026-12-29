"""Short serial evaluations on the shared Chrome. Log worker progress and alert on failure."""

import os
import sys
import subprocess
from pathlib import Path
from unittest.mock import patch

from motion807_stage import (
    STAGE,
    URL,
    OUT,
    HERE,
    ENTRY,
    Before,
    read,
    verify,
)
import motion794_review as monitor

monitor.OUT = OUT
monitor.LOG = OUT / "review.log"
monitor.__file__ = __file__
log = monitor.log


def film():
    import motion798_film as movie

    # The side view shows the forward direction of the airborne roll.
    script = Path(movie.__file__).with_suffix(".js").read_text("utf8")
    script = script.replace("wheel?[0,4,0]:spin?", "wheel?[-4,.03,0]:spin?").replace(
        "wheel?'俯視':'側面'", "'側面'"
    )
    script = script.replace("row.right||'twin'", "row.right||'sword'").replace(
        "row.left||'twin'", "row.left||'sword'"
    )
    # Compose in actor coordinates, independent of the room orbit on entry.
    # The square cut must retain the specified radius in a tall viewport.
    from motion807_stage import once
    from shutil import copyfile

    script = once(
        script,
        "const a=radius*canvas.width/canvas.height;",
        "const pitch=radius/Math.min(canvas.width,canvas.height),a=pitch*canvas.width,h=pitch*canvas.height;",
    )
    script = once(script, "-a,a,radius,-radius", "-a,a,h,-h")
    script = once(
        script,
        "cam.position.set(...dir).add(at);",
        "cam.position.set(...dir).applyQuaternion(v.clone.getWorldQuaternion(new THREE.Quaternion())).add(at);",
    )
    script = once(script, "spin?[4,.03,0]", "spin?[-4,.03,0]")
    framed = OUT / "framed"
    framed.mkdir(exist_ok=True)
    for name in ("verified.json", "trial.json"):
        copyfile(OUT / name, framed / name)
    (framed / "views.js").write_text(script, encoding="utf8")
    movie.OUT = framed
    movie.STAGE, movie.META, movie.URL = STAGE, STAGE / "807.json", URL
    movie.ENTRY = ENTRY
    movie.__file__ = str(framed / "views.py")
    movie.PLAN = [
        ("adv_sword_2h_walk", "大劍　拖地前行", 1.54, 0.9, -0.24),
        ("adv_axe_hammer_2h_run", "重錘　負重奔跑", 1.65, 0.94, -0.12),
        ("atk_axe_2h_sweep", "長斧　滑握橫掃", 1.96, 1.02, 0.23),
        ("atk_axe_hammer_2h_front", "重錘　馬步縱劈", 1.92, 1.1, 0.32),
        ("atk_spear_2h_dash", "長槍　衝刺突刺", 2.88, 1.0, 0.34),
        ("atk_sword_2h_whirlwind", "大劍　旋風斬", 2.05, 1.04, 0),
        ("adv_unarmed_run", "徒手　全速衝刺", 1.17, 0.85, 0.12),
        ("def_unarmed_parry", "徒手　撥擋", 1.15, 0.86, 0.08),
        ("hit_unarmed_side", "徒手　左肩受擊", 1.15, 0.86, 0.08),
        ("adv_dagger_wand_1h_run", "短刃　全速衝刺", 1.16, 0.91, 0.16),
        ("atk_sword_shield_guard_dash", "劍盾　衝刺橫掃", 2.42, 1.04, 0.25),
        ("atk_sword_shield_guard_jump", "劍盾　跳躍縱劈", 1.85, 1.29, 0.51),
        ("atk_axe_1h_roll", "斧盾　翻滾縱劈", 2.36, 1.19, 0.25),
        ("def_sword_shield_guard_block", "劍盾　格擋反震", 1.26, 0.94, 0.2),
        ("hit_sword_shield_guard_side", "劍盾　左肩受擊", 1.33, 0.95, 0.12),
        ("atk_dash_r", "雙持　右起衝刺連斬", 2.24, 1.04, 0.27),
        ("atk_dual_flurry", "雙持　舞空輪斬", 2.32, 1.33, 0.55),
    ]
    movie.film()


def controls():
    import motion803_review as check

    # That legacy module shares its monitor and initializes it at import time.
    monitor.OUT, monitor.LOG, monitor.__file__ = OUT, OUT / "review.log", __file__

    # Include all new equipped options. Keep the original 803 selectors and idle restore.
    original = read(OUT / "trial.json")
    subset = [
        r
        for r in original
        if r["folder"].startswith("reactions")
        or r["clip"]
        in {
            "chr_adv_sword_2h_walk",
            "chr_atk_dual_flurry",
            "chr_atk_axe_hammer_2h_front",
            "chr_atk_sword_shield_guard_dash",
            "chr_atk_sword_shield_guard_roll",
            "chr_atk_spear_2h_dash",
            "chr_atk_banner_2h_dash",
            "chr_adv_dagger_wand_1h_run",
            "chr_adv_unarmed_run",
        }
    ]

    def focused(p):
        return subset if p == OUT / "trial.json" else read(p)

    with patch.multiple(check, STAGE=STAGE, OUT=OUT, read=focused, log=log):
        check.controls()


def parity():
    import motion803_review as check

    # That legacy module shares its monitor and initializes it at import time.
    monitor.OUT, monitor.LOG, monitor.__file__ = OUT, OUT / "review.log", __file__

    # Compare an unedited throw with the same history on the two full players.
    submit = check.run

    def compare(live, frozen, stage, strip, edit):
        def unchanged(code, probe, out):
            return (
                edit(code, probe, out)
                .replace("atk_sword_2h_front", "atk_spear_2h_ranged")
                .replace("atk_spear_2h_jump", "atk_banner_2h_ranged")
            )

        return submit(live, frozen, stage, strip, unchanged)

    with patch.multiple(
        check, Before=Before, STAGE=STAGE, OUT=OUT, run=compare, log=log
    ):
        check.parity()


def worker():
    verify()
    checks = {"film": film, "controls": controls, "parity": parity}
    for name in os.environ["AMEMORI807_CHECKS"].split(","):
        log("Start", name)
        if name in checks:
            checks[name]()
        else:
            mode = name if name in ("custom", "steps", "control") else "live"
            p = subprocess.run(
                ["node", str(HERE / "motion807_check.cjs"), mode, *name.split("+")],
                timeout=360,
            )
            if p.returncode not in (0, 2):
                raise RuntimeError((name, p.returncode))
            if mode in ("live", "control"):
                path = max(
                    OUT.glob(mode + "-*/timing.json"),
                    key=lambda p: p.stat().st_mtime_ns,
                )
                summary = read(path)["summary"]
                for entry in summary.get("tests", [summary]):
                    log(path.parent.name, entry)
                if not summary["pass"]:
                    log("Timing gate missed", name)
        log("Completed", name)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        os.environ["AMEMORI807_CHECKS"] = ",".join(
            sys.argv[1:] or ["controls", "custom", "parity", "film"]
        )
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
