"""Reopen both GLBs and score the same contacts, native tracks, wraps and joins."""

import csv
import time
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion822_stage import STAGE, OUT, base, read, write, m, c, digest, META
from motion822_body import (
    BONES,
    read_pose,
    world,
    profile,
    slip,
    ranges,
    norm,
    SIDES,
    LIMITS,
    tr,
)
from motion815_blades_verify import channels, prefix, category, resources
import motion815_props as props
from unittest.mock import patch


def increments(x):
    r = R.from_quat(x.reshape(-1, 4)).as_matrix().reshape(*x.shape[:2], 3, 3)
    return np.degrees(
        R.from_matrix((r[1:] @ r[:-1].swapaxes(-2, -1)).reshape(-1, 3, 3)).as_rotvec()
    ).reshape(len(x) - 1, -1, 3)


def peak(x, step=1, offset=1):
    v = norm(x)
    i, n = np.unravel_index(v.argmax(), v.shape)
    return [round(float(v[i, n]), 4), BONES[n], float((i + offset) / step)]


def score(x):
    v = increments(x)
    return peak(v), peak(np.diff(v, axis=0), offset=2)


def boundary(x, hip):
    # Last distinct outgoing tick, terminal knot, initial knot and next two.
    v = increments(x)
    gap = peak(v[2:3])
    vel = peak((v[3] - v[1])[None])
    speed = 1000 * norm((hip[4] - hip[3]) - (hip[2] - hip[1]))
    return dict(
        gap=gap[:2],
        velocity=vel[:2],
        hipDeltaMm=round(float(speed), 3),
        flag=bool(gap[0] > 3 or vel[0] > 12 or speed > 25),
    )


def evaluate(k, s, q, info, belt, masks, armed):
    W = world(q, s.b)
    hz = info["hz"]
    step = hz // 30
    slips = slip(W, s.b, belt, masks, hz)
    rom = ranges(W, s.b, hz)
    x = np.stack([q[n] for n in BONES], axis=1)
    ticks = x[::step]
    hip = W["Hips"][1][::step]
    assert len(ticks) == info["ticks"] + 1, k
    v = increments(x)
    frame, jerk = score(ticks)
    wrap = boundary(np.vstack([ticks[-3:], ticks[:3]]), np.vstack([hip[-3:], hip[:3]]))
    elbow = []
    reversals = 0
    for side in SIDES:
        p = (W[side + "LowerArm"][1] - W[side + "UpperArm"][1])[::step]
        elbow.extend(p[[0, -1], 1])
        cross = np.diff(p[:, 1] > 0)
        vel = np.diff(p, axis=0) * 30
        reversals += int(
            (((vel[:-1] * vel[1:]).sum(1) < -0.04) & (cross[1:] | cross[:-1])).sum()
        )
    result = dict(
        drift=round(max((a[3] for a in slips), default=0.0), 3) if slips else None,
        contacts=slips,
        limits=rom,
        outside=[n for n, a in rom.items() if a[2]],
        native=peak(v, step),
        frame=frame,
        jerk=jerk,
        jump=bool(frame[0] > 45 or jerk[0] > 25 or (step >= 4 and peak(v)[0] > 20)),
        wrap=wrap,
        highElbow=int(sum(h > 0 for h in elbow)) if armed else None,
        crossings=reversals if armed else None,
    )
    return result, W, ticks, hip


