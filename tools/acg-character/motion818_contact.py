"""Target high knees, counterweight turns and weapon clearance at the original cuts."""

from motion818_stage import c, STAGE, OUT, write, base
from motion817_carry import h, np
from motion815_heavy import Scan


def run():
    b = c.Study(STAGE)
    a = c.Study(base.STAGE)
    h.b = h.source.b = b.b
    rows = {}
    for stem in (
        "axe_hammer_2h",
        "axe_2h",
        "sword_2h",
        "staff_2h",
        "scythe",
        "banner_2h",
        "spear_2h",
    ):
        test = {
            "adv_{}_run": [6, 17, 25, 34, 46, 55],
            "adv_{}_walk": [13, 29],
            "adv_{}_idle": [24],
            "adv_{}_sneak": [11],
        }
        if stem in ("axe_2h", "axe_hammer_2h"):
            test.update(
                {
                    "adv_{}_roll_forward": [22, 24, 27, 28, 33, 33.25],
                    "adv_{}_roll_right": [22, 24, 26, 27, 28],
                    "atk_{}_front": [35, 43, 46, 50, 56],
                    "atk_{}_sweep_l": [15, 25, 32, 35, 51],
                }
            )
        if stem == "banner_2h":
            test.update(
                {
                    "atk_{}_jump": [23.75, 24, 24.25, 24.5, 24.75, 25],
                    "adv_{}_roll_right": [15, 24, 27],
                }
            )
        if stem == "sword_2h":
            test["atk_{}_sweep_l"] = [6, 8, 10, 12, 14, 16, 20, 25]
        scan = None
        for key, ticks in test.items():
            k = "chr_" + key.format(stem)
            if scan is None:
                cam = b.menu[k]["camera"]
                h.kit = {cam: b.kit(cam)}
                scan = Scan(b.d, b.a, dict(held=b.track(k)["held"], camera=cam))
            idx = (np.array(ticks) * 4).astype(int)
            new = scan.audit(b.read(k), idx)
            # Compare any flagged poses with the exact original sample.
            old = scan.audit(a.read(k), idx) if new or "roll" in k else None
            rows[k] = dict(
                ticks=ticks,
                before=old,
                after=new,
                added=sorted(set(new) - set(old or {})),
            )
            print(k, len(ticks), str(new)[:190], flush=True)
            write(OUT / "contact.json", rows)
    print("Samples", sum(len(r["ticks"]) for r in rows.values()))


if __name__ == "__main__":
    run()
