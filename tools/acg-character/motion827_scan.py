"""Measure the approach, impact, stance, load and release from world tracks."""

import numpy as np
from motion822_body import world, matrix, norm, angle, sole
from motion826_scan import inspect as geometry
from motion826_arc import bearing
from motion825_arc import shape, lower


def inspect(s, k, q, path, plan):
    row = geometry(s, k, q, path, plan)
    w = world(q, s.b)
    i = plan["event"] * 4
    jump = "_jump_" in k
    plant = i + (40 if jump else 0)
    r = (len(path) - 1) // (len(q["time"]) - 1)
    p = path[::r]
    M = matrix(p[:, 3:])
    point = p[:, :3] + M[:, :, 1] * plan["height"]
    speed = norm(np.gradient(point, axis=0)) * 120
    top = i - 48 + np.argmax(point[i - 48 : i - 10, 1])
    gap = lower(p[:, :3], M, shape(s, k)[0]) * 1000
    tick = i + 4 * round(plan["land"])

    def flex(d):
        A, K, F = [w[d + n][1][plant] for n in ("UpperLeg", "LowerLeg", "Foot")]
        return angle((K - A)[None, :], (F - K)[None, :])[0]

    front = w["LeftFoot"][1]
    rear = w["RightFoot"][1]
    support = np.min([sole(w, s.b, d)[:, :, 1] for d in ("Left", "Right")], axis=(0, 2))
    row.update(
        supportMM=support[i - 104 : i + 32].max() * 1000,
        lead=flex("Left"),
        brace=flex("Right"),
        stride=front[plant, 2] - rear[plant, 2],
        frontSlide=norm(front[plant : tick + 16] - front[plant]).max() * 1000,
        rearSlide=norm(rear[plant : tick + 16] - rear[plant]).max() * 1000,
        crest=speed[top],
        wind=speed[i - 16],
        approach=speed[i - 8],
        hit=speed[i],
        gain=speed[i] / speed[i - 16],
        loadMM=gap[tick + 12],
        angleSpan=np.ptp(np.degrees(bearing(w["Hips"][0][:, :, 2]))),
    )
    return {n: float(x) for n, x in row.items()}


def gates(k, r, p):
    assert (
        r["drop"] >= -0.02
        and 0.35 < r["land"] < 1
        and r["loadMM"] < 20
        and r["raiseMM"] > 100
    ), (k, r)
    assert (
        r["speed"] > 0
        and r["gain"] > 1.55
        and r["hit"] > r["approach"]
        and r["crest"] > 1.5
    ), (k, r)
    if p["start"] == -30:
        assert r["supportMM"] < 4 and r["brace"] < 50 and r["lead"] > 90, (k, r)
    assert max(r["frontSlide"], r["rearSlide"]) < 1, (k, r)
    assert r["lead"] > r["brace"] and r["stride"] > 0.57, (k, r)
    assert (
        r["frame"] < 45 and r["delta"] < 25 and r["native"] < 20 and r["shaftStep"] < 15
    ), (k, r)
    assert r["pole"] <= 0 and not r["rev"], (k, r)
    if p["held"] not in ("staff", "banner"):
        assert r["impact"] < 2 and r["deviation"] < 5, (k, r)
    if p["right"]:
        assert abs(r["twist"]) < 0.01 and r["back"] < -0.5 and r["angleSpan"] >= 360, (
            k,
            r,
        )


if __name__ == "__main__":
    from motion827_drive import base, plans, sweep

    s = base.c.Study(base.STAGE)
    rows = {}
    for k in plans():
        q, p, b, g = sweep(s, k)
        row = inspect(s, k, q, p, b)
        rows[k] = row
        try:
            gates(k, row, b)
        except AssertionError as err:
            import traceback

            print(
                k,
                traceback.extract_tb(err.__traceback__)[-1].lineno,
                *[
                    f"{n}={val:.2f}"
                    for n, val in row.items()
                    if n
                    in (
                        "crest",
                        "deviation",
                        "delta",
                        "gain",
                        "legDelta",
                        "rev",
                        "lead",
                        "brace",
                        "stride",
                        "loadMM",
                    )
                ],
            )
    for n in (
        "frontSlide",
        "rearSlide",
        "delta",
        "legDelta",
        "leg",
        "gain",
        "crest",
        "stride",
        "loadMM",
        "raiseMM",
        "brace",
        "lead",
    ):
        values = sorted((round(r[n], 3), k[8:]) for k, r in rows.items())
        print(n, values[0], values[-1])
