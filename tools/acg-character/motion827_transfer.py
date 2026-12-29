"""Compare matched physical take samples and horizontal turn progress against 826C."""

import numpy as np
from motion822_body import world, matrix, norm, read_pose
from motion827_stage import c, base, STAGE, read, write, OUT, META
from motion826_arc import bearing
from motion825_arc import lower, shape
from motion822_body import sole, SIDES


def compare():
    a, b = c.Study(base.STAGE), c.Study(STAGE)
    res = {}
    rows = read(OUT / "reopened.json")["rows"]
    for k, v in read(OUT / "changes.json").items():
        plan = v["plan"]
        i = 4 * plan["event"]
        h = plan["height"]
        j = i + 4 * round(plan["land"])
        window = np.array(
            [-8, -6, -4, -2, -1, 0, 1, 2, 4, 8, 10, 11, 12, 13, 14, 16, 18, 20]
        )
        data = []
        for s in (a, b):
            q = read_pose(s, k)
            w = world(q, s.b)
            p = np.array(s.track(k)["pose"])
            p = p[:: (len(p) - 1) // (len(q["time"]) - 1)]
            M = matrix(p[:, 3:])
            tip = p[:, :3] + M[:, :, 1] * h
            sp = norm(np.gradient(tip, axis=0)) * 120
            y = lower(p[:, :3], M, shape(s, k)[0])
            hip = w["Hips"][1]
            hands = (w["LeftHand"][1] + w["RightHand"][1]) / 2
            key = i + 4 * window
            soleY = [sole(w, s.b, d).min(axis=1)[:, 1] for d in SIDES]
            metric = dict(
                speed=sp[key].round(3).tolist(),
                lift=(1000 * y[j + 4 * np.arange(9)]).round(2).tolist(),
                floor=float(np.min(soleY)),
                gap=float(np.min(soleY, axis=0)[i - 104 : i + 32].max()),
                lag={},
                yaw={},
            )
            for n, x in [
                ("foot", w["RightFoot"][0][:, :, 2]),
                ("hips", w["Hips"][0][:, :, 2]),
                ("chest", w["UpperChest"][0][:, :, 2]),
                ("hands", hands - hip),
                ("head", tip - hip),
            ]:
                yaw = np.degrees(bearing(x))
                metric["yaw"][n] = yaw[i + 4 * np.arange(-24, 2, 2)].round(2).tolist()
                start = i + round(4 * plan["start"])
                y0, y1 = yaw[start], yaw[i]
                metric["lag"][n] = round(
                    float(
                        np.argmax((yaw[start : i + 1] - y0) / (y1 - y0) > 0.5) * 0.25
                        + plan["start"]
                    ),
                    2,
                )
            data.append(metric)
        if plan["start"] == -30 and plan["right"]:
            order = data[1]["lag"]
            assert order["foot"] < order["hips"] < order["hands"], (k, order)
        if plan["start"] == -30 and not plan["right"]:
            assert (
                rows[k]["crest"]
                < rows[k]["wind"]
                < rows[k]["approach"]
                < rows[k]["hit"]
            ), k
        res[k] = dict(before=data[0], after=data[1])
        if k in [
            "chr_atk_" + stem + "_sweep_" + d
            for stem in ("sword_2h", "axe_hammer_2h")
            for d in "lr"
        ]:
            print(
                k[8:],
                *[
                    round(rows[k][n], 2)
                    for n in ("lead", "brace", "stride", "gain", "impact", "deviation")
                ],
            )
            for m in data:
                print(
                    m["speed"][:6], m["lift"][:6], m["lag"] if k.endswith("_r") else ""
                )
    write(OUT / "transfer.json", dict(ticks=window.tolist(), records=res))
    for n in ("floor", "gap"):
        z = sorted(
            (round(v["after"][n], 4), round(v["before"][n], 4), k)
            for k, v in res.items()
            if "_sweep_" in k
        )
        print(n, z[0], z[-1])
    for n in (
        "frontSlide",
        "rearSlide",
        "angleSpan",
        "lead",
        "brace",
        "stride",
        "loadMM",
        "gain",
        "crest",
        "raiseMM",
    ):
        z = sorted(
            v[n]
            for k, v in rows.items()
            if n != "angleSpan" or k.endswith(("_r", "_right"))
        )
        print(n, round(z[0], 3), round(z[-1], 3))
    print(read(META)["inputs"]["studio.js"])


if __name__ == "__main__":
    compare()
