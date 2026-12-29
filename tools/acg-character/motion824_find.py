"""Rank contracted upward elbows independently of 823F's height crossing test."""

import os

os.environ["ROOM823"] = "823f"
import motion823_stage as old
from motion822_body import world, read_pose, unit, dot, SIDES, tr
from motion810_blades import mv
import numpy as np
from collections import Counter


def data(W, side):
    A, E, P = [W[side + n][1] for n in ("UpperArm", "LowerArm", "Hand")]
    n = unit(P - A)
    radial = E - A - n * dot(E - A, n)[:, None]
    chest = W["UpperChest"][0]
    return [mv(tr(chest), d) for d in (E - A, P - E, radial)], [E - A, P - E, radial]


def survey(s):
    rows = []
    for k, r in s.menu.items():
        if r["family"] == "unarmed":
            continue
        q = read_pose(s, k)
        W = world(q, s.b)
        for side in SIDES:
            (u, forearm, p), (a, b, d) = data(W, side)
            hz = round(1 / q["time"][1])
            for name, e, f, g in [("chest", u, forearm, p), ("world", a, b, d)]:
                # rank elbow cap above both neighbours and projected bend apex
                for m, val in [
                    ("up", np.minimum(e[:, 1], -f[:, 1])),
                    ("pole", g[:, 1]),
                    (
                        "shot",
                        g[:, 1]
                        + np.minimum(0, -f[:, 1] - 0.18)
                        + np.minimum(0, -abs(e[:, 1]) + 0.05)
                        + np.minimum(0, e[:, 2] - 0.12)
                        + np.minimum(0, -abs(forearm[:, 0]) + 0.11),
                    ),
                ]:
                    i = int(val.argmax())
                    rows.append(
                        (
                            name,
                            m,
                            float(val[i]),
                            k,
                            r["label"],
                            side,
                            i * 30 / hz,
                            np.round([e[i], f[i], g[i]], 3).tolist(),
                            r["family"],
                            r.get("mode"),
                        )
                    )
    return rows


if __name__ == "__main__":
    out = old.HOME.with_name("motion824")
    out.mkdir(exist_ok=True)
    rows = survey(old.c.Study(old.STAGE))
    old.write(out / "find.json", rows)
    for name in ("chest", "world"):
        for m in ("up", "pole", "shot"):
            cur = sorted([r for r in rows if r[:2] == (name, m)], key=lambda x: -x[2])
            print(
                name,
                m,
                [
                    (th, sum(r[2] > th for r in cur))
                    for th in (0, 0.01, 0.04, 0.07, 0.1, 0.15)
                ],
                Counter(r[-2] for r in cur if r[2] > 0.04),
            )
            for r in cur[:7]:
                print(r[2:8])
