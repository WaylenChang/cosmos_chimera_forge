"""Reopen the packed pair, check every armed track and all shared routes."""

from motion824_stage import (
    OUT,
    STAGE,
    META,
    TAG,
    base,
    c,
    m,
    read,
    write,
    digest,
    SIDES,
    world,
    read_pose,
    report,
    check,
    patch,
)
from motion815_blades_verify import channels, prefix, category
import motion815_props as props
import motion822_direction as direction
from motion822_body import dot, unit, np
from motion816_mobile import geometry
from motion821_ranged import primary, standing
from motion810_grips import tool
from motion822_joins import evaluate
from collections import Counter
import gc
import sys


def inspect():
    pins = read(META)["inputs"]
    for name in ("studio.js", m.MODEL):
        assert digest(STAGE / name) == pins[name]
    s = c.Study(STAGE)
    rows, shared, holds = {}, {}, {}
    plans = read(OUT / "plans.json")
    profiles = read(OUT / "profiles.json")
    clocks = read(OUT / "clock.json")
    assert set(s.clips) == set(plans) and s.routes == read(base.OUT / "routes.json")
    targets = [
        (h["target"]["node"], h["target"]["path"])
        for h in s.clips["chr_adv_dual_idle"]["channels"]
    ]
    reference = {}
    samples = 0
    for k in sorted(profiles, key=lambda k: s.menu.get(k, {}).get("mode") != "idle"):
        q = read_pose(s, k)
        r = s.menu.get(k, {})
        samples += len(q["time"])
        rows[k] = check(q, s.b)
        W = world(q, s.b)
        if k in clocks:
            hits = s.clips[k]["extras"]["events30"]
            assert clocks[k]["events"] == hits
        family = r.get("family")
        if not family:
            continue
        track = s.track(k)
        if family == "mobile":
            X = list(geometry(s, k, q))
        if family == "heavy":
            tool(q, track)
        for side in SIDES:
            if family == "shield" and side == "Left":
                continue
            key = "mount" if side == "Right" else "left_mount"
            H = W[side + "Hand"][0]
            local = s.b[side + "Hand"][:3, :3].T @ (
                s.b[side + "IndexProximal"][:3, 3] - s.b[side + "LittleProximal"][:3, 3]
            )
            axis = unit(H @ local)
            if family == "mobile":
                if r["camera"] != 612 and side != primary(r):
                    continue
                M = X[-1 if side == "Left" else 0][0]
                T = (M.swapaxes(1, 2) @ axis[:, :, None])[:, :, 0]
                if r["mode"] == "idle" and k.startswith("chr_adv_"):
                    reference.setdefault((r["stem"], side), T[0])
                if (
                    r["camera"] == 546
                    and k.startswith("chr_atk_")
                    and not profiles[k]["drive"]
                ):
                    release = (
                        standing()[k]
                        if r["mode"] == "attack"
                        else s.clips[k]["extras"]["events30"][0]
                    )
                    T = T[: 4 * release + 1]
                alignment = T @ reference[(r["stem"], side)]
            elif family == "heavy":
                alignment = dot(axis, q["rotation"][:, :, 1])
                if (
                    side == "Left"
                    and r["stem"] == "sword_2h"
                    and r["mode"] in ("guard", "block", "parry")
                ):
                    continue
            else:
                M = np.asarray(track[key]).reshape(4, 4).T
                alignment = dot(axis, H @ M[:3, 1])
            holds.setdefault(k, {})[side] = round(float(alignment.min()), 6)
    report(rows)
    write(OUT / "arms.json", rows)
    write(OUT / "grip.json", holds)
    print(
        "grip",
        len(holds),
        sorted((a, k, d) for k, r in holds.items() for d, a in r.items())[:9],
        flush=True,
    )
    s.groups.clear()
    for k, route in s.routes.items():
        src = route["from"]
        x, y = [channels(s.clips[n], s.d, s.a, targets) for n in (k, src)]
        shared[k] = prefix(
            k,
            x,
            y,
            route["tick"],
            route["offset"],
            category(src, s.menu[src]) in ("roll", "jump", "run"),
        )
    assert len(shared) == 668 and sum(r["keys"] for r in shared.values()) == 34876
    write(OUT / "keys.json", shared)
    raw = evaluate(s, read(base.base.OUT / "check-1798427374229" / "menu.json"))
    write(OUT / "joins.json", raw)
    print(
        "joins",
        Counter(
            (j["method"], j["raw"]["flag"]) for rows0 in raw.values() for j in rows0
        ),
    )
    summary = dict(
        armed=len(rows),
        samples=samples,
        changes=len(read(OUT / "changes.json")),
        timed=len(clocks),
        grips=sum(len(r) for r in holds.values()),
        reversed=[(k, d) for k, r in holds.items() for d, a in r.items() if a < 0],
        routes=len(shared),
        keys=sum(x["keys"] for x in shared.values()),
    )
    for key, limit in dict(
        end=0, pole=20, cap=10, both=1, rev=0, frame=45, delta=25, native=20, wrist=130
    ).items():
        summary[key] = [
            k
            for k, r in rows.items()
            if any(v.get(key, -1000) > limit for v in r.values())
        ]
    write(OUT / "report.json", summary)
    print(
        "summary",
        [(k, len(v) if isinstance(v, list) else v) for k, v in summary.items()],
        flush=True,
    )


if __name__ == "__main__":
    if "--directions" not in sys.argv:
        inspect()
    gc.collect()
    with patch.multiple(props, OUT=OUT, STAGE=STAGE):
        props.audit()
    assert not read(OUT / "props.json")["review"]
    with patch.multiple(direction, OUT=OUT, STAGE=STAGE, TAG=TAG):
        direction.check()
