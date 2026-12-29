"""Re-evaluate the final skin on the exact switch sequence and through wrap."""

import sys
from unittest.mock import patch
import survey315
from stage427 import ROOM, PIN, base
import stage427
import trace427
from measure328 import read
from measure427 import norm, unit
import numpy as np


def run(switch, control=False):
    probe = survey315.probe()
    audit = probe[
        probe.index(" const body=v.meshes") : probe.index(" const thighs309=")
    ]
    assert audit.count("[q.geo,q.binding]") == 2
    audit = audit.replace("[q.geo,q.binding]", "new Set([q.geo,q.binding])")
    extra = """
   const examine=v.audit427??=(()=>{
    AUDIT
    return parts=>({hits:contacts(parts),walls:parts.map(p=>wallStats.get(p))});
   })();
   const parts=v.fabric26.parts.filter(p=>p.binding&&p.mesh.visible);
   if(parts.length!==4||parts.some(p=>p.lip||p.geo!==p.binding))throw Error('Extra binding');
   Object.assign(s,examine(parts));
""".replace("AUDIT", audit)
    if control:
        extra = extra.replace("p.lip||p.geo!==p.binding", "!p.lip||p.geo===p.binding")
    with patch.object(trace427, "SAMPLE", trace427.SAMPLE + extra):
        return trace427.capture(
            base if control else stage427, switch, not switch and not control
        )


def report(folder, switch):
    assert read(folder, "served")["studio.js"] == stage427.release.digest(
        ROOM / "studio.js"
    )
    ref = (
        ROOM / "match1798256002439627700"
        if switch
        else base.ROOM / "match1798255181689677700"
    )
    assert read(ref, "served")["studio.js"] == (
        read(folder, "served")["studio.js"] if switch else PIN
    )
    assert read(ref, "mount") == read(folder, "mount")
    rows = read(folder, "result")["snapshots"]
    for a, b in zip(read(ref, "result")["snapshots"], rows, strict=True):
        assert all(
            a[k] == b[k]
            for k in ["clip", "j", "phase", "bones", "clock", "loads", "joints"]
        )
        if switch:
            assert a["panels"] == b["panels"]
    if switch:
        assert len({r["actor"] for r in rows}) == 1
        for i, r in enumerate(rows):
            if i and r["j"] == 0:
                assert all(
                    r[k] == rows[i - 1][k]
                    for k in ["clock", "bones", "tick", "panels", "joints"]
                )
    for clip in dict.fromkeys(r["clip"] for r in rows):
        subset = [r for r in rows if r["clip"] == clip]
        pts = np.array([[p["grid"] for p in r["panels"]] for r in subset]) * 1000
        edge = pts[:, :, :, -2]
        dirs = unit(np.diff(edge, axis=2))
        bend = np.degrees(
            np.arccos((dirs[:, :, 1:] * dirs[:, :, :-1]).sum(-1).clip(-1, 1))
        )
        hits = [
            (i, r["j"], f, len(h))
            for i, r in enumerate(rows)
            if r["clip"] == clip
            for f, h in enumerate(r["hits"])
            if h
        ]
        print(
            clip,
            len(subset),
            "lip max",
            round(bend.max(), 2),
            "r32 median",
            round(np.median(norm(edge[:, ::2, 32] - edge[:, 1::2, 32])), 2),
            "hits",
            sum(h[-1] for h in hits),
            hits[:20],
            flush=True,
        )
        assert norm(edge[:, ::2, 40] - edge[:, 1::2, 40]).max() < 0.001
        assert np.all(pts[:, :, 34, 2:-1, 1] > pts[:, :, 40, 2:-1, 1])
        assert bend.max() < 90
    return rows


def paired(control, candidate):
    import json
    from audit427 import contacts
    from trace420 import residual

    assert read(control, "served")["studio.js"] == PIN
    assert read(control, "mount") == read(candidate, "mount")
    old = read(control, "result")["snapshots"]
    new = report(candidate, False)
    for u, v in zip(old, new, strict=True):
        assert all(
            u[k] == v[k]
            for k in ["clip", "j", "phase", "clock", "bones", "loads", "joints"]
        )
    result = {}
    for clip in dict.fromkeys(r["clip"] for r in new):
        a, b = ([r for r in group if r["clip"] == clip] for group in (old, new))

        def stats(rows):
            w = [wall for r in rows for wall in r["walls"]]
            g = np.array([[p["grid"] for p in r["panels"]] for r in rows])
            edge = g[:, :, :, -2] * 1000
            t = unit(np.diff(edge, axis=2))
            turn = np.degrees(
                np.arccos((t[:, :, 1:] * t[:, :, :-1]).sum(-1).clip(-1, 1))
            )
            cut = np.array(old[0]["cut"]) * 1000
            length = abs(
                norm(np.diff(edge, axis=2)).sum(-1) - norm(np.diff(cut, axis=1)).sum(-1)
            )
            return dict(
                hits=sum(sum(contacts(r).values()) for r in rows),
                angle=float(turn.max()),
                angle90=int((turn >= 90).sum()),
                opening=float(np.median(norm(edge[:, ::2, 32] - edge[:, 1::2, 32]))),
                lengthMedian=float(np.median(length)),
                lengthPeak=float(length.max()),
                area=float(np.mean([abs(p["areaPct"]) for p in w])),
                flags=sum(p["opposed"] + p["reversed"] for p in w),
                motion=float(np.median(residual(g[:, :, 28:, :-1]))),
            )

        x, y = stats(a), stats(b)
        print(clip, {k: [round(x[k], 2), round(y[k], 2)] for k in x})

        def differences(left, right):
            return [
                (k, *hit)
                for k, (u, v) in enumerate(zip(left, right, strict=True))
                for hit in (contacts(u) - contacts(v)).elements()
            ]

        result[clip] = dict(
            control=x,
            candidate=y,
            added=differences(b, a),
            removed=differences(a, b),
            areaIncrease=[
                (j, f, abs(v["areaPct"]) - abs(u["areaPct"]))
                for j, (r, t) in enumerate(zip(a, b, strict=True))
                for f, (u, v) in enumerate(zip(r["walls"], t["walls"], strict=True))
                if abs(v["areaPct"]) > abs(u["areaPct"])
            ],
        )
    (candidate / "paired427.json").write_text(
        json.dumps(dict(control=control.name, results=result), indent=1)
    )


if __name__ == "__main__":
    if "paired" in sys.argv:
        paired(base.ROOM / sys.argv[2], ROOM / sys.argv[3])
        sys.exit(0)
    if "control" in sys.argv:
        folder = run(False, True)
        assert read(folder, "served")["studio.js"] == PIN
        sys.exit(0)
    switch = "switch" in sys.argv
    arg = next((x for x in sys.argv[1:] if x.startswith("match")), None)
    report(ROOM / arg if arg else run(switch), switch)
