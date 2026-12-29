"""Recheck stage identity, worker progress, camera evidence and motion branches after the jobs exit."""

from motion802_stage import read, write, m, OUT, META, STAGE, URL, ENTRY, Before, np
import base64
from PIL import Image
import io


def pixel_delta():
    pair = read(OUT / "parity-camera.json")
    a, b = [
        read(folder / pair[role] / "result.json")
        for folder, role in [(Before.STAGE, "control"), (STAGE, "trial")]
    ]
    assert a["snapshots"] == b["snapshots"] and len(a["snapshots"]) == 98

    def decode(url):
        return np.asarray(
            Image.open(io.BytesIO(base64.b64decode(url.split(",")[1]))), dtype=np.int16
        )

    diffs = []
    for u, v in zip(a["images"], b["images"], strict=True):
        d = decode(v) - decode(u)
        mask = (d != 0).any(2)
        diffs.append(
            dict(
                n=int(mask.sum()),
                max=int(abs(d).max()),
                xy=[
                    [int(j), int(i), d[i, j].tolist()] for i, j in zip(*mask.nonzero())
                ],
            )
        )
    write(OUT / "pixels.json", diffs)
    return sum(d["n"] for d in diffs), max(d["max"] for d in diffs)


def audit():
    pins = read(META)
    m.room.verify(STAGE, True, pins, URL, ENTRY)
    assert pins["inputs"] == read(OUT / "verified.json")["inputs"]
    ui = read(OUT / "switch.json")
    assert [r["name"] for r in ui["samples"]] == [
        r["clip"] for r in read(OUT / "trial.json")
    ]
    assert ui["clip"] == "chr_idle"
    program = read(OUT / "program.json")
    assert (
        program["sha256"] == m.digest(OUT / program["name"])
        and len(program["shots"]) == 20
    )
    assert program["frames"] == sum(r["frames"] for r in program["shots"])
    for folder in {s["folder"] for s in program["shots"]}:
        clips = read(STAGE / folder / "result.json")
        for item in program["shots"]:
            if item["folder"] == folder:
                assert any(
                    d["clip"] == item["clip"] and d["n"] == item["frames"]
                    for d in clips
                )
    px, delta = pixel_delta()
    lines = [
        "# Amemori 802 playback observations",
        "",
        "Each row measures the dressed room at 1160 × 820, DPR 1, 1×. The first 96 steps and subsequent natural catch-up precede the interval. Each interval counts new renders and current physical ticks, with one body completion and three matching clothing completions per new render. All times except the duration column are milliseconds. Late means over 66.67 ms.",
        "",
        "| Action | Seconds | Frames | FPS and Hz | Median | p95 | Longest | Late | At 96 | Debt in | Peak | Debt out | Recovery | Strict pass |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    rows = []
    for file in sorted(OUT.glob("live*.json")):
        r = read(file)
        path = STAGE / r["folder"]
        d = read(path / "result.json")
        assert r["served"] == read(path / "served.json")
        assert all(
            pins["inputs"][k.replace("-astra_fit", "")] == v
            for k, v in r["served"].items()
        )
        marks = d["marks"]
        n = len(marks) - 1
        assert n == r["frames"] and d["clip"] == r["clip"] and r["hz"] == r["fps"]
        for k in ["steps", "body", "paints"]:
            assert all(b[k] == a[k] + 1 for a, b in zip(marks, marks[1:])), k
        assert set(d["end"]) == {"Left", "Right", "waist"}
        for k, end in d["end"].items():
            assert (
                end["sent"] == end["done"]
                and end["done"] - d["start"][k]["done"] == n
                and end["errors"] == 0
            )
        gap = np.diff([p["now"] for p in marks])
        assert int((gap > 2000 / 30).sum()) == r["late"]
        peak = max(range(n + 1), key=lambda i: marks[i]["debt"])
        t = next(
            (p["now"] - marks[peak]["now"] for p in marks[peak:] if p["debt"] < 1 / 30),
            None,
        )
        tail = "open" if t is None else f"{t:.1f}"
        lines.append(
            f"| [{r['clip'][8:]}]({file.name}) | {r['seconds']:.3f} | {n} | {r['fps']:.3f} | {r['median']:.2f} | {r['p95']:.2f} | {r['worst']:.2f} | {r['late']} | {1000 * r['warmed']['initialDebt']:.1f} | {1000 * r['start']:.2f} | {1000 * r['peak']:.2f} | {1000 * r['end']:.2f} | {tail} | {r['passed']} |"
        )
        rows.append(r)
    assert len(rows) >= 4
    lines.extend(
        [
            "",
            f"Across {len(rows)} trials there were {sum(r['frames'] for r in rows):,} fresh frames and {sum(r['late'] for r in rows)} gaps over two ticks. The figures refer to viewer submissions. Display scanout and runtime gameplay have separate acceptance criteria.",
            "",
            f"Bone and visible mesh hashes and recorded strap loads matched 800 across 98 observations. Across ten paired 320 × 320 thumbnails, {px} pixel positions differed with a maximum channel difference of {delta}. See [the pixel report](pixels.json). The [801 scheduling trial](../room801/review.log) failed its step assertion and was excluded from the 802 player.",
        ]
    )
    (OUT / "measurements.md").write_text("\n".join(lines) + "\n", "utf8")
    print("\n".join(lines))


if __name__ == "__main__":
    audit()
