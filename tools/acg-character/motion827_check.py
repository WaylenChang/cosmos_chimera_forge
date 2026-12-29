"""Verify the shipped 827 pose and track keys against the pinned 826C room."""

from motion827_stage import c, read, write, OUT, STAGE, base, gates, verify
from motion825_arc import sweeps, shape, lower
from motion827_scan import inspect as measure
from motion824_clock import _sample
from motion827_drive import timing
from motion824_find import data
from motion822_body import (
    world,
    read_pose,
    tr,
    norm,
    matrix,
    SIDES,
    unit,
    dot,
    mv,
    angle,
)
from motion824_midpoints import midpoint
import numpy as np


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
        time = q["time"] * 30 - info["event"]
        grid = 4 * (timing(time, info, time[-1], k) + info["event"])
        row = measure(a, k, q, p, info)
        gates(k, row, info)
        row = {n: float(x) for n, x in row.items()}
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
                assert np.array_equal(x[idx], y[idx]), k
                if name != "hip":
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
        middle = world({n: midpoint(x) for n, x in q.items()}, b.b)
        for side in SIDES:
            n = side + "Hand"
            H = W[n][0]

            def stations(R, hand, path):
                local = mv(tr(R), hand - path[::rate, :3])
                return np.c_[local[:, 1], norm(local[:, [0, 2]])]

            # Separate an axial roll in the palm from releasing the shaft.
            offset = (
                abs(
                    stations(M, W[n][1], p)
                    - _sample(stations(oldM, U[n][1], before), grid)
                ).max()
                * 1000
            )
            pole = data(middle, side)[0][2][:, 1].max() * 1000
            arm = data(W, side)[1]
            end = arm[0][[0, -1], 1].max() * 1000
            wrist = angle(arm[1], H[:, :, 1]).max()
            assert offset < 0.25 and pole <= 0 and end < 0, (k, side, offset, pole, end)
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
            grip = float(dot(axis, M[:, :, 1]).min())
            assert grip > 0, (k, side)
            grips[side] = dict(
                dot=grip,
                offsetMM=float(offset),
                midPoleMM=float(pole),
                endMM=float(end),
                wrist=float(wrist),
            )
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
            edgeSpeeds=speed[tick - 7 : tick + 19].round(4).tolist(),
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

    def stats(label, values):
        values = list(values)
        print(label, len(values), round(min(values), 5), round(max(values), 5))

    for stat in (
        "gain",
        "lead",
        "brace",
        "stride",
        "frontSlide",
        "rearSlide",
        "crest",
        "loadMM",
        "midFloorMM",
        "land",
        "raiseMM",
        "upLoss",
        "downLoss",
        "pole",
        "frame",
        "delta",
        "corner",
        "leg",
        "reverse",
    ):
        stats(stat, (r[stat] for r in rows.values()))
    for stat in ("midPoleMM", "endMM", "offsetMM", "dot", "wrist"):
        stats(stat, (g[stat] for r in rows.values() for g in r["grips"].values()))
    for stat in ("impact", "deviation", "old"):
        stats(
            stat,
            (
                r[stat]
                for k, r in rows.items()
                if changes[k]["plan"]["held"] not in ("staff", "banner")
            ),
        )
    for stat in ("back", "twist", "angleSpan"):
        stats(stat, (r[stat] for k, r in rows.items() if changes[k]["plan"]["right"]))


if __name__ == "__main__":
    inspect()
