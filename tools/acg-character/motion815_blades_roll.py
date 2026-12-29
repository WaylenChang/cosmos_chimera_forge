"""Lift the trailing side-roll tools by rotating intact arm chains at the shoulder."""

import numpy as np
from motion797_travel import matrix, quat, tr, rot
from motion810_blades import world


def correct(q, stem, b):
    if stem not in {
        "dual",
        "sword_shield_guard",
        "axe_1h",
        "sword_1h",
        "dagger_wand_1h",
    }:
        return q
    if q["hip"][72, 0] >= q["hip"][0, 0]:
        return q
    W = world(q, b)
    t = np.arange(len(q["time"])) / 4

    def ease(a, z):
        x = np.clip((t - a) / (z - a), 0, 1)
        return x * x * x * (10 + x * (-15 + 6 * x))

    def apply(side, D, w):
        key = side + "UpperArm"
        axis = W[side + "Shoulder"][0]
        new = quat(tr(axis) @ D @ axis @ matrix(q[key]))
        q[key] = np.where((w > 0)[:, None], new, q[key])

    # A rightward inversion brings the main blade low before the second hand.
    # The two pulses extend beyond minimum clearance to avoid a wrist flick.
    w = ease(8, 15) - ease(18, 24)
    amount = 36 if stem == "dual" else 11
    apply("Right", rot("x", -amount * w), w)
    w = ease(21, 27) - ease(30, 36)
    if stem == "dual":
        apply("Left", rot("x", -42 * w), w)
    elif stem in ("axe_1h", "sword_shield_guard"):
        apply("Left", rot("z", -44 * w) @ rot("x", -17 * w), w)
    return q


def audit():
    from functools import lru_cache
    from motion815_verify import (
        groups,
        catalog,
        m,
        STAGE,
        profile,
        pose,
        read,
        OUT,
        write,
        hull,
    )
    import json

    js = (STAGE / "studio.js").read_text("utf8")
    menu = catalog(js, "combat794")[2]
    kit = lru_cache(None)(lambda cam: groups(js, cam))
    _, d, get = m.read(STAGE / m.MODEL)
    b = profile(d, get)
    clips = {c["name"]: c for c in d["animations"]}
    dual = catalog(js, "paired794")[2]
    single = json.JSONDecoder().raw_decode(js.split("shield794=", 1)[1])[0]
    routes = read(OUT / "routes.json")
    seen = {}
    report = {}
    for key, row in menu.items():
        if (
            row["family"] not in ("shield", "dual")
            or row.get("mode") != "roll"
            or row.get("direction") not in ("left", "right")
        ):
            continue
        q = pose(d, get, clips[key])
        trk = kit(row["camera"])["tracks"][key]
        old = world(q, b)
        if STAGE.name == "motion815c":
            correct(q, row["stem"], b)
        seen[key] = q
        W = world(q, b)
        rec = report[key] = {}
        for side, p in (("Right", ""), ("Left", "left_")):
            if p + "mount" not in trk:
                continue
            if side == "Left" and row["stem"] in ("sword_1h", "dagger_wand_1h"):
                continue
            M = np.array(trk[p + "mount"]).reshape(4, 4).T
            if row["family"] == "dual":
                models = {k: v[side.lower()] for k, v in dual.items()}
            elif side == "Left":
                models = {"shield": kit(530)["parts"]["shield"]}
            elif row["stem"] in ("sword_1h", "sword_shield_guard"):
                models = {"sword": kit(548)["parts"]["sword"], **single}
            else:
                models = {
                    trk["held"]: kit({"axe": 530, "dagger": 605}[trk["held"]])["parts"][
                        trk["held"]
                    ]
                }
            for name, x in models.items():
                v = hull(x)

                def floor(world_pose):
                    R, P = world_pose[side + "Hand"]
                    A = R @ M[:3, :3]
                    origin = P + R @ M[:3, 3]
                    return float(1000 * (origin[:, 1] + (A[:, 1] @ v.T).min(1)).min())

                before, after = floor(old), floor(W)
                rec[side + "_" + name] = [before, after]
                if after < 0:
                    print(key, side, name, before, after)
    for k, q in seen.items():
        if k in routes:
            s = routes[k]
            n = 4 * s["tick"] + 1
            for name, v in q.items():
                assert np.allclose(
                    v[:n], seen[s["from"]][name][:n], atol=1e-6, rtol=0
                ), (k, name)
    vals = [v for rec in report.values() for v in rec.values()]
    print(len(report), "clips", len(vals), "hand/head checks", np.min(vals, axis=0))
    write(OUT.parent / "blades" / ("roll_" + STAGE.name + ".json"), report)
    assert min(v[1] for v in vals) > 0


if __name__ == "__main__":
    audit()
