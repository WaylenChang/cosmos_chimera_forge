from motion816_stage import Study, STAGE
from motion817_heavy import apply as base
from motion817_heavy_lift import apply
from motion817_heavy import np, h, hull, grips
from motion814_heavy import check
from motion815_heavy import saved, Scan
from motion816_stage import HOME, write
import sys

s = Study(STAGE)
base(s)
apply(s)

out = {}
for k, q in s.edits.items():
    stem = s.menu[k]["stem"]
    if not (
        k == "chr_adv_axe_2h_roll_forward"
        or k.startswith("chr_atk_")
        and k.endswith(("_front", "_jump", "_roll", "_burst"))
    ):
        continue
    cam = s.menu[k]["camera"]
    held = s.track(k)["held"]
    h.kit = {cam: s.kit(cam)}
    v = hull(s.kit(cam)["parts"][held])
    x = check(q, dict(clip=k), v, saved(stem))
    a = out[k] = dict(
        floor_mm=x["floor_mm"],
        wrist_deg=max(z["wrist_deg"] for z in x["grips"].values()),
        joint_step=x["worst"],
    )
    ticks = [16, 22, 28, 33, 33.25, 36]
    if k.startswith("chr_atk_"):
        e = s.clips[k]["extras"]["events30"][0]
        j = 4 * np.arange(e + 8, e + 24)
        a["recovery_floor_mm"] = (h.elevation(q, v)[j] * 1000).round(2).tolist()
        a["recovery_right_mm"] = (grips(q)["Right"][0][j, 1] * 1000).round(2).tolist()
        ticks = [e + 10, e + 13, e + 15, e + 18, e + 20]
        if k.endswith("_front"):
            ticks = [13, 14.75, 18] + ticks
    if "--skin" in sys.argv and not k.startswith("chr_atk_melee_"):
        a["ticks"] = ticks
        probe = Scan(s.d, s.a, dict(held=held, camera=cam))
        a["skin"] = probe.audit(q, (4 * np.array(ticks)).astype(int))
    print(k, a, flush=True)
write(HOME.with_name("motion817") / "heavy" / (sys.argv[1] + ".json"), out)
