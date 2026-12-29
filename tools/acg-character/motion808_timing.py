"""Recompute the inherited gate and report actual submission gaps independently."""

import json
import math
import sys
from statistics import median

import motion807_timing as previous
from motion807_timing import BASE, read


def distribution(seq):
    return dict(
        median=median(seq),
        p95=sorted(seq)[math.ceil(len(seq) * 0.95) - 1],
        worst=max(seq),
        late=sum(x > 2000 / 30 for x in seq),
    )


def events(ticks):
    """Record reset and observer outliers separately, including their neighbors."""
    rows = []
    for i, (a, b) in enumerate(zip(ticks, ticks[1:]), 1):
        observed = b["now"] - a["now"]
        submitted = b["draw"] - a["draw"]
        resets = [
            x - y for x, y in zip(b.get("resets", []), a.get("resets", []), strict=True)
        ]
        if max(observed, submitted) <= 2000 / 30 and not any(resets):
            continue
        rows.append(
            dict(
                index=i,
                clip=b["clip"],
                t=b["t"],
                resets=resets,
                observed=observed,
                submitted=submitted,
                wait_after_draw=b["now"] - b["draw"],
            )
        )
    return rows


def summarize(tag):
    out = BASE / ("motion797/room" + tag)
    meta = "807.json" if tag == "807b" else "808.json"
    pins = read(BASE / ("astraArt18/fitting/motion" + tag) / meta)["inputs"]
    previous.pins = pins
    data = []
    for path in sorted(out.iterdir()):
        if not path.name.startswith(("live-", "control-")):
            continue
        if not (path / "timing.json").exists():
            raise RuntimeError(f"Incomplete {path}")
        assert read(path / "errors.json") == []
        mount = read(path / "mount.json")
        assert mount["layer"] == "dressed" and mount["role"] == "amemori_sumiha"
        assert all(
            mount["outfit"][key] == "original"
            for key in ["middle", "bottoms", "pack", "hands", "ear", "hat", "footwear"]
        )
        for p in sorted(path.glob("timing-*.json")) or [path / "timing.json"]:
            r = previous.test(p)
            raw = read(p)
            ticks = raw["marks"]
            intervals = [b["draw"] - a["draw"] for a, b in zip(ticks, ticks[1:])]
            assert min(intervals) > 0
            n = len(intervals)
            s = raw["start"]
            e = raw["end"]
            stats = {k: (e[k]["work"] - s[k]["work"]) / n for k in s}
            r.update(
                submit=distribution(intervals),
                events=events(ticks),
                worker_means_ms=stats,
                warm_recovery_ms=ticks[0]["now"] - raw["warm"]["now"],
                submit_hz=1000 * n / sum(intervals),
                worst_at=ticks[1 + intervals.index(max(intervals))]["t"],
            )
            data.append(r)
    assert data
    return data


def report(tag):
    out = BASE / ("motion797/room" + tag)
    data = summarize(tag)
    md = [
        f"# {tag.upper()} live playback",
        "",
        "The audit measures fresh renders in the foreground with 1160 × 820 at DPR 1, original clothing and pack, at 1×. Durations are in milliseconds. The first set of gap columns uses the observer on animation callbacks. The second uses the timestamp at submission of each finished render. Neither measures display scanout.",
        "",
        "| Sequence | Steps | FPS | Steps/s | Median | p95 | Worst | >66.67 | Submit p95 | Submit worst | >66.67 | Debt start / end / peak | After 96 steps | Strict interval |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for r in data:
        sub = r["submit"]
        debt = " / ".join(f"{x:.2f}" for x in r["debt"])
        row = (
            f"| [{r['sequence']}]({r['run']}) | {r['frames']} | {r['fps']:.3f} | {r['physics']:.3f} | "
            f"{r['median']:.1f} | {r['p95']:.1f} | {r['worst']:.1f} | {r['late']} | "
            f"{sub['p95']:.1f} | {sub['worst']:.1f} | {sub['late']} | {debt} | {r['cold']:.1f} | "
            f"{'Pass' if r['passes'] else 'Miss'} |"
        )
        print(row)
        md.append(row)
    (out / "timing.md").write_text("\n".join(md) + "\n", "utf8")
    (out / "timings.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), "utf8"
    )


if __name__ == "__main__":
    for tag in sys.argv[1:] or ["808"]:
        assert tag in ["808", "808p", "808b", "808c", "808d", "808e"]
        report(tag)
