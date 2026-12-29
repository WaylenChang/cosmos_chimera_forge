"""Check the main held prop at shared 120 Hz knots or native bow knots."""

from motion815_verify import STAGE, m, groups, OUT, catalog, read, write
from functools import lru_cache
import numpy as np


def audit():
    js = (STAGE / "studio.js").read_text("utf8")
    menu = catalog(js, "combat794")[2]
    routes = read(OUT / "routes.json")

    @lru_cache(None)
    def props(cam):
        return groups(js, cam)["tracks"]

    def path(k, offset, cut):
        cam = menu[k]["camera"]
        track = props(cam)[k]
        if cam == 446:
            return np.array([v["p"] + v["q"] for v in track[offset : offset + cut + 1]])
        if "pose" in track:
            p = np.asarray(track["pose"])
            rate = (len(p) - 1) // count[k]
            assert rate in (4, 8), (k, rate)
            return p[offset * rate : (offset + cut) * rate + 1 : rate // 4].copy()
        return np.array([track["mount"] + track.get("left_mount", [])])

    _, d, get = m.read(STAGE / m.MODEL)
    count = {
        a["name"]: round(float(get(a["samplers"][0]["input"])[-1].item()) * 30)
        for a in d["animations"]
    }
    report = {}
    for k, r in routes.items():
        if not menu[k]["camera"]:
            continue
        prev = r["from"]
        x = path(k, 0, r["tick"])
        y = path(prev, r["offset"], r["tick"])
        assert x.shape == y.shape, (k, x.shape, prev, y.shape)
        if x.shape[1] == 7:
            y[np.sum(x[:, 3:] * y[:, 3:], axis=1) < 0, 3:] *= -1
        diff = float(np.max(abs(x - y)))
        report[k] = diff
    flags = {k: v for k, v in report.items() if v > 1e-5}
    write(
        OUT / "props.json",
        dict(maximum=max(report.values()), review=flags, errors=report),
    )
    print(len(report), len(flags), sorted(report.items(), key=lambda x: -x[1])[:10])


if __name__ == "__main__":
    audit()
