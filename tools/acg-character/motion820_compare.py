"""Join actual button replays at identical clip boundaries. Keep draw samples out."""

from motion820_batch import summarize
from motion820_stage import HOME, OUT, read, write
import sys


def compare(folder):
    control = {}
    for path in (HOME / "819d").glob("check-*"):
        if not (path / "metrics.json").exists():
            continue
        for name in read(path / "metrics.json"):
            assert name not in control
            control[name] = path
    assert len(control) == 40

    def measured(path, key):
        data = read(path / (key + ".json"))
        clean = data[next(i for i, r in enumerate(data) if r["local"] == 15) :]
        assert len(clean) == 34 and not read(path / "errors.json")
        assert clean[1]["local"] == 0 and clean[18]["local"] == 0
        return summarize(clean)

    paired = {}
    for name in read(folder / "metrics.json"):
        prev = measured(control[name], name)
        now = measured(folder, name)
        assert list(prev) == list(now)

        def peak(q):
            return max(s["wrist"] for x in q.values() for s in x["sides"].values())

        def seam(q):
            return max(d["hand_mm"][0] for x in q.values() for d in x["sides"].values())

        print(
            name,
            peak(prev),
            peak(now),
            seam(prev),
            seam(now),
            "arm step",
            max(x["arms"]["deg"] for x in now.values()),
        )
        paired[name] = dict(baseline=control[name].name, before=prev, after=now)
    write(folder / "paired.json", paired)
    for n in control:
        if n not in paired:
            measured(control[n], n)


if __name__ == "__main__":
    compare(OUT / sys.argv[1])
