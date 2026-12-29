"""Scan native posed meshes through the lift, pivot and strike for the edited takes."""

from motion827_stage import c, STAGE, OUT, read, write, base
from motion825_clearance import probe
from motion822_body import read_pose


def run():
    s = c.Study(STAGE)
    test = probe(s)
    records = {}
    total = 0
    for k, entry in read(OUT / "changes.json").items():
        plan = entry["plan"]
        ticks = [
            plan["event"] + d
            for d in [-26, -22, -18, -16, -14, -12, -10, -8, -6, -4, -2, *range(18)]
            if d >= plan["start"]
        ]
        data = test(k, read_pose(s, k), ticks)
        total += len(ticks)
        if data:
            print(k, data, flush=True)
        records[k] = dict(ticks=ticks, hits=data)
    write(OUT / "contact.json", dict(total=total, records=records))
    print("Checked", total, "flags", sum(len(r["hits"]) for r in records.values()))

    assert not any(r["hits"] for r in records.values())


def dash():
    a = c.Study(base.STAGE)
    b = c.Study(STAGE)
    entries = [k for k in read(OUT / "changes.json") if k.endswith("_dash")]
    test = probe(a)
    records = {}
    for k in entries:
        start = a.routes[k]["tick"]
        ticks = list(range(start, start + 7))
        data = [test(k, read_pose(st, k), ticks) for st in (a, b)]
        records[k] = dict(ticks=ticks, before=data[0], after=data[1])
        for t, pairs in data[1].items():
            assert t <= start + 1 and all(
                n <= data[0].get(t, {}).get(pair, 0) for pair, n in pairs.items()
            ), (k, t, pairs)
    write(OUT / "dash-entry.json", records)


if __name__ == "__main__":
    run()
    dash()
