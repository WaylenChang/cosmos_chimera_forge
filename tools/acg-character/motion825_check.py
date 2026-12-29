"""Reopen 825 and compare the exported trajectories against 824G."""

from motion825_stage import c, read, write, OUT, STAGE, base, gates, verify
from motion825_arc import sweeps, shape, lower
from motion825_testbed import measure
from motion822_body import world, read_pose, tr, norm, matrix, SIDES, unit, dot
from motion824_midpoints import midpoint
import motion824_contact as skin
from unittest.mock import patch
import numpy as np
import gc
import sys


def inspect():
    verify()
    a = c.Study(base.STAGE)
    b = c.Study(STAGE)
    assert (
        a.routes == b.routes and a.menu == b.menu and a.clips.keys() == b.clips.keys()
    )
    changes = read(OUT / "changes.json")
    assert set(changes) == set(sweeps(a))
    rows = {}
    total = 0
    controls = set()
    for k, receipt in changes.items():
        old = a.track(k)
        new = b.track(k)
        route = a.routes[k]
        controls.add(route["from"])
        assert old["held"] == new["held"]
        assert a.clips[k]["extras"] == b.clips[k]["extras"]
        p = np.asarray(new["pose"])
        before = np.asarray(old["pose"])
        assert p.shape == before.shape
        q = read_pose(b, k)
        src = read_pose(a, k)
        rate = (len(p) - 1) // (len(q["time"]) - 1)
        info = receipt["plan"]
        row = measure(a, k, q, p, info)
        gates(k, row)
        # Compare complete common intervals and both recovery endpoints.
        idx = np.r_[: 4 * route["tick"] + 1, -4:0]
        for name, x in q.items():
            y = src[name]
            if x.ndim == 2 and x.shape[1] == 4:
                assert (
                    np.minimum(norm(x[idx] - y[idx]), norm(x[idx] + y[idx])).max()
                    < 1e-6
                ), k
            else:
                assert np.array_equal(x, y), k
        idx = np.r_[: rate * 4 * route["tick"] + 1, -rate * 4 : 0]
        assert np.array_equal(p[idx, :3], before[idx, :3])
        assert abs(dot(p[idx, 3:], before[idx, 3:])).min() > 0.999999
        v, e = shape(a, k)
        mid = np.c_[midpoint(p[:, :3]), midpoint(p[:, 3:])]
        mid_floor = lower(mid[:, :3], matrix(mid[:, 3:]), v).min()
        assert mid_floor >= -1e-6, (k, mid_floor)
        total += len(q["time"])
        M = matrix(p[::rate, 3:])
        oldM = matrix(before[::rate, 3:])
        W, U = world(q, b.b), world(src, a.b)
        grips = {}
        for side in SIDES:
            n = side + "Hand"
            H = W[n][0]
            target = tr(oldM) @ U[n][0]
            deviation = abs(tr(M) @ H - target).max()
            assert deviation < 1e-5, (k, deviation)
            axis = unit(
                H
                @ (
                    b.b[n][:3, :3].T
                    @ (
                        b.b[side + "IndexProximal"][:3, 3]
                        - b.b[side + "LittleProximal"][:3, 3]
                    )
                )
            )
            grips[side] = float(dot(axis, M[:, :, 1]).min())
            assert grips[side] > 0, (k, side)
        edge = p[::rate, :3] + M @ e
        tick = info["event"]
        indices = 4 * np.arange(tick - 7, tick + 20)
        before_h = lower(before[:, :3], matrix(before[:, 3:]), v)
        ground = lower(p[:, :3], matrix(p[:, 3:]), v)
        actual = 4 * (tick + (9 if "_jump_" in k else 8))
        assert ground[rate * actual] < 0.001
        speed = norm(np.diff(edge, axis=0)).reshape(-1, 4).sum(1) * 30
        rows[k] = dict(
            row,
            marker=tick,
            grips=grips,
            firstTick=tick - 7,
            midFloorMM=float(mid_floor * 1000),
            edge=edge[indices].round(5).tolist(),
            speed=speed[tick - 7 : tick + 19].round(4).tolist(),
            floorMM=(ground[indices * rate] * 1000).round(3).tolist(),
            previousMM=float(before_h[actual * rate] * 1000),
        )
    controls.add("chr_atk_spear_2h_dash")
    for k in controls:
        old, new = read_pose(a, k), read_pose(b, k)
        assert all(np.array_equal(old[n], new[n]) for n in old)
        assert np.array_equal(a.track(k)["pose"], b.track(k)["pose"])
    print("sweeps, controls, native samples", len(rows), len(controls), total)
    write(
        OUT / "reopened.json", dict(controls=sorted(controls), native=total, rows=rows)
    )
    for stat in (
        "floor",
        "midFloorMM",
        "land",
        "hold",
        "lift",
        "up",
        "foot",
        "grip",
        "pole",
        "wrist",
        "delta",
        "frame",
        "end",
        "turn",
        "after",
    ):
        values = [r[stat] for r in rows.values()]
        print(stat, min(values), max(values))
    print("min grip dot", min(min(r["grips"].values()) for r in rows.values()))


def contacts():
    changes = read(OUT / "changes.json")
    tests = {}
    for k, r in changes.items():
        event = r["plan"]["event"]
        drop = 9 if "_jump_" in k else 8
        tests[k] = [event - 4, event, event + drop, event + drop + 5]
    with patch.object(skin, "FOCUS", tests):
        a = skin.sample(base.STAGE)
        gc.collect()
        b = skin.sample(STAGE)
    assert a.keys() == b.keys()
    delta = {
        k: {
            pair: [a[k].get(pair, 0), v]
            for pair, v in b[k].items()
            if v > a[k].get(pair, 0)
        }
        for k in b
    }
    worse = {k: r for k, r in delta.items() if r}
    write(OUT / "skin.json", dict(before=a, after=b, worse=worse))
    print(
        "skin",
        len(a),
        sum(map(bool, a.values())),
        sum(map(bool, b.values())),
        len(worse),
    )
    for k, r in list(worse.items())[:10]:
        print(k, r)


if __name__ == "__main__":
    if "--skin" in sys.argv:
        contacts()
    else:
        inspect()
