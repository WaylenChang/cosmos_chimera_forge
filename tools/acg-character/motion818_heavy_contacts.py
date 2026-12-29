from motion817_stage import c, STAGE, HOME, write
from motion818_heavy import apply, h, AXES, np
from motion815_heavy import Scan
import sys

s = c.Study(STAGE)
apply(s)
out = {}
for stem in AXES:
    for mode, ticks in (
        ("adv_roll_forward", [16, 22, 28, 33, 33.25, 36]),
        ("adv_roll_right", [14.75, 18, 24, 27, 33]),
        ("atk_front", [13, 14.75, 18, 35, 43, 45, 48, 50, 53, 55]),
        ("atk_sweep_l", [23, 27, 35, 50, 53]),
        ("atk_jump", [51, 55, 58]),
        ("atk_roll", [54, 58, 61]),
        ("atk_rise", [27, 35, 53]),
    ):
        if len(sys.argv) > 2 and mode not in sys.argv[2:]:
            continue
        k = "chr_" + mode[:4] + stem + mode[3:]
        cam = s.menu[k]["camera"]
        h.kit = {cam: s.kit(cam)}
        scan = Scan(s.d, s.a, dict(held=s.track(k)["held"], camera=cam))
        idx = (4 * np.array(ticks)).astype(int)
        out[k] = dict(
            ticks=ticks,
            before=scan.audit(s.read(k), idx),
            after=scan.audit(s.edits[k], idx),
        )
        print(k, out[k], flush=True)
        write(HOME.with_name("motion818") / "heavy" / (sys.argv[1] + ".json"), out)
