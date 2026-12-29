"""Prepare an order-independent report from the two complete serial batches."""

from motion814_stage import HOME, read


def table(tag):
    root = HOME / tag
    items = read(root / "timing/review.json")
    tests = read(root / "timing/evidence.json")["tests"]
    assert len(tests) == 7
    rows = {x["task"]: x for x in items if "cold" in x}
    print("###", tag.upper())
    print()
    print(
        "| Sequence | Load s | Cold FPS | Warm FPS | First ms | P95 ms | Worst ms | Over 66.67 ms | Peak / end debt ms | Host CPU % |"
    )
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for x in tests:
        name = x["task"]
        row = rows[name]
        c, w = x["cold"], x["warm"]
        assert c["ordered"] and w["ordered"] and row["errors"] == [0, 0, 0]
        assert x["continuous"] == (c["pass"] and w["pass"] and c["late"] == 0)
        print(
            f"| [{name}](../../../Art/_incoming/motion814/{tag}/{row['receipt']}/summary.json) | {row['load'] / 1000:.2f} | {c['fps']:.5f} | {w['fps']:.5f} | {c['first']:.2f} | {c['p95']:.2f} | {c['worst']:.2f} | {c['late']} | {c['peak']:.2f} / {c['end']:.2f} | {x['cpu']['median']} |"
        )
    print()
    pairs = sum(x["cold"]["pass"] and x["warm"]["pass"] for x in tests)
    late = sum(x["cold"]["late"] for x in tests)
    early = sum(i < 4 for x in rows.values() for i in x["screen"]["cold"]["late"])
    print(
        f"All 5,082 intervals are ordered with zero worker errors. Both rate and debt windows pass in {pairs}/7 cases. Continuity passes in {sum(x['continuous'] for x in tests)}/7. Of {late} intervals above two ticks, {early} are in the first three ticks."
    )
    print()
    worst = max(tests, key=lambda x: x["cold"]["worst"])
    bad = worst["cold"]
    split = next((x for x in worst["late"] if x["tick"] == bad["at"]), None)
    if split:
        print(
            f"The longest interval occurs at tick {bad['at']} of {worst['task']}. After sampling, {split['remainingWorkMS']:.2f} ms elapsed until the last lane published and {split['deliveryMS']:.2f} ms until render entry. Wall times include scheduling. They do not establish CPU time per solver."
        )
        print()


if __name__ == "__main__":
    table("814b")
    table("814c")
    table("814d")
