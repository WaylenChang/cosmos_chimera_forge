"""Locate the last long observer gap within a rolling Chrome trace."""

import json
import sys
from collections import Counter
from pathlib import Path
from datetime import datetime


def inspect(path):
    events = json.loads((path / "timeline.json").read_bytes())
    data = json.loads((path / "timing.json").read_bytes())
    observed = data["marks"]
    j = max(
        range(1, len(observed)),
        key=lambda j: observed[j]["now"] - observed[j - 1]["now"],
    )
    a, b = observed[j - 1 : j + 1]
    start, finish = a["now"], b["now"]
    threads = {(p, t): label for p, t, ts, d, n, label in events if n == "thread_name"}
    stamps = [
        (ts, msg)
        for p, t, ts, d, n, msg in events
        if n == "TimeStamp" and msg and msg.startswith("frame")
    ]
    print(
        path.name,
        data["summary"]["preset"],
        "gap",
        round(finish - start, 2),
        "at",
        b["clip"],
        b["t"],
    )
    print(
        "Start",
        datetime.fromtimestamp((data["epoch"] + start) / 1000),
        "draw",
        round(b["draw"] - start, 1),
    )
    print(
        "Independent heartbeat",
        [
            (round(t - start), round(v))
            for t, v in data["heartbeat"]
            if start - 20 <= t <= finish + 50
        ],
    )
    print(
        "Main",
        [
            (round(t - start, 1), k)
            for t, k, *_ in data["log"]
            if start - 1 < t < finish + 2
            and (k == "raf" or k == "submitted" or k == "renderer")
        ][-28:],
    )
    if not stamps:
        print("No trace markers")
        return
    end_mark = max(t for t, k, *_ in data["log"] if k == "raf")
    anchor = stamps[-1][0] / 1000 - end_mark
    print(
        "Coverage ms",
        round(stamps[0][0] / 1000 - anchor - start),
        round(stamps[-1][0] / 1000 - anchor - finish),
    )
    if stamps[0][0] / 1000 - anchor > start + 1:
        return
    rows = []
    activity = Counter()
    for p, t, ts, d, n, msg in events:
        if not d:
            continue
        u = ts / 1000 - anchor - start
        v = d / 1000
        if u > finish - start or u + v < 0:
            continue
        who = threads.get((p, t), str(t))
        activity[who] += 1
        if v > max(10, 0.15 * (finish - start)):
            rows.append((round(v, 1), round(u, 1), who, n))
    print("Busy", activity.most_common(10))
    for row in sorted(rows, reverse=True)[:22]:
        print(*row)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2] / "Art/_incoming/motion808/profile"
    for t in sys.argv[1:] or ["808b"]:
        for f in sorted((root / t).glob("live-*/timeline.json")):
            if "heartbeat" in (f.parent / "timing.json").read_text("utf8"):
                inspect(f.parent)
