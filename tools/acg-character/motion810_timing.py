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


def phases(raw):
    """Compare consecutive submissions, separating non-overlapping boundaries."""
    rows = []
    for key in ("cold", "marks"):
        records = raw[key]
        for i, (a, b) in enumerate(zip(records, records[1:]), 1):
            gap = b["draw"] - a["draw"]
            if gap <= 2000 / 30 or not b.get("timing810"):
                continue
            timeline = [a["draw"], *b["timing810"], b["draw"]]
            if any(t is None for t in timeline):
                continue
            durations = [v - u for u, v in zip(timeline, timeline[1:])]
            if min(durations) < 0:
                # An invalidation repaint has no separate physical sample.
                continue
            rows.append(
                dict(
                    window=key,
                    index=i,
                    clip=b["clip"],
                    phase=b["phase"],
                    time=b["t"],
                    gap=gap,
                    durations=durations,
                )
            )
    return rows


def summarize(tag):
    out = BASE / ("motion797/room" + tag)
    meta = "810.json"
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
                phases=phases(raw),
                worker_means_ms=stats,
                warm_recovery_ms=ticks[0]["now"] - raw["warm"]["now"],
                submit_hz=1000 * n / sum(intervals),
                worst_at=ticks[1 + intervals.index(max(intervals))]["t"],
            )
            cold = raw["cold"]
            boot = read(path / "boot.json")
            assert boot["phase"] == "ready" and len(boot["samples"]) > 0
            r.update(
                navigation_ms=boot["ready"],
                prepare_ms=boot["ready"] - boot["begin"],
                entry_ms=cold[0]["draw"] - raw["first"],
                cold_peak_ms=1000 * max(x["debt"] for x in cold),
                first96=distribution(
                    [v["draw"] - u["draw"] for u, v in zip(cold, cold[1:])]
                ),
                first96_observer=distribution(
                    [v["now"] - u["now"] for u, v in zip(cold, cold[1:])]
                ),
                cold_steps=cold[-1]["steps"] - raw["initial"],
                # A snapshot before the render hook is installed has no
                # associated lane observations. Do not certify such a row.
                entry_unobserved=sum(len(x["lanes"]) != 3 for x in cold),
                cold_ordered=all(
                    len(u["lanes"]) == len(v["lanes"]) == 3
                    and v["steps"] == u["steps"] + 1
                    and v["body"] == u["body"] + 1
                    and all(
                        q == prior + 1
                        for prior, q in zip(u["lanes"], v["lanes"], strict=True)
                    )
                    for u, v in zip(cold, cold[1:])
                ),
                transport=raw["summary"]["transport"],
            )
            # The final entry mark is also the first sustained mark when
            # recovery required no extra steps. Preserve both original arrays.
            r["through"] = None
            if (
                r["cold_ordered"]
                and r["ordered"]
                and cold[-1]["draw"] == ticks[0]["draw"]
                and cold[0]["steps"] == raw["initial"]
                and r["cold_steps"] == 96
            ):
                full = cold[:-1] + ticks
                spans = [b["draw"] - a["draw"] for a, b in zip(full, full[1:])]
                assert (
                    len(spans) == full[-1]["steps"] - full[0]["steps"]
                    and min(spans) > 0
                )
                r["through"] = dict(
                    steps=len(spans),
                    seconds=sum(spans) / 1000,
                    submitted_hz=len(spans) * 1000 / sum(spans),
                    p99=sorted(spans)[math.ceil(0.99 * len(spans)) - 1],
                    over50=sum(x > 50 for x in spans),
                    **distribution(spans),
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
            f"| [{r['sequence']}]({r['run']}) | {r['frames']} | {r['fps']:.6f} | {r['physics']:.6f} | "
            f"{r['median']:.1f} | {r['p95']:.1f} | {r['worst']:.1f} | {r['late']} | "
            f"{sub['p95']:.1f} | {sub['worst']:.1f} | {sub['late']} | {debt} | {r['cold']:.1f} | "
            f"{'Pass' if r['passes'] else 'Miss'} |"
        )
        print(row)
        md.append(row)
    md += [
        "",
        "## Entry and switches",
        "",
        "One page per run directory. Navigation includes asset loading, disposable warm-up and a new mount. The live clock starts after readiness. Subsequent sequences on that page measure switches. The first 96 steps below precede the sustained window, in milliseconds.",
        "",
        "| Sequence | Navigation | Preparation | Worst submission | Worst observer | Peak debt | Debt at 96 | Ordered | Unobserved |",
        "|---|---:|---:|---:|---:|---:|---:|---|---:|",
    ]
    for r in data:
        md.append(
            f"| {r['sequence']} | {r['navigation_ms']:.1f} | {r['prepare_ms']:.1f} | {r['first96']['worst']:.1f} | {r['first96_observer']['worst']:.1f} | {r['cold_peak_ms']:.1f} | {r['cold']:.1f} | {r['cold_ordered']} | {r['entry_unobserved']} |"
        )
    md.extend(
        [
            "",
            "## From entry through the last measurement",
            "",
            "Submission rate from the preceding pose through all 96 start steps and the sustained interval. Includes the cost of the first step and any initial switch. Only rows with complete consecutive body and worker counters and an identical shared boundary qualify. These figures supplement the strict observer gate above.",
            "",
            "| Sequence | Fresh steps | Seconds | Submissions/s | p95 | p99 | Worst | >50 | >66.67 |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for r in data:
        v = r["through"]
        if v is None:
            md.append(f"| {r['sequence']} | Incomplete | — | — | — | — | — | — | — |")
        else:
            md.append(
                f"| {r['sequence']} | {v['steps']} | {v['seconds']:.3f} | {v['submitted_hz']:.5f} | {v['p95']:.2f} | {v['p99']:.2f} | {v['worst']:.2f} | {v['over50']} | {v['late']} |"
            )
    if any(r["phases"] for r in data):
        md.extend(
            [
                "",
                "## Submission gaps above 66.67 ms",
                "",
                "Segments run from the previous submission to step start, through the new pose and dispatch, to presentation entry, through the worker commit, then through render submission. Several workers run in parallel during the pose and pending periods. These wall times do not identify the cause of a wait. Cold includes preset changes. Marks indicate the sustained interval.",
                "",
                "| Sequence | Window / step | Clip | Phase | Gap | Before step | Pose | Pending | Commit | Render |",
                "|---|---|---|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for r in data:
            for e in r["phases"]:
                values = " | ".join(f"{v:.2f}" for v in e["durations"])
                md.append(
                    f"| {r['sequence']} | {e['window']} / {e['index']} | {e['clip']} | {e['phase']} | {e['gap']:.2f} | {values} |"
                )
    (out / "timing.md").write_text("\n".join(md) + "\n", "utf8")
    (out / "timings.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), "utf8"
    )


if __name__ == "__main__":
    for tag in sys.argv[1:] or ["810"]:
        assert tag.startswith("810")
        report(tag)
