"""Paired live mixer samples, same starting phase and same target on the actual viewer."""

import sys
import math
from motion813_stage import HOME, OUT, read, write


def inspect(folder, trial):
    cases = read(HOME / folder / "poses.json")
    assert len(cases) == 17
    rows = [row for item in cases for row in item["marks"]]
    for i, row in enumerate(rows):
        assert row["same"] and row["gear"]
        assert row["body"] == rows[0]["body"] + i
        assert row["lanes"] == [n + i for n in rows[0]["lanes"]]
        assert abs(row["clock"] - rows[0]["clock"] - i / 30) < 1e-5
    result = []
    for i in range(1, 17, 4):
        from_step = cases[i]
        steps = cases[i + 1 : i + 4]
        data = [row for step in steps for row in step["marks"]]
        assert all(not step["remount"] for step in steps)
        assert len(data) == 23 and not data[-1]["blend"]
        assert data[0]["blend"] and data[0]["braking"] == trial
        assert abs(from_step["marks"][-1]["local"] - from_step["target"]) < 0.001
        feet = ["LeftFoot", "RightFoot"]

        def slide(a, b):
            return 1000 * math.hypot(b[0] - a[0], b[2] - a[2])

        def travel(k, n):
            return sum(
                slide(a["pts"][k], b["pts"][k])
                for a, b in zip(data[:n], data[1 : n + 1])
            )

        min_y = min(s["pts"][k][1] for s in data for k in feet) * 1000
        together = 0
        low = 0
        for a, b in zip(data, data[1:]):
            moved = []
            for k in feet:
                p, q = a["pts"][k], b["pts"][k]
                d = slide(p, q)
                grounded = max(p[1], q[1]) < 0.155
                moved.append(grounded and d > 5)
                if grounded:
                    low += d
            together += int(all(moved))
        result.append(
            dict(
                speed=from_step["name"],
                phase=from_step["target"],
                target=steps[0]["name"],
                first4={k: travel(k, 4) for k in feet},
                stance=data[0].get("support"),
                low_mm=low,
                min_y_mm=min_y,
                both=together,
                blend_ticks=sum(x["blend"] for x in data),
            )
        )
    return result


def compare(a, b, out=OUT):
    control = inspect(a, False)
    current = inspect(b, True)
    for old, new in zip(control, current, strict=True):
        assert (new["speed"], new["phase"], new["target"]) == (
            old["speed"],
            old["phase"],
            old["target"],
        )
        k = new["stance"] + "Foot"
        print(
            new["speed"],
            new["phase"],
            new["target"],
            k,
            old["first4"][k],
            new["first4"][k],
            old["low_mm"],
            new["low_mm"],
            old["both"],
            new["both"],
        )
    write(
        out / "braking.json",
        dict(control=a, trial=b, baseline=control, current=current),
    )


if __name__ == "__main__":
    compare(*sys.argv[1:])
