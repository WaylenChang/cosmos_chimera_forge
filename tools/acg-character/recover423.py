"""Recover the last 423 reporting failure without repeating the recordings."""

import json
import stage423 as stage
import time415
import audit416
from measure328 import read


def recover():
    root = stage.ROOM
    job = root.parent / "review423_1798224659674480000"
    pin = stage.check(False)["inputs"]["studio.js"]
    paths = [root / name for name in (job / "receipts.txt").read_text().splitlines()]
    paths.append(root / "live1798225013162064600")
    assert len(set(paths)) == 10
    for d in paths:
        served = read(d, "served")
        assert served["studio.js"] == pin
        assert served["amemori_sumiha-astra_fit.glb"] == stage.release.digest(
            root / "amemori_sumiha.glb"
        )
        assert read(d, "mount") == read(paths[0], "mount")
    motion = {}
    for d in paths[:2]:
        rows = read(d, "result")["snapshots"]
        for r in rows:
            assert [x["count"] for x in r["insets"]] == [22, 20]
            assert max(x["err"] for x in r["insets"]) < 1e-6
        motion.update(read(d, "seams423"))
    checks = {}
    for d in paths[2:5]:
        assert read(d, "catalog") == audit416.catalog
        clips = read(d, "result")
        for name, m in audit416.paths(clips, d, {}).items():
            assert name not in checks
            checks[name] = dict(m, folder=d.name)
    for d in paths[5:]:
        time415.summary(d, insets=True)
        report = read(d, "timing415")
        row = checks[report["clip"]]
        assert "live" not in row
        row["live"] = report
    assert set(checks) == set(motion) and len(checks) == 5
    assert all("live" in r for r in checks.values())
    (root / "recovery423.json").write_text(
        json.dumps(dict(checks=checks, motion=motion), indent=2)
    )
    for name, m in checks.items():
        r = m["live"]
        print(
            name,
            m["poses"],
            m["arm"],
            m["leg"],
            m["wall"],
            round(m["sleeveLength"], 1),
            round(m["peaks"][7][0], 2),
            *(round(r[k], 3) for k in ["fps", "hz", "p95", "worst", "peak"]),
            r["passed"],
        )


if __name__ == "__main__":
    recover()
