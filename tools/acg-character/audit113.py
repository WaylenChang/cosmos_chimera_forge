"""Compare the free hems of two mounted rooms on matched actions."""

import json
import sys
import numpy as np
import verify_silk91 as audit

root = audit.ROOT
swing = "--swing" in sys.argv
room = root / ("rain82silk114" if swing else "rain82silk113")
candidate = "trial" if swing else "check"
folder = "scan114" if swing else "scan113"
control = root / "rain82perf105"
clips = ["chr_run", "chr_mine_pick", "chr_revive_ally"]
if "--prepare" in sys.argv:
    for key in ["probe", "contact"]:
        source = (room / f"{key}.js").read_text(encoding="utf8")
        source = source.replace(
            "['chr_climb_idle','chr_climb_move','chr_craft_forge']", json.dumps(clips)
        )
        (room / f"{key}Free.js").write_text(source, encoding="utf8")
    runner = (room / "verify.cjs").read_text(encoding="utf8")
    (room / "free.cjs").write_text(
        runner.replace("probe.js", "probeFree.js").replace(
            "contact.js", "contactFree.js"
        ),
        encoding="utf8",
    )
    sys.exit()


def scan(path, player):
    from hashlib import sha256

    pins = json.loads((path / "served.json").read_bytes())
    assert pins[audit.MODEL] == audit.GLB
    assert pins["studio.js"] == sha256((player / "studio.js").read_bytes()).hexdigest()
    assert (path / "mount.json").read_bytes() == (
        room / "base" / "mount.json"
    ).read_bytes()
    return json.loads((path / "result.json").read_bytes())["rows"]


if "--dense" not in sys.argv:
    a = scan(root / "rain82silk112" / "scan105", control)
    b = scan(room / folder, room)
    assert len(a) == len(b) == 2544
    out = {}
    for x, y in zip(a, b, strict=True):
        assert all(x[k] == y[k] for k in ["id", "name", "j", "t", "mesh"])
        if not swing or x["name"] in (
            "chr_climb_move",
            "chr_climb_idle",
            "chr_craft_forge",
        ):
            assert x["drop"] == y["drop"]
        out.setdefault(x["name"], []).append([x["p99"], y["p99"], x["peak"], y["peak"]])
    assert len(out) == 159
    summary = {}
    for name, rows in out.items():
        assert len(rows) == 16
        z = np.array(rows)
        summary[name] = [
            *z[:, :2].mean(0),
            *z[:, 2:].max(0),
            int(sum(z[:, 1] > z[:, 0] + 1e-6)),
            int(sum(z[:, 3] > z[:, 2] + 1e-6)),
        ]
    z = np.array(list(summary.values()))
    print("p99, peak, worse", z.mean(0), z.max(0), z.sum(0)[4:])
    print("better,worse", sum(z[:, 1] < z[:, 0] - 1e-6), sum(z[:, 1] > z[:, 0] + 1e-6))
    print("worst", sorted(summary.items(), key=lambda p: p[1][1], reverse=True)[:5])
    (room / folder / "summary.json").write_text(json.dumps(summary, indent=2))
    if "--scan" in sys.argv:
        sys.exit()

old, new = [audit.load(f, p, room) for f, p in [("base", control), (candidate, room)]]
assert {r["name"] for r in new} == set(clips)
for x, y in zip(old, new, strict=True):
    assert all(x[k] == y[k] for k in ["name", "j", "t", "bones", "loads"])
    for p, q in zip(x["values"], y["values"], strict=True):
        assert p["n"] == q["n"] and q["seam"] < 1e-5
        assert p["columns"][-1]["root"] == q["columns"][-1]["root"]
        if not swing:
            assert p["columns"][-1] == q["columns"][-1]
metrics = {}
for name in clips:
    metrics[name] = []
    motion = []
    for data in [old, new]:
        rows = [
            audit.measure(p) for x in data if x["name"] == name for p in x["values"]
        ]
        print(name, len(rows))
        audit.summarize(rows)
        points = np.array(
            [[p["points"] for p in x["values"]] for x in data if x["name"] == name]
        )
        motion.append(np.diff(points.reshape(-1, 4, 9, 15, 3)[:, :, 2:, 4:], axis=0))
        metrics[name].append(
            dict(
                samples=len(rows),
                meanDrop=np.mean([r["drop"] for r in rows]),
                minDrop=min(r["drop"] for r in rows),
                bands=np.mean([r["bands"] for r in rows], 0).tolist(),
                strain=np.mean([r["strain"] for r in rows], 0).tolist(),
                peak=max(r["maxEdge"] for r in rows),
            )
        )
    metrics[name].append(
        dict(
            speed=np.linalg.norm(motion[1]) / np.linalg.norm(motion[0]),
            change=np.linalg.norm(motion[1] - motion[0]) / np.linalg.norm(motion[0]),
        )
    )
(room / candidate / "metrics.json").write_text(
    json.dumps(metrics, indent=2, allow_nan=False)
)
audit.contacts(candidate, room=room, control=control)
