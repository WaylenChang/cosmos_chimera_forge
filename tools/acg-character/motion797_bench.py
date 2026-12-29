"""Serial, unattended 1x timing and control parity against the 796 mount."""

import os
import sys
import json
from motion797_stage import m, STAGE, Prev, OUT, META, URL, ENTRY, read, write
import motion794_review as monitor
from time415 import measure
from measure328 import run

monitor.OUT = OUT
monitor.LOG = OUT / "review.log"
monitor.__file__ = __file__
log = monitor.log


def bench(clip):
    log("1x 96 warmup", clip)
    duration = int(os.environ.get("AGC_TEST_MS", "20000"))
    assert duration >= 20000
    folder = measure(STAGE, clip, duration, 96)
    r = read(folder / "timing415.json")
    s = read(folder / "result.json")
    marks = s["marks"]
    assert r["served"] == read(folder / "served.json")
    for name, digest in r["served"].items():
        assert read(META)["inputs"][name.replace("-astra_fit", "")] == digest
    r.update(
        late=sum(b["now"] - a["now"] > 2000 / 30 for a, b in zip(marks, marks[1:])),
        workers={k: end["done"] - s["start"][k]["done"] for k, end in s["end"].items()},
    )
    write(OUT / (folder.name + ".json"), r)
    log("1x result", r)


def parity():
    def edit(code, probe, out):
        old = json.dumps(probe)
        new = probe.replace(
            "[['climb_move',12],['run',6],['walk',3]]",
            "[['atk_sword_2h_front',42],['atk_sword_shield_guard_sweep',27]]",
        )
        new = new.replace(
            "selectMotion(keys.get('chr_'+name));",
            "window.freeze=true;const box=$('combat794-actions');box.value='chr_'+name;box.dispatchEvent(new Event('change',{bubbles:true}));window.freeze=false;clock=0;yaw=.74;pitch=.025;zoom=.74;",
        )
        assert old in code and "atk_sword_2h_front" in new
        return code.replace(old, json.dumps(new)).replace(
            "climb_move", "atk_sword_2h_front"
        )

    records = []
    for room in (Prev.STAGE, STAGE):
        log("Matching control ticks", room.name)
        p = run(True, True, room, False, edit)
        records.append((p, read(p / "result.json")))
    (a, x), (b, y) = records
    receipt = dict(
        control=a.name,
        trial=b.name,
        ticks=len(x["snapshots"]),
        images=len(x["images"]),
        geometry=x["snapshots"] == y["snapshots"],
        pixels=x["images"] == y["images"],
    )
    write(OUT / "parity-camera.json", receipt)
    log("Control", receipt)


def work():
    m.room.verify(STAGE, True, read(META), URL, ENTRY)
    for action in os.environ.get(
        "AGC_TESTS", "atk_sword_2h_whirlwind_loop parity"
    ).split():
        if action == "parity":
            parity()
        elif action in ("switch", "smoke"):
            log("Testing selectors", action)
            from motion798_switch import check

            check(action == "switch")
        elif action == "film":
            log("Two-view fixed-step capture")
            from motion798_film import film

            film()
        else:
            bench(action)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        work()
    else:
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
