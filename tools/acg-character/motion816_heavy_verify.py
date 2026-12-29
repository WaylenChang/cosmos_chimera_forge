"""Paired heavy motion measurements on the isolated 816 edit buffer."""

from motion816_stage import Study, HOME, write
from motion816_heavy import apply, geometry, saved, grips, h, np, matrix
from motion814_heavy import check, point
from motion815_heavy import Scan
import sys


def audit():
    s = Study()
    apply(s)
    print(len(s.edits), "edits", flush=True)
    results = {}
    for k, q in s.edits.items():
        stem = s.menu[k]["stem"]
        v = geometry()[stem]
        q0 = s.read(k)
        before, after = [check(p, dict(clip=k), v, saved(stem)) for p in (q0, q)]
        r = results[k] = dict(before=before, after=after)
        ev = s.clips[k]["extras"].get("events30", [])
        if k in s.routes:
            route = s.routes[k]
            parent = route["from"]
            free = s.edits[parent] if parent in s.edits else s.read(parent)
            n = 4 * route["tick"] + 1
            o = 4 * route["offset"]
            e = max(
                float(
                    np.max(
                        abs(
                            (matrix(q[b][:n]) - matrix(free[b][o : o + n]))
                            if b[0].isupper()
                            else (q[b][:n] - free[b][o : o + n])
                        )
                    )
                )
                for b in q
                if b != "time"
            )
            assert e < 1e-5, (k, e)
            r.update(prefix_error=e)
        if ev:
            i = 4 * ev[0]
            held = s.track(k)["held"]
            tip = point(dict(held=held), v)
            for name, p in (("before", q0), ("after", q)):
                rel = p["origin"] + p["rotation"] @ tip - p["hip"]
                r[name]["velocity_mps"] = (15 * (rel[i + 4] - rel[i - 4])).tolist()
                r[name]["stations_at_event_mm"] = {
                    side: float(x[i, 1] * 1000) for side, (x, _) in grips(p).items()
                }
        print(
            k,
            *(round(t["worst"][1], 1) for t in (before, after)),
            round(after["floor_mm"], 2),
            round(max(a["wrist_deg"] for a in after["grips"].values()), 1),
            flush=True,
        )
    out = HOME / "heavy" / (sys.argv[1] + ".json")
    assert not out.exists()
    write(out, results)
    if "--skin" not in sys.argv:
        return
    for stem in (
        "axe_hammer_2h",
        "banner_2h",
        "axe_2h",
        "sword_2h",
        "staff_2h",
        "spear_2h",
        "scythe",
    ):
        if stem not in ("axe_hammer_2h", "banner_2h"):
            continue
        k = "chr_atk_" + stem + "_rise"
        cam = s.menu[k]["camera"]
        h.kit = {cam: s.kit(cam)}
        probe = Scan(s.d, s.a, dict(held=s.track(k)["held"], camera=cam))
        for k, q in s.edits.items():
            if s.menu[k]["stem"] != stem:
                continue
            if k not in (
                "chr_atk_axe_hammer_2h_rise",
                "chr_adv_axe_hammer_2h_roll_forward",
                "chr_adv_banner_2h_roll_forward",
                "chr_adv_banner_2h_roll_right",
                "chr_atk_banner_2h_roll_backward",
                "chr_atk_axe_hammer_2h_jump_right",
            ):
                continue
            if "roll_backward" in k:
                ticks = [14.75, 21, 21.25, 27, 33, 41, 46]
            elif (
                "roll_forward" in k or k.endswith("_roll") and k.startswith("chr_atk_")
            ):
                ticks = [16, 22, 28, 33, 33.25, 36]
            elif "_roll" in k:
                ticks = (
                    [14.75, 15, 18, 24, 27, 31]
                    if k.startswith("chr_adv_")
                    else [42, 50, 52]
                )
            elif "_jump" in k:
                ticks = [23, 26, 26.5, 30, 36, 43]
            else:
                ticks = [22, 25.5, 26, 29, 32, 35, 42]
            r = results[k]
            r["ticks"] = ticks
            for name, p in (("after", q), ("before", s.read(k))):
                r[name]["screen"] = probe.audit(p, (np.array(ticks) * 4).astype(int))
            print(k, r["before"]["screen"], r["after"]["screen"], flush=True)
            write(out, results)


if __name__ == "__main__":
    audit()