def audit():
    start = time.monotonic()
    pins = read(META)["inputs"]
    assert all(digest(STAGE / k) == pins[k] for k in ("studio.js", m.MODEL))
    a, b = c.Study(base.STAGE), c.Study(STAGE)
    assert (
        a.menu == b.menu and a.routes == b.routes and a.clips.keys() == b.clips.keys()
    )
    assert resources(a.raw, a.d) == resources(b.raw, b.d)
    changes = read(OUT / "changes.json")
    plans = read(OUT / "plans.json")
    assert plans.keys() == a.clips.keys()
    targets = [
        (h["target"]["node"], h["target"]["path"])
        for h in a.clips["chr_adv_dual_idle"]["channels"]
    ]
    shared = {}
    pairs = {}
    edges = {}
    memo = {}
    entries = {v["from"] for v in a.routes.values()}
    for i, k in enumerate(sorted(a.clips, key=lambda k: k in a.routes)):
        if i % 200 == 0:
            print(i, k, flush=True)
        clip = a.clips[k]
        other = b.clips[k]
        r = a.menu.get(k, {})
        armed = bool(r and r["family"] != "unarmed")
        assert {n: v for n, v in clip.items() if n != "samplers"} == {
            n: v for n, v in other.items() if n != "samplers"
        }
        for ch in clip["channels"]:
            h = ch["target"]
            n = a.d["nodes"][h["node"]]["name"]
            u, z = [cl["samplers"][ch["sampler"]] for cl in (clip, other)]
            assert u.get("interpolation") == z.get("interpolation") and np.array_equal(
                a.a(u["input"]), b.a(z["input"])
            )
            if h["path"] != "rotation" or n not in changes.get(k, []):
                assert np.array_equal(a.a(u["output"]), b.a(z["output"])), (k, n)
        route = a.routes.get(k)
        before = read_pose(a, k)
        after = read_pose(b, k)
        plan, belt, masks = profile(
            k,
            r,
            before,
            world(before, a.b),
            a.b,
            plans[route["from"]] if route else None,
            route,
        )
        assert plan == plans[k], k
        left, A, x, h = evaluate(k, a, before, plan, belt, masks, armed)
        right, B, y, p = evaluate(k, b, after, plan, belt, masks, armed)
        grip = rot = 0.0
        if armed:
            for side in SIDES:
                n = side + "Hand"
                grip = max(grip, float(norm(A[n][1] - B[n][1]).max()) * 1000)
                rot = max(
                    rot,
                    float(
                        np.degrees(
                            R.from_matrix(A[n][0] @ tr(B[n][0])).magnitude()
                        ).max()
                    ),
                )
        pairs[k] = dict(before=left, after=right, handMm=grip, handDeg=rot)
        if k in entries:
            memo[k] = (x, h, y, p)
        if route:
            src = route["from"]
            j = route["tick"]
            off = route["offset"]
            X, Y = (channels(b.clips[n], b.d, b.a, targets) for n in (k, src))
            shared[k] = prefix(
                k, X, Y, j, off, category(src, b.menu[src]) in ("roll", "run", "jump")
            )

            def link(u, v, y, p):
                return boundary(
                    np.vstack([u[j + off - 2 : j + off + 1], y[j : j + 3]]),
                    np.vstack([v[j + off - 2 : j + off + 1], p[j : j + 3]]),
                )

            u, v, e, f = memo[src]
            edges[k] = dict(before=link(u, v, x, h), after=link(e, f, y, p))
    assert len(shared) == 668 and sum(v["keys"] for v in shared.values()) == 34876
    write(OUT / "pairs.json", pairs)
    write(OUT / "seams.json", edges)
    write(OUT / "keys.json", shared)
    table = []
    for k, row in pairs.items():
        plan = plans[k]
        u = row["before"]
        v = row["after"]
        table.append(
            dict(
                clip=k,
                label=a.menu.get(k, {}).get("label", ""),
                kind=plan["kind"],
                spm=plan["spm"],
                stepM=plan["stepM"],
                leanMedian=plan["leanDeg"][0],
                leanMin=plan["leanDeg"][1],
                leanMax=plan["leanDeg"][2],
                hz=plan["hz"],
                intervals=len(v["contacts"]),
                oldMm=u["drift"],
                newMm=v["drift"],
                stepDeg=v["frame"][0],
                joint=v["frame"][1],
                tick=v["frame"][2],
                deltaDeg=v["jerk"][0],
                jump=v["jump"],
                loop=plan["loop"],
                wrap=v["wrap"]["flag"],
                branch=edges[k]["after"]["flag"] if k in edges else "",
                outside=" ".join(v["outside"]),
                changed=" ".join(changes.get(k, [])),
            )
        )
    with (OUT / "actions.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    summary = dict(
        model=pins[m.MODEL],
        clips=len(pairs),
        keys=sum(v["keys"] for v in shared.values()),
        routes=len(shared),
        samples=sum(p["ticks"] * p["hz"] // 30 + 1 for p in plans.values()),
        changed=len(changes),
        flat=sum(bool(x["intervals"]) for x in table),
        loops=sum(x["loop"] for x in table),
        gaits=sum(bool(p["steps"]) for p in plans.values()),
        limits=LIMITS,
        maxHandMm=max(x["handMm"] for x in pairs.values()),
        maxHandDeg=max(x["handDeg"] for x in pairs.values()),
    )
    checks = dict(
        slip=lambda v: (v["drift"] or 0) > 20,
        jump=lambda v: v["jump"],
        step60=lambda v: v["frame"][0] > 60,
        radial=lambda v: any("Radial" in n for n in v["outside"]),
        elbow=lambda v: any("Elbow" in n for n in v["outside"]),
        flex=lambda v: any("Flex" in n for n in v["outside"]),
        outside=lambda v: bool(v["outside"]),
        wrap=lambda v: v["wrap"]["flag"],
        high=lambda v: bool(v["highElbow"]),
        cross=lambda v: bool(v["crossings"]),
    )
    for key, check in checks.items():
        before, after = [
            {
                k
                for k, r in pairs.items()
                if check(r[stage]) and (key != "wrap" or plans[k]["loop"])
            }
            for stage in ("before", "after")
        ]
        summary[key] = [len(before), len(after), len(after - before)]
    summary["seam"] = [
        sum(r[phase]["flag"] for r in edges.values()) for phase in ("before", "after")
    ]
    summary["seconds"] = round(time.monotonic() - start, 2)
    print(summary, flush=True)
    write(OUT / "summary.json", summary)
    with patch.multiple(props, OUT=OUT, STAGE=STAGE):
        props.audit()
    assert not read(OUT / "props.json")["review"]


if __name__ == "__main__":
    audit()
