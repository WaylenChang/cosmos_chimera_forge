"""Summarize saved evidence without polling or starting another browser."""

import io
import base64
import numpy as np
from PIL import Image
from motion797_stage import ROOT, OUT, STAGE, Prev, REV, m, read, write


def contact():
    rows = {r["clip"]: r for r in read(OUT / "trial.json")}
    previous, first = (
        read(ROOT / folder / "screen-_roll.json") for folder in ["travel", "stride"]
    )
    final = first.copy()
    for f in (ROOT / "stride2").glob("screen-*.json"):
        for k, v in read(f).items():
            if k in final:
                final[k] = v
    assert len(final) == 38 and all(
        rows[k]["source"]
        == v["source"]
        == m.digest(ROOT / rows[k]["folder"] / rows[k]["file"])
        for k, v in final.items()
    )

    def count(s):
        return len([r for r in s.values() if r["body"] or r["upper"] or r["digits"]])

    r = dict(
        original=count(previous),
        intermediate=count(first),
        current=count(final),
        poses=sum(len(v["picks"]) for v in final.values()),
        screen=final,
    )
    assert not r["current"] and r["poses"] == 304
    write(OUT / "roll.json", r)


def pixels():
    if not (OUT / "parity-camera.json").exists():
        return
    pair = read(OUT / "parity-camera.json")
    x, y = [
        read(p / pair[key] / "result.json")
        for p, key in [(Prev.STAGE, "control"), (STAGE, "trial")]
    ]
    assert x["snapshots"] == y["snapshots"] and len(x["snapshots"]) == 71

    def image(src):
        return np.array(
            Image.open(io.BytesIO(base64.b64decode(src.split(",")[1])))
        ).astype("int16")

    table = []
    for i, (a, b) in enumerate(zip(x["images"], y["images"], strict=True)):
        u, v = image(a), image(b)
        delta = abs(u - v)
        mask = delta.max(2) > 0
        table.append(
            dict(
                n=int(mask.sum()),
                peak=int(delta.max()),
                points=[
                    [int(c), int(r), (v[r, c] - u[r, c]).tolist()]
                    for r, c in zip(*np.where(mask))
                ],
            )
        )
    write(OUT / "pixels.json", table)
    return len(table), sum(q["n"] for q in table), max(q["peak"] for q in table)


def report():
    assert REV == 800
    contact()
    raw = []
    lines = [
        "# Amemori 800 · live receipts",
        "",
        "The 1× runs use the original 1160 × 820 room at DPR 1 and the full outfit. The 96-step warm-up and any subsequent catch-up precede each measured interval. Each paint consumes one new fixed step. The three workers must complete one matching job per step. A late interval is longer than 66.67 ms. Values in the debt and gap columns are milliseconds. The strict pass column is the unmodified time415 result.",
        "",
        "| Action | Seconds | Steps | FPS / Hz | Debt in / out | Peak debt | Recovery | Gap median / p95 / worst | Late | Strict pass |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for f in sorted(OUT.glob("live*.json")):
        r = read(f)
        data = read(STAGE / r["folder"] / "result.json")
        marks = data["marks"]
        j = int(np.argmax([v["debt"] for v in marks]))
        after = next(
            (k for k in range(j, len(marks)) if marks[k]["debt"] < 1 / 30), None
        )
        recovery = (
            "open"
            if after is None
            else str(round(marks[after]["now"] - marks[j]["now"]))
        )
        assert set(r["workers"].values()) == {r["frames"]} and r["fps"] == r["hz"]
        lines.append(
            f"""| [{r["clip"][8:]}]({f.name}) | {r["seconds"]:.3f} | {r["frames"]} | {r["fps"]:.3f} | {1000 * r["start"]:.2f} / {1000 * r["end"]:.2f} | {1000 * r["peak"]:.1f} | {recovery} | {r["median"]:.2f} / {r["p95"]:.2f} / {r["worst"]:.2f} | {r["late"]} | {r["passed"]} |"""
        )
        raw.append(r)
    print(*lines[6:], sep="\n")
    lines += [
        "",
        "Recovery measures time from the peak to the first recorded debt below one tick. Each step count also applies separately to the waist and both sleeve workers. Initial debt at the warm-up checkpoint and the length of catch-up are retained in the linked raw receipts. No interval establishes display scanout or uninterrupted timing for other actions.",
        "",
    ]
    if raw:
        lines += [
            "| Action | Debt after 96 steps (ms) | Steps through warm-up and catch-up | Draws | Triangles |",
            "|---|---:|---:|---:|---:|",
        ]
        for r in raw:
            lines.append(
                f"""| {r["clip"][8:]} | {r["warmed"]["initialDebt"] * 1000:.1f} | {r["warmed"]["warmed"]} | {r["draws"]["calls"]} | {r["draws"]["triangles"]} |"""
            )
        lines.append("")
    scores = pixels()
    if scores:
        n, bad, peak = scores
        lines += [
            "## Comparison",
            "",
            f"[Matching controls](parity-camera.json) cover 71 controlled ticks on unchanged 796 sword and guard clips. Visible position and normal hashes, loads, clocks and bone matrix hashes match at all 71 ticks. Across {n} images at 320 × 320, {bad} pixels differed with peak channel difference {peak}. [Coordinates and exact deltas](pixels.json) are retained.",
            "",
        ]
        print("pixels", scores)
    lines += [
        "## Earlier trials",
        "",
        "The 796 control previously produced 28.64 fresh frames and physics steps per second with 906 ms of additional debt. On 797 the 796 sword loop averaged 29.97 and accumulated 21.8 ms. On 798 three of four intervals passed, with a late start for the dual wheel. The initial 798 parity tool began at 0.3 s and stopped. The rerun explicitly selected the motion, began at zero and matched camera settings. On 799 the dual wheel achieved 22.84 during concurrent CPU-heavy skin checks and the complete sword turn passed with two late paints. The 800 timing suite ran before its controlled capture and selector checks. These runs use different motion and machine loads. They cannot isolate an individual optimization.",
        "",
    ]
    if (OUT / "smoke.json").exists():
        o = read(OUT / "smoke.json")
        lines.append(
            f"Selection on 800 covered [these {len(o['samples'])} equipped examples](smoke.json), 49 dual permutations, five standard shield selections and idle restoration. The [264-selector sweep](../room798/switch.json) applies to 798 only."
        )
    (OUT / "measurements.md").write_text("\n".join(lines) + "\n", "utf8")


if __name__ == "__main__":
    report()
