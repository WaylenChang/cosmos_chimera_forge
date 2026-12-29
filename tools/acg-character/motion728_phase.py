"""Compare an ordinary local-space crossfade and grip-constrained switching."""

import json
import numpy as np
from scipy.spatial.transform import Slerp, Rotation as R
from motion728_build import (
    OUT,
    K,
    IDLE,
    BLOCK,
    endpoint,
    bridge,
    record,
    setup,
    sample,
    dash,
    mixrot,
    interp,
    measured,
    SIDES,
    fk,
)
from motion728_check import load


def switch(ctx, idle, action, k, mode, key):
    shift = [0.0, 0.0, 0.82] if k == dash.DASH else 0
    start, end = (
        (endpoint(idle, key), endpoint(action, 0))
        if mode == "in"
        else (endpoint(action, -1), endpoint(idle, key, shift))
    )
    n = 52 if k == BLOCK else 16 if k == dash.DASH else 32
    return start, end, n


def fade(ctx, x, y, n):
    t = np.arange(n + 1) / 120
    r = t / t[-1]
    s = r * r * (3 - 2 * r)
    q = {
        "time": t,
        "hip": interp(x["hip"], y["hip"], s),
        "origin": interp(x["origin"], y["origin"], s),
        "rotation": mixrot(x["rotation"], y["rotation"], s),
    }
    for k in ctx[2]:
        q[k] = Slerp([0.0, 1.0], R.from_quat([x[k], y[k]]))(s).as_quat()
    m, d = fk(*ctx[:2], q)
    out = {}
    for side in SIDES:
        station, err, axis = measured(q, m, d, side)
        out[side] = dict(
            shaft_gap_mm=float(err.max() * 1000),
            axis_error=float(np.degrees(np.arccos(abs(axis).clip(0, 1))).max()),
            travel_mm=float(np.ptp(station) * 1000),
        )
    return out


def run():
    ctx = setup()
    original = {k: sample(ctx, k) for k in [IDLE, *K]}
    updated = dict(original)
    updated.update({k: load(ctx, k) for k in [IDLE, BLOCK]})
    tests = {}
    for k in K:
        for mode in ("in", "out"):
            name = k + "_" + mode
            report = {}
            for tag, clips in [("723", original), ("728", updated)]:
                report[tag + "_conventional"] = fade(
                    ctx, *switch(ctx, clips[IDLE], clips[k], k, mode, 0)
                )
            report["phases"] = {}
            for key in (0, 59, 118, 177, 236):
                x, y, n = switch(ctx, updated[IDLE], updated[k], k, mode, key)
                trial = bridge(ctx, x, y, n)
                rep = record(ctx, trial)
                report["phases"][key] = rep
            print(
                name,
                round(report["723_conventional"]["Left"]["shaft_gap_mm"], 2),
                round(report["728_conventional"]["Left"]["shaft_gap_mm"], 2),
                round(
                    max(r["max_joint_step_deg"] for r in report["phases"].values()), 3
                ),
            )
            tests[name] = report
    (OUT / "phase.json").write_text(json.dumps(tests, indent=2))


if __name__ == "__main__":
    run()
