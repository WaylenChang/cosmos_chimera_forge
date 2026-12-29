"""Serial CDP review with per-run receipts. Use a single existing Chrome session."""

import os
import sys
import json
from motion802_stage import STAGE, OUT, META, URL, ENTRY, m, read, write, Before, REV
import motion797_bench as bench
from measure328 import run

monitor = bench.monitor
monitor.__file__ = __file__
log = monitor.log


def parity():
    def edit(code, probe, out):
        replacement = probe.replace(
            "[['climb_move',12],['run',6],['walk',3]]",
            "[['atk_sword_2h_front',42],['atk_sword_2h_whirlwind_loop',54]]",
        )
        replacement = replacement.replace(
            "selectMotion(keys.get('chr_'+name));",
            "window.freeze=true;const box=$('combat794-actions');box.value='chr_'+name;box.dispatchEvent(new Event('change',{bubbles:true}));window.freeze=false;clock=0;yaw=.74;pitch=.025;zoom=.74;",
        )
        assert "whirlwind_loop" in replacement and json.dumps(probe) in code
        return code.replace(json.dumps(probe), json.dumps(replacement)).replace(
            "climb_move", "atk_sword_2h_front"
        )

    pair = []
    for stage in (Before.STAGE, STAGE):
        log("Comparing rendered control poses", stage.name)
        path = run(True, True, stage, False, edit)
        pair.append((path, read(path / "result.json")))
    (a, x), (b, y) = pair
    report = dict(
        control=a.name,
        trial=b.name,
        ticks=len(x["snapshots"]),
        images=len(x["images"]),
        geometry=x["snapshots"] == y["snapshots"],
        pixels=x["images"] == y["images"],
    )
    write(OUT / "parity-camera.json", report)
    log(report)
    assert report["ticks"] == 98 and report["geometry"]


def film():
    import motion798_film as movie

    movie.PLAN = [
        ("adv_axe_hammer_2h_run", "重錘　後拖奔跑", 1.48, 1.02, -0.18),
        ("adv_sword_2h_jump", "大劍　持武跳躍", 1.58, 1.08, 0.24),
        ("adv_spear_2h_run", "長槍　向前奔跑", 1.65, 0.95, 0.4),
        ("atk_spear_2h_whirlwind", "長槍　瘋狂突刺", 1.99, 0.96, 0.67),
        ("atk_sword_1h_front", "單手劍　直劈", 1.30, 1.02, 0.35),
        ("atk_sword_shield_guard_sweep", "劍盾　橫掃", 1.52, 0.99, 0.22),
        ("atk_melee_sweep_r", "雙持　左右橫切", 1.52, 0.99, 0.22, "sword", "sword"),
        ("atk_sword_1h_charged_spin", "單手劍　蓄力迴旋斬", 1.68, 0.96, 0),
        ("atk_dual_spin", "雙持　蓄力迴旋斬", 1.68, 0.96, 0, "sword", "sword"),
        ("atk_dual_flurry", "雙持　舞空輪斬", 1.86, 1.33, 0.68, "hammer", "sword"),
        ("atk_sword_2h_dash", "大劍　衝刺橫掃", 2.36, 1.05, 0.42),
        ("atk_sword_shield_guard_dash", "劍盾　衝刺橫掃", 2.20, 1.05, 0.42),
        ("atk_dash_r", "雙持　衝刺 X 字斬", 2.15, 1.05, 0.42, "sword", "sword"),
        ("atk_spear_2h_dash", "長槍　衝刺突刺", 2.52, 1.04, 0.65),
        ("atk_axe_hammer_2h_jump", "重錘　空中重擊", 1.98, 1.4, 0.45),
        ("atk_sword_shield_guard_jump", "劍盾　跳躍下劈", 1.79, 1.32, 0.5),
        ("atk_dual_jump", "雙持　跳躍重擊", 1.78, 1.32, 0.48, "sword", "sword"),
        ("atk_sword_2h_roll", "大劍　前翻重擊", 2.26, 1.09, 0.54),
        ("atk_axe_1h_roll", "斧盾　前滾直劈", 2.14, 1.09, 0.54),
        ("atk_dual_roll", "雙持　前翻直劈", 2.12, 1.09, 0.54, "sword", "sword"),
    ]
    log("Recording", len(movie.PLAN), "fixed-step actions")
    movie.film()
    log("Reel verified", REV)


def work():
    m.room.verify(STAGE, True, read(META), URL, ENTRY)
    for action in os.environ.get("AGC_TESTS", "parity smoke film").split():
        if action == "parity":
            parity()
        elif action == "camera":
            from motion802_cameras import moving

            log("Following the seven traveling attacks")
            moving()
            log("Camera pass complete")
        elif action == "film":
            film()
        elif action in ("smoke", "switch"):
            import motion798_switch as controls

            log("Testing weapon menu", action)
            controls.check(action == "switch")
            log("Menu checks finished")
        else:
            bench.bench(action)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        work()
    else:
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
