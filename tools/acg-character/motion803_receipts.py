"""Recheck each 803 timing receipt against its raw marks and worker completions."""

from motion803_stage import OUT, META, STAGE, Before, m, read, write, np
import base64
import io
from PIL import Image


def audit():
    pins = read(META)["inputs"]
    assert read(OUT / "verified.json")["inputs"] == pins
    rows = []
    for file in sorted(OUT.glob("live*.json")):
        r = read(file)
        assert all(
            pins[k.replace("-astra_fit", "")] == digest
            for k, digest in r["served"].items()
        )
        data = read(STAGE / r["folder"] / "result.json")
        marks = data["marks"]
        n = len(marks) - 1
        assert all(
            b["steps"] == a["steps"] + 1 and b["paints"] == a["paints"] + 1
            for a, b in zip(marks, marks[1:])
        )
        assert n == r["frames"] == marks[-1]["body"] - marks[0]["body"]
        assert set(data["end"]) == {"Left", "Right", "waist"}
        for name, worker in data["end"].items():
            assert (
                worker["done"] == worker["sent"]
                and worker["done"] - data["start"][name]["done"] == n
                and not worker["errors"]
            )
        gap = np.diff([v["now"] for v in marks])
        assert r["late"] == int(sum(gap > 2000 / 30))
        peak = max(range(n + 1), key=lambda i: marks[i]["debt"])
        recovered = next(
            (v["now"] - marks[peak]["now"] for v in marks[peak:] if v["debt"] < 1 / 30),
            None,
        )
        assert (
            r["seconds"] >= 20
            and r["fps"] >= 30
            and abs(r["fps"] / 30 - 1) < 0.003
            and r["end"] - r["start"] <= 0.001
            and max(r["start"], r["end"]) < 1 / 30
        ) == r["passed"]
        rows.append(dict(**r, recovery=recovered))
    lines = [
        "# Amemori 803 live playback",
        "",
        "Dressed viewer at 1×, 1160 × 820 and DPR 1. Each fresh render advanced one fixed step, the body and all three garment workers. Cold debt was measured at 96 steps. Timed intervals began after natural catch-up. Late counts gaps over 66.67 ms. Times other than interval duration are in milliseconds.",
        "",
        "| Action | Seconds | Fresh | FPS | Physics Hz | Median | p95 | Worst | Late | Cold | Start debt | Peak debt | End debt | Recovery | Strict pass |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        rec = "open" if r["recovery"] is None else f"{r['recovery']:.1f}"
        lines.append(
            f"| [{r['clip'][4:]}]({r['folder']}.json) | {r['seconds']:.3f} | {r['frames']} | {r['fps']:.3f} | {r['hz']:.3f} | {r['median']:.2f} | {r['p95']:.2f} | {r['worst']:.2f} | {r['late']} | {1000 * r['warmed']['initialDebt']:.1f} | {1000 * r['start']:.2f} | {1000 * r['peak']:.2f} | {1000 * r['end']:.2f} | {rec} | {r['passed']} |"
        )
    if (OUT / "parity.json").exists():
        p = read(OUT / "parity.json")

        def decode(v):
            return np.asarray(
                Image.open(io.BytesIO(base64.b64decode(v.split(",")[1]))),
                dtype=np.int16,
            )

        x, y = [
            read(stage / p[name] / "result.json")
            for stage, name in [(Before.STAGE, "control"), (STAGE, "trial")]
        ]
        diffs = []
        for u, v in zip(x["images"], y["images"], strict=True):
            d = decode(v) - decode(u)
            mask = (d != 0).any(2)
            diffs.append(
                dict(
                    n=int(mask.sum()),
                    peak=int(abs(d).max()),
                    coords=[
                        [int(j), int(i), d[i, j].tolist()]
                        for i, j in zip(*mask.nonzero())
                    ],
                )
            )
        write(OUT / "pixels.json", diffs)
        lines += [
            "",
            f"Control geometry, poses and recorded strap loads matched across {p['ticks']} steps: {p['geometry']}. Thumbnails differed at {sum(a['n'] for a in diffs)} pixel positions. Peak absolute channel difference {max(a['peak'] for a in diffs)}.",
        ]
    if (OUT / "film-final.json").exists():
        movie = read(OUT / "film-final.json")
        assert m.digest(OUT / "Amemori-803-final.mp4") == movie["sha256"]
        assert int(movie["frames"]) == sum(s["frames"] for s in movie["shots"])
    (OUT / "measurements.md").write_text("\n".join(lines) + "\n", "utf8")
    print("\n".join(lines))


if __name__ == "__main__":
    audit()
