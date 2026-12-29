"""Reuse the 822D menu and capture probes on a verified 823 sibling."""

import sys
from unittest.mock import patch
import subprocess
from motion823_stage import base, c, read, write, OUT, STAGE, HERE, TAG, verify
from motion822_joins import evaluate
import motion822_mounted as mounted

CONTROL = base.OUT / "check-1798427374229"


def raw():
    prior = read(base.OUT / "raw-joins.json")["after"]
    current = evaluate(c.Study(STAGE), read(CONTROL / "menu.json"))
    assert list(current) == list(prior)
    diffs = []
    for name, rows in current.items():
        assert len(rows) == len(prior[name])
        for old, new in zip(prior[name], rows):
            assert all(
                old[k] == new[k]
                for k in ("source", "destination", "method", "fromTick", "toTick")
            )
            diffs.append((new["method"], new["source"], old["raw"], new["raw"]))
    assert len(diffs) == 415
    write(OUT / "raw-joins.json", dict(before=prior, after=current))
    for m in sorted({d[0] for d in diffs}):
        pairs = [(k, a, b) for method, k, a, b in diffs if method == m]
        print(
            m,
            len(pairs),
            sum(a["flag"] for _, a, b in pairs),
            sum(b["flag"] for _, a, b in pairs),
            sum(b["flag"] and not a["flag"] for _, a, b in pairs),
        )
        if m == "segment":
            print(
                [
                    (k, a["gap"], b["gap"])
                    for k, a, b in pairs
                    if b["gap"][0] > a["gap"][0] + 1
                ][:8]
            )


def capture():
    verify()
    old = set(OUT.glob("check-*"))
    subprocess.run(
        ["node", "motion823_views.cjs", TAG], cwd=HERE, check=True, timeout=200
    )
    (trial,) = set(OUT.glob("check-*")) - old
    assert read(trial / "menu.json") == read(CONTROL / "menu.json")
    with patch.object(mounted, "OUT", OUT):
        mounted.compare(CONTROL, trial)


if __name__ == "__main__":
    if "--raw" in sys.argv:
        raw()
    if "--capture" in sys.argv:
        capture()
