"""Numerical sweep checks on the control rig before packing."""

import os

os.environ["ROOM824"] = "824g"
import motion824_stage as a
import numpy as np
from motion825_arc import sweep, sweeps, shape, lower
from motion822_body import norm, matrix, world, SIDES, read_pose, tr, mv
from motion824_scan import check
from motion824_find import data
from motion824_midpoints import midpoint


def measure(s, k, q, path, info):
    t = q["time"] * 30 - info["event"]
    hit = round(info["land"] * 4) + info["event"] * 4
    v, e = shape(s, k)
    step = (len(path) - 1) // (len(t) - 1)
    p = path[::step, :3]
    M = matrix(path[::step, 3:])
    x = p + M @ e
    f = lower(path[:, :3], matrix(path[:, 3:]), v)
    cut = (t >= -6) & (t <= info["land"])
    r = check(q, s.b)
    src = read_pose(s, k)
    W, U = world(q, s.b), world(src, s.b)
    old = np.asarray(s.track(k)["pose"])[::step]
    V = world({n: midpoint(z) for n, z in q.items()}, s.b)

    def grip(side):
        ref = mv(tr(matrix(old[:, 3:])), U[side + "Hand"][1] - old[:, :3])
        return norm(W[side + "Hand"][1] - p - mv(M, ref)).max()

    sign = -1 if k.endswith(("_r", "_right")) else 1
    i = 4 * info["event"]

    def speed(z):
        return sign * (z[i, 0] - z[i - 4, 0]) * 30

    def chest(A):
        m = A["UpperChest"][0]
        angles = np.unwrap(np.arctan2(m[:, 0, 2], m[:, 2, 2]))
        return np.degrees(angles[i + 28] - angles[i - 24]) * sign

    stats = dict(
        floor=f.min() * 1000,
        land=f[step * hit] * 1000,
        hold=f[step * (hit + 4)] * 1000,
        lift=f[step * (hit + 32)] * 1000,
        up=np.diff(x[cut, 1]).max() * 1000,
        grip=max(grip(side) for side in SIDES) * 1000,
        foot=max(
            norm(W[side + "Foot"][1] - U[side + "Foot"][1]).max() for side in SIDES
        )
        * 1000,
        pole=max(max(data(V, d)[0][2][:, 1].max() * 1000, r[d]["pole"]) for d in SIDES),
        wrist=max(r[d]["wrist"] for d in SIDES),
        rev=sum(r[d]["rev"] for d in SIDES),
        end=max(r[d]["end"] for d in SIDES),
        lean=np.degrees(np.arccos(W["UpperChest"][0][hit, 1, 1])),
        before=speed(old[:, :3] + matrix(old[:, 3:]) @ e),
        after=speed(x),
        turn0=chest(U),
        turn=chest(W),
        **r["motion"],
    )
    return {z: float(round(val, 5)) for z, val in stats.items()}


def report(rows):
    for key in next(iter(rows.values())):
        values = sorted([(r[key], k[8:]) for k, r in rows.items()])
        print(key, values[:1], values[-2:])
    for k, r in rows.items():
        issues = [
            (key, round(r[key], 2))
            for key, limit in dict(
                grip=0.01,
                pole=0.001,
                foot=0.01,
                up=0.1,
                land=1,
                hold=2,
                frame=45,
                delta=25,
                wrist=130,
                rev=0,
            ).items()
            if r[key] > limit
        ]
        if r["floor"] < -0.01:
            issues.append(("floor", r["floor"]))
        if r["after"] < r["before"]:
            issues.append(("speed", r["after"]))
        if issues:
            print(k[8:], issues)


if __name__ == "__main__":
    s = a.c.Study(a.STAGE)
    rows = {}
    for k in sweeps(s):
        try:
            rows[k] = measure(s, k, *sweep(s, k))
        except Exception:
            print(k)
            raise
    report(rows)
