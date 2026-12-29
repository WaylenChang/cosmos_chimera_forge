"""Audit 807 live test data, retaining every retry and boundary."""

from collections import Counter
from pathlib import Path
from statistics import median
import json
import math
import os


BASE = Path(__file__).resolve().parents[2] / "Art/_incoming"
suffix = (
    "c"
    if os.environ.get("AMEMORI807_C") == "1"
    else "b"
    if os.environ.get("AMEMORI807_B") == "1"
    else ""
)
OUT = BASE / ("motion797/room807" + suffix)
pins = json.loads(
    (BASE / f"astraArt18/fitting/motion807{suffix}/807.json").read_bytes()
)["inputs"]


def read(p):
    return json.loads(p.read_bytes())


def test(p):
    d = read(p)
    if "marks" not in d:
        return
    assert read(p.parent / "pins.json") == pins and read(p.parent / "errors.json") == []
    m = d["marks"]
    n = len(m) - 1
    a, b = m[0], m[-1]
    dt = (b["now"] - a["now"]) / 1000
    seq = [(x, y) for x, y in zip(m, m[1:])]
    gaps = [y["now"] - x["now"] for x, y in seq]
    boundaries = [
        y["now"] - x["now"]
        for x, y in seq
        if (x["clip"], x["phase"]) != (y["clip"], y["phase"])
    ]
    peak = max(range(n + 1), key=lambda i: m[i]["debt"])
    recovered = next(
        (x["now"] - m[peak]["now"] for x in m[peak:] if x["debt"] < 1 / 30), None
    )
    workers = {k: w["done"] - d["start"][k]["done"] for k, w in d["end"].items()}
    assert len(workers) == 3 and all(
        w["sent"] == w["done"] and w["errors"] == 0 for w in d["end"].values()
    )
    same = all(y[k] == x[k] + 1 for x, y in seq for k in ["body", "paints", "steps"])
    same &= all(
        len(x["lanes"]) == 3
        and all(z > 0 and z == a["lanes"][i] + j for i, z in enumerate(x["lanes"]))
        for j, x in enumerate(m)
    )
    same &= all(abs((y["t"] - x["t"]) * 30 - 1) < 1e-6 for x, y in seq)
    same &= all(z == n for z in workers.values()) and a["initial"] == b["initial"]
    fps = n / dt
    passed = (
        same
        and dt >= 20
        and 30 <= fps < 30.09
        and max(a["debt"], b["debt"]) < 1 / 30
        and b["debt"] - a["debt"] <= 0.001
        and min(x["triangles"] for x in m) > 0
    )
    assert passed == d["summary"]["pass"], p
    return dict(
        run=p.parent.name + "/" + p.name,
        sequence=d["summary"]["preset"],
        seconds=dt,
        frames=n,
        fps=fps,
        physics=(b["steps"] - a["steps"]) / dt,
        workers=workers,
        ordered=same,
        median=median(gaps),
        p95=sorted(gaps)[math.ceil(0.95 * n) - 1],
        worst=max(gaps),
        late=sum(g > 2000 / 30 for g in gaps),
        cold=d["warm"]["initialDebt"] * 1000,
        debt=[x["debt"] * 1000 for x in (a, b, m[peak])],
        recovery_ms=recovered,
        max_boundary=max(boundaries, default=0),
        passes=passed,
        clips=dict(Counter(x["clip"] for x in m)),
        draws=d["summary"]["drawRange"],
    )


def report():
    data = []
    for folder in sorted(OUT.iterdir()):
        if not folder.is_dir() or not folder.name.startswith(("live-", "control-")):
            continue
        paths = sorted(folder.glob("timing-*.json")) or [folder / "timing.json"]
        for p in paths:
            data.append(test(p))
    assert data and all(data)
    (OUT / "timings.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8"
    )
    md = [
        "# 807 live playback",
        "",
        "Sequential foreground playback at 1160 × 820, DPR 1 and 1×. Counts include only fresh renders. Intervals and debt are in milliseconds. Timing and pacing are reported independently.",
        "",
        "| Sequence | Frames | FPS | Steps/s | Median | p95 | Worst | Over 66.67 | Debt start / end / peak | Interval |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for r in data:
        debt = " / ".join(f"{x:.2f}" for x in r["debt"])
        line = (
            f"| [{r['sequence']}]({r['run']}) | {r['frames']} | {r['fps']:.3f} | {r['physics']:.3f} | "
            f"{r['median']:.1f} | {r['p95']:.1f} | {r['worst']:.1f} | {r['late']} | {debt} | "
            f"{'Pass' if r['passes'] else 'Miss'} |"
        )
        print(line)
        md.append(line)
    (OUT / "timing.md").write_text("\n".join(md) + "\n", encoding="utf8")


if __name__ == "__main__":
    report()
