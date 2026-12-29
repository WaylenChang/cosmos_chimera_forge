"""Reopen the timing suites and movement samples independently of the live page."""

from motion812_stage import HOME, read, write
from math import isclose
import sys


def timing(tag, entry):
    raw = read(HOME / tag / entry["receipt"] / "data.json")
    assert not raw["hidden"] and not raw["freeze"] and not any(entry["errors"])
    rows = raw["raw"][:727]
    assert len(rows) == 727 and rows[0]["time"] == 0 and rows[0]["steps"] == 0
    for i, row in enumerate(rows):
        assert row["time"] == i / 30 or abs(row["time"] - i / 30) < 1e-6
        assert row["initial"] == rows[0]["initial"]
        assert all(row[k] == rows[0][k] + i for k in ("body", "paints", "steps"))
        assert len(row["done810"]) == 3 and row["done810"] == [
            n + i for n in rows[0]["done810"]
        ]
        assert row["tri"] > 0 and row["calls"] > 0
    out = {}
    for name, n in (("cold", 0), ("warm", 96)):
        intervals = [
            b["stamp"] - a["stamp"]
            for a, b in zip(rows[n:-1], rows[n + 1 :], strict=True)
        ]
        rec = entry[name]
        assert min(intervals) > 0 and max(intervals) == rec["worst"]
        assert isclose(1000 * len(intervals) / sum(intervals), rec["fps"])
        late = [n + i + 1 for i, x in enumerate(intervals) if x > 2000 / 30]
        assert rec["late"] == len(late)
        out[name] = dict(
            late=late,
            over50=sum(x > 50 for x in intervals),
            fps=rec["fps"],
            worst=max(intervals),
            passed=rec["pass"],
        )
    return out


def motion(tag, folder):
    series = read(HOME / tag / folder / "switches.json")
    assert len(series) == 10
    all_rows = []
    stops = []
    for rec in series:
        key = "chr_" + rec["name"]
        rows = rec["data"]
        assert rows[-1]["clip"] == key and all(
            v["same"] and v["valid"] and v["gear"] for v in rows
        )
        start = next(i for i, v in enumerate(rows) if v["clip"] == key)
        if (
            all_rows
            and all_rows[-1]["clip"].endswith(("_jump", "_roll"))
            and key.endswith("_idle")
        ):
            prior = rows[start - 1] if start else all_rows[-1]
            stops.append(
                dict(
                    clip=prior["clip"],
                    extra=start,
                    frame=prior.get("local", 0) * 30,
                    hip=prior["points"][1],
                )
            )
            if tag == "812f":
                assert start > 0 and abs(prior["local"] * 30 - 48) < 0.001
                assert all(r["clip"] == prior["clip"] for r in rows[:start])
        all_rows.extend(rows)
    for i, row in enumerate(all_rows):
        assert row["body"] == all_rows[0]["body"] + i
        assert row["lanes"] == [n + i for n in all_rows[0]["lanes"]]
    assert len(stops) == 2
    return dict(count=len(all_rows), stops=stops)


def main(tag):
    rows = read(HOME / tag / "review.json")
    result = {}
    for entry in rows:
        result[entry["task"]] = (
            motion(tag, entry["receipt"])
            if entry["task"] == "switch"
            else timing(tag, entry)
        )
    write(HOME / tag / "evidence.json", result)
    print(tag, len(rows), result.get("switch"))


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        main(tag)
