"""Attribute intervals on diagnostic runs. Never use this trace for acceptance."""

import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median


def analyze(path):
    d = json.loads(path.read_bytes())
    trace = d["log"]
    print(path.parent.name, d["device"], d["summary"]["preset"])
    phases = defaultdict(list)
    rows = []
    last = None
    prev = None
    stamp = None
    durations = {}
    for t, k, *data in trace:
        if k == "raf":
            continue
        if stamp is not None:
            delta = t - stamp
            label = (
                k if k != "begin" else ("draw_setup" if prev == "skirt415" else "idle")
            )
            durations[label] = durations.get(label, 0) + delta
        prev = k
        stamp = t
        if k != "submitted":
            continue
        if last and data[0] > 3.2:
            durations["gap"] = t - last[0]
            durations["heapMB"] = (data[2] - last[1][2]) / 1e6
            durations["bodyWait"] = data[3] - last[1][3]
            for j, lane in enumerate(["L", "R", "W"]):
                for i, name in enumerate(
                    ["work", "wait", "total", "1", "2", "3", "4", "5", "6", "7"]
                ):
                    p = 4 + 10 * j + i
                    durations[lane + name] = data[p] - last[1][p]
            for name, n in durations.items():
                phases[name].append(n)
            rows.append((durations["gap"], data[0], durations))
        last = (t, data)
        durations = {}
    print("name mean median p95 max")
    for k, x in phases.items():
        if max(x) < 0.25:
            continue
        print(
            k,
            *(
                round(v, 2)
                for v in (mean(x), median(x), sorted(x)[int(0.95 * len(x))], max(x))
            ),
        )
    for gap, sec, d in sorted(rows, reverse=True)[:10]:
        print(
            round(sec, 3),
            {
                k: round(v, 1)
                for k, v in d.items()
                if abs(v) > 4
                and not k[-1].isdigit()
                or k in ("sleeves415", "pack415", "ornaments415", "skirt415")
            },
        )


if __name__ == "__main__":
    for variant in sys.argv[1:] or ["807b"]:
        for p in sorted(
            (
                Path(__file__).resolve().parents[2]
                / "Art/_incoming/motion808/profile"
                / variant
            ).glob("live-*/timing.json")
        ):
            analyze(p)
