"""Resolve every preset slot and measure raw boundaries before mixer corrections."""

import sys
from functools import lru_cache
import numpy as np
from motion822_stage import OUT, STAGE, read, write, c, base
from motion822_body import BONES, read_pose, world
from motion822_check import boundary


def evaluate(s, menu):
    @lru_cache(None)
    def take(k):
        q = read_pose(s, k)
        step = round(1 / q["time"][1] / 30)
        return np.stack([q[n][::step] for n in BONES], axis=1), world(q, s.b)["Hips"][
            1
        ][::step]

    result = {}
    for name, keys in menu["presets"].items():
        assert keys and set(keys) <= s.clips.keys()
        rows = []
        for u, v in zip(keys, keys[1:] + keys[:1]):
            x, h = take(u)
            y, p = take(v)
            link = s.routes.get(v)
            end = len(x) - 1
            start = 0
            method = "mixer"
            if link and link["from"] == u and s.menu[u].get("mode") != "idle":
                start = link["tick"]
                end = start + link["offset"]
                method = "branch"
            elif u.endswith(("_start", "_loop", "_loop_short", "_start_short")) and (
                "flurry" in v or "whirlwind" in v
            ):
                method = "segment"
            a = s.menu.get(u, {}).get("stem")
            b = s.menu.get(v, {}).get("stem")
            if a != b:
                method = "loadout change"
            r = boundary(
                np.vstack([x[end - 2 : end + 1], y[start : start + 3]]),
                np.vstack([h[end - 2 : end + 1], p[start : start + 3]]),
            )
            rows.append(
                dict(
                    source=u,
                    destination=v,
                    method=method,
                    fromTick=end,
                    toTick=start,
                    raw=r,
                )
            )
        result[name] = rows
    return result


if __name__ == "__main__":
    folder = OUT / sys.argv[1]
    menu = read(folder / "menu.json")
    assert len(menu["presets"]) == 91 and not menu["missing"]
    records = {}
    for name, stage in (("before", base.STAGE), ("after", STAGE)):
        cases = evaluate(c.Study(stage), menu)
        records[name] = cases
        rows = [r for v in cases.values() for r in v]
        assert len(rows) == 415
        for method in ("branch", "segment", "mixer", "loadout change"):
            part = [r for r in rows if r["method"] == method]
            print(name, method, len(part), sum(r["raw"]["flag"] for r in part))
    write(OUT / "raw-joins.json", records)
