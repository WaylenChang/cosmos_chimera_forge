"""Read back the original dressed player and mounted tools in the existing room session."""

from motion794_stage import m, read, write, STAGE, OUT, HOME, META, URL, ENTRY
from motion466_stage import detail
import sys
import numpy as np


def check(k, row, d, a):
    n = row["frames"]
    e = row["event"] or n // 2
    picks = sorted(
        set(
            j
            for j in [0, e // 2, e - 4, e, e + 4, e + 9, n - 3, *row["events"]]
            if 0 <= j < n
        )
    )

    def edit(js):
        code = detail(js, str(row["camera"]), ",".join(map(str, picks)))
        code = code.replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[.36,.15,3],[-3,.1,.22],[1.7,-.7,1.6],[-1.7,-.7,1.6]",
        )
        code = code.replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side){center.y+=.14;center.z+=.2}",
        )
        code = code.replace("side?.175:1.31", "side?.132:1.67")
        code = code.replace("const kit=v.kit446,", "const kit={bow:v.bow446.rig},")
        return code

    dest = OUT / "views" / (k + ".json")
    if not dest.exists():
        m.capture(k, root=OUT, stage=STAGE, manifest=META, transform=edit)
    r = read(dest)
    frames = r["frames"]
    assert len(frames) == n and r["entry"] == r["clip"] == k and r["cols"] == picks
    c = next(c for c in d["animations"] if c["name"] == k)
    err = m.compare(d, a, c, frames)
    peak = max(float(v.max()) for v in err.values())
    assert len(err) == 53 and peak < 0.01, (k, peak)
    q = dict(np.load(HOME / row["folder"] / row["file"]))
    assert row["source"] == m.digest(HOME / row["folder"] / row["file"])
    objects = [(row["held"], "")]
    if row["family"] == "dual":
        objects.append(("left", "left_"))
    if row.get("shield"):
        objects.append(("shield", "left_"))
    delta = {}
    for name, prefix in objects:
        matrix = m.matrix(frames, name)
        assert np.isfinite(matrix).all()
        if prefix + "origin" not in q:
            continue
        delta[name] = max(
            float(np.max(abs(measured - q[prefix + key][:-1:4])))
            for key, measured in [
                ("origin", matrix[:, :3, 3]),
                ("rotation", matrix[:, :3, :3]),
            ]
        )
    result = dict(clip=k, frames=n, peak=peak, delta=delta, receipt=m.digest(dest))
    write(OUT / (k + ".preview.json"), result)
    print(k, peak, delta, flush=True)
    assert all(x < 1e-5 for x in delta.values()), (k, delta)


if __name__ == "__main__":
    m.room.verify(STAGE, True, read(META), URL, ENTRY)
    rows = {r["clip"]: r for r in read(OUT / "trial.json")}
    _, d, a = m.read(STAGE / m.MODEL)
    for key in sys.argv[1:]:
        check(key, rows[key], d, a)
