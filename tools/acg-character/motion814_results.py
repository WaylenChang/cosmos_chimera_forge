"""Audit every interval, including the very first physical tick, and report missed gates."""

import os
import sys
import numpy as np
from unittest.mock import patch
from motion814_stage import HOME, OUT, read, write
from motion813_summary import REQUIRED, split_frame
import motion812_evidence as gate


def motion(folder):
    entries = read(folder / "poses.json")
    initial = entries[0]["marks"][-1]

    def coords(r):
        return np.array(r["pts"]["relative"]).reshape(4, 4).T[:3, 3]

    records = []
    last = None
    for e in entries:
        assert not e["remount"]
        steps = e["marks"]
        for r in steps:
            assert r["same"] and r["gear"] and r["triangles"] > 0
            assert len(r["lanes"]) == 3
            if last:
                assert r["body"] == last["body"] + 1
                assert all(
                    y == x + 1 for x, y in zip(last["lanes"], r["lanes"], strict=True)
                )
            last = r
        records.append(
            dict(
                clip=e["name"],
                ticks=len(steps),
                blend=sum(s["blend"] for s in steps),
                maxGripMM=max(
                    float(np.linalg.norm(coords(s) - coords(initial)) * 1000)
                    for s in steps
                ),
            )
        )
    return records


def summary(dest):
    items = read(dest / "review.json")
    evidence = []
    for item in items:
        tag = item["tag"]
        task = item["task"]
        root = HOME / tag / item["receipt"]
        assert not read(root / "errors.json")
        if task in ["audit:alert", "audit:joins"]:
            write(dest / "joins.json", motion(root))
        if "cold" not in item:
            continue
        with patch.object(gate, "HOME", HOME):
            assert gate.timing(tag, item) == item["screen"]
        raw = read(root / "data.json")["raw"][:727]
        if task in REQUIRED:
            assert {"chr_" + key for key in REQUIRED[task]} <= {r["clip"] for r in raw}
        c, w = item["cold"], item["warm"]
        for win in (c, w):
            assert win["pass"] == (
                win["ordered"]
                and win["dt"] >= 20
                and 30 <= win["fps"] < 30.09
                and max(win["end"], win["entry"]) < 1000 / 30
                and win["end"] - win["entry"] <= 1
            )
        assert item["errors"] == [0] * 3
        assert item["continuous"] == (c["pass"] and w["pass"] and not c["late"])
        detail = []
        for i in sorted({1, *item["screen"]["cold"]["late"]}):
            x = split_frame(raw, i)
            if "finish814" in raw[i]:
                finished = max(raw[i]["finish814"])
                _, end, enter, _ = raw[i]["timing810"]
                x.update(
                    remainingWorkMS=round(max(0, finished - end), 3),
                    deliveryMS=round(enter - max(finished, end), 3),
                )
            detail.append(x)
        evidence.append(
            dict(
                tag=tag,
                task=task,
                cold=c,
                warm=w,
                cpu=item["cpu"],
                continuous=item["continuous"],
                late=detail,
            )
        )
        print(
            tag,
            task,
            round(c["fps"], 5),
            round(w["fps"], 5),
            round(c["first"], 3),
            round(c["worst"], 3),
            c["late"],
            w["late"],
            item["continuous"],
        )
    record = dict(
        intervals=726 * len(evidence),
        continuous=sum(x["continuous"] for x in evidence),
        late=sum(x["cold"]["late"] for x in evidence),
        tests=evidence,
    )
    write(dest / "evidence.json", record)
    return record


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(motion(HOME / sys.argv[1]))
    else:
        summary(OUT / os.environ.get("BATCH814", "timing"))
