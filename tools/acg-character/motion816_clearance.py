"""Guide the butt of a long weapon around the loaded legs in a roll."""

from motion816_stage import Study, HOME, STAGE, write, np
from motion816_heavy import h, geometry, solve, grips, phase, arms, ease, local, bend
from motion815_heavy import rot, Scan, saved
from motion814_heavy import check
import sys


def adjust(q, stem, part, variant=0):
    t = phase(q)
    u = 48 - t if part == "roll_backward" else t
    mat = q["rotation"]
    center = sum(w for a, e, w in arms(q).values()) * 0.5
    if part == "roll_right":
        span = ease(u, 7, 15) * (1 - ease(u, 26, 38))
        pitch, yaw, forward, along, side = [
            (-25, 6, 0.096, 0.06, 0.03),
            (-21, 14, 0.12, 0.035, 0.065),
            (-17, 18, 0.12, 0.07, 0.05),
            (-25, 20, 0.085, 0.05, 0.08),
        ][variant]
    elif stem == "banner_2h":
        span = ease(u, 9, 16) * (1 - ease(u, 29, 40))
        pitch, yaw, forward, along, side = [
            (-27, 0, 0.105, 0.055, 0),
            (-35, -10, 0.09, 0.045, 0),
            (-33, -14, 0.11, 0.04, -0.01),
            (-29, 12, 0.13, 0.02, 0.02),
        ][variant]
    else:
        span = ease(u, 27, 33) * (1 - ease(u, 34, 40))
        pitch, yaw, forward, along, side = [
            (-15, 0, 0.04, 0.11, 0.0),
            (-5, 0, 0.0, 0.15, 0.0),
            (-20, 0, -0.015, 0.095, 0.0),
            (0, 0, 0.0, 0.18, 0),
        ][variant]
    M = mat @ rot("x", span * pitch) @ rot("z", span * yaw)
    center = center + (mat @ np.array([side, along, forward])) * span[:, None]
    solve(q, M, center, grips(q), span > 0, geometry()[stem], cap=0.369)
    return q


def refine(q, stem, part):
    if stem == "banner_2h":
        assert part in ("roll_forward", "roll_backward")
        adjust(q, stem, part, 1)
        a, b = (8, 41) if part == "roll_forward" else (7, 40)
        local(q, stem, a, b, 5, geometry()[stem])
        bend(q, a, b, 0.81)
    else:
        adjust(q, stem, part, 2)
    return q


def apply(s):
    h.b = h.source.b = s.b
    for stem, part in (
        ("banner_2h", "roll_forward"),
        ("banner_2h", "roll_backward"),
        ("axe_hammer_2h", "roll_forward"),
    ):
        free = "chr_adv_" + stem + "_" + part
        atk = "chr_atk_" + stem + "_" + ("roll" if part == "roll_forward" else part)
        for name in (free, atk):
            if name == atk and stem == "axe_hammer_2h":
                continue
            q = s.edits[name]
            refine(q, stem, part)
        if stem == "banner_2h":
            from motion816_heavy import BONES

            for name in (*BONES, "rotation", "origin"):
                s.edits[atk][name][:85] = s.edits[free][name][:85]


def study():
    s = Study(STAGE)
    h.b = h.source.b = s.b
    rec = {}
    for stem, part, ticks in [
        (
            "banner_2h",
            "roll_forward",
            [8, 12, 16, 19, 22, 25, 28, 30, 33, 33.25, 36, 39],
        ),
        (
            "banner_2h",
            "roll_backward",
            [13, 14.75, 16, 18, 21, 21.25, 25, 27, 30, 33, 35, 38],
        ),
        (
            "banner_2h",
            "roll_right",
            [10, 13, 14.75, 15, 16, 18, 21, 24, 27, 29, 31, 34, 36],
        ),
        ("axe_hammer_2h", "roll_forward", [28, 30, 31, 32, 33, 33.25, 34, 35, 36, 38]),
    ]:
        k = "chr_adv_" + stem + "_" + part
        cam = s.menu[k]["camera"]
        h.kit = {cam: s.kit(cam)}
        scan = Scan(s.d, s.a, dict(held=s.track(k)["held"], camera=cam))
        rec[k] = []
        for v in [-1, 0, 1, 2, 3]:
            q = s.read(k)
            if v >= 0:
                adjust(q, stem, part, v)
            info = check(q, dict(clip=k), geometry()[stem], saved(stem))
            info["screen"] = scan.audit(q, (np.array(ticks) * 4).astype(int))
            rec[k].append(info)
            print(
                k,
                v,
                round(info["floor_mm"], 1),
                round(info["worst"][1], 1),
                *[round(g["wrist_deg"]) for g in info["grips"].values()],
                info["screen"],
                flush=True,
            )
        write(HOME / "heavy" / ("clearance" + sys.argv[1] + ".json"), rec)


if __name__ == "__main__":
    study()
