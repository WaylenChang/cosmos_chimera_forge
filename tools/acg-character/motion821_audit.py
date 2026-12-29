"""Check unchanged channels, contact markers and shared attacks on the final bytes."""

import gc
import os

os.environ["ROOM815"] = "815f"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
from collections import Counter

import motion815_props as props
import motion815_verify as paths
from motion815_blades_verify import (
    category,
    channels,
    compare_unchanged,
    prefix,
    resources,
)
from motion821_stage import parent, c
from motion821_stage import (
    META,
    OUT,
    STAGE,
    TAG,
    digest,
    m,
    np,
    patch,
    read,
    write,
)


def peak(data):
    rate, p, r = data
    # A half-turn has no preferred sign.
    a = np.minimum(
        np.linalg.norm(r[1:] - r[:-1], axis=2), np.linalg.norm(r[1:] + r[:-1], axis=2)
    )
    i, j = np.unravel_index(np.argmax(a), a.shape)
    return dict(
        angle=float(np.rad2deg(4 * np.arcsin(min(1, a[i, j] / 2)))),
        tick=(int(i) + 1) / rate,
        joint=int(j),
        rate=rate,
    )


def run():
    pins = read(META)["inputs"]
    assert all(digest(STAGE / k) == pins[k] for k in ("studio.js", m.MODEL))
    a, b = c.Study(parent.STAGE), c.Study(STAGE)
    wheel = read(OUT / "wheel.json")
    assert a.menu == b.menu and a.types == b.types and a.clips.keys() == b.clips.keys()
    assert resources(a.raw, a.d) == resources(b.raw, b.d)
    targets = [
        (c["target"]["node"], c["target"]["path"])
        for c in b.clips["chr_adv_dual_idle"]["channels"]
    ]
    changed = read(OUT / "changes.json")
    assert all(b.menu[k] == r for k, r in changed.items())
    by_family = Counter()
    angles = {}
    for k, clip in b.clips.items():
        if k not in changed:
            compare_unchanged(k, a.clips[k], clip, (a.raw, a.d, a.a), (b.raw, b.d, b.a))
            continue
        by_family[b.menu[k]["family"]] += 1
        expected = {**a.clips[k].get("extras", {}), "study": TAG}
        if k in wheel:
            records = wheel[k]
            assert a.clips[k]["extras"] == records["original"]
            ev = records["events"]
            expected.update(events30=ev, eventFrame30=ev[0], eventSeconds=ev[0] / 30)
        assert expected == clip["extras"], k
        old, new = (channels(s.clips[k], s.d, s.a, targets) for s in (a, b))
        angles[k] = [peak(old), peak(new)]
        ticks = (len(old[1]) - 1) // old[0]
        assert (len(new[1]) - 1) // new[0] == wheel.get(k, {}).get("ticks", ticks), k
    stats = {}
    for k, r in b.routes.items():
        source = r["from"]
        X, Y = (channels(b.clips[n], b.d, b.a, targets) for n in (k, source))
        mode = category(source, b.menu[source])
        assert b.menu[source]["stem"] == b.menu[k]["stem"]
        stats[k] = prefix(
            k, X, Y, r["tick"], r["offset"], mode in ("roll", "run", "jump")
        )
    details = dict(
        tag=TAG,
        model=pins[m.MODEL],
        player=pins["studio.js"],
        clips=len(b.clips),
        edited=len(changed),
        untouched=len(b.clips) - len(changed),
        edits=dict(by_family),
        routes=len(stats),
        keys=sum(v["keys"] for v in stats.values()),
        hip=max(v["hip"] for v in stats.values()),
        rotations=max(v["quaternion"] for v in stats.values()),
        largeSteps=[sum(x[i]["angle"] > 60 for x in angles.values()) for i in (0, 1)],
    )
    assert details["keys"] == 34876
    print(details, flush=True)
    names = [b.d["nodes"][i]["name"] for i, p in targets[1:]]
    for old, new in angles.values():
        for item in (old, new):
            item["joint"] = names[item["joint"]]
    print(
        "Largest remaining",
        sorted(
            [
                (v[1]["angle"], k, v[1]["joint"], v[1]["tick"])
                for k, v in angles.items()
            ],
            reverse=True,
        )[:10],
    )
    write(OUT / "integrity.json", dict(details, steps=angles, branches=stats))
    del a, b
    gc.collect()

    def inputs(path):
        if path.name in ("sources.json", "trial.json"):
            rows = read(c.src.OUT / path.name)
            if path.name == "trial.json":
                for row in rows:
                    if row["clip"] in wheel:
                        assert row["clip"].startswith("chr_atk_dual_flurry_start")
                        assert row["events"] == [] and row["frames"] == 21
                        row.update(frames=33, events=[25, 33], event=25)
            return rows
        return read(path)

    def pin(path):
        return digest(c.src.HOME / path.relative_to(OUT.parent))

    with patch.multiple(paths, OUT=OUT, STAGE=STAGE, TAG=TAG, read=inputs, digest=pin):
        paths.check()
    with patch.multiple(props, OUT=OUT, STAGE=STAGE):
        props.audit()
    result = read(OUT / "props.json")
    checks = read(OUT / "directions.json")
    assert len(result["errors"]) == 653 and not result["review"], result["review"]
    assert not checks["directionFlags"] and not checks["floorFlags"], (
        checks["directionFlags"],
        checks["floorFlags"],
    )


if __name__ == "__main__":
    run()
