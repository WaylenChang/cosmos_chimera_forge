"""Measure pole reversals and joint travel through complete clips."""

from motion824_find import data, old
from motion822_body import read_pose, world, SIDES, norm, np
from motion824_arms import solve
import motion824_heavy as heavy
import motion824_blades as blades
import motion824_ranged as ranged
from motion822_body import angle
from motion822_check import increments
from motion821_arms import LIMBS


def owner(k, r):
    row = [
        x
        for module in (heavy, blades, ranged)
        if (x := module.profile(k, r)) is not None
    ]
    assert len(row) == 1, (k, row)
    return row[0]


def check(q, b):
    W = world(q, b)
    res = {}
    for side in SIDES:
        (u, forearm, p), (a, h, g) = data(W, side)
        wrist = angle(h, W[side + "Hand"][0][:, :, 1])
        j = round(1 / q["time"][1] / 30)
        v = np.diff(a[::j], axis=0)
        x = np.diff(a[::j, 1] > 0)
        res[side] = {
            "cap": np.minimum(u[:, 1], -forearm[:, 1]).max() * 1000,
            "pole": p[:, 1].max() * 1000,
            "both": np.minimum(p[:, 1], a[:, 1]).max() * 1000,
            "end": a[[0, -1], 1].max() * 1000,
            "wrist": wrist.max(),
            "step": norm(v).max() * 1000,
            "rev": int(
                (((v[:-1] * v[1:]).sum(1) * 900 < -0.04) & (x[1:] | x[:-1])).sum()
            ),
        }
    z = increments(np.stack([q[n] for n in LIMBS], axis=1))
    t = increments(np.stack([q[n][::j] for n in LIMBS], axis=1))
    res["motion"] = dict(
        frame=norm(t).max(), delta=norm(np.diff(t, axis=0)).max(), native=norm(z).max()
    )
    return res


def report(rows):
    for n, limit in dict(
        pole=20,
        cap=10,
        both=1,
        end=0,
        wrist=130,
        step=130,
        rev=0,
        frame=45,
        delta=25,
        native=20,
    ).items():
        m = sorted(
            [(r[n], k, d) for k, row in rows.items() for d, r in row.items() if n in r],
            reverse=True,
        )
        print(
            n,
            len([v for v in m if v[0] > limit]),
            [(round(a, 2), b, c) for a, b, c in m[:4]],
        )


if __name__ == "__main__":
    import sys

    s = old.c.Study(old.STAGE)
    rows = {}
    plans = old.read(old.OUT / "plans.json")
    for k, r in s.menu.items():
        if r["family"] == "unarmed" or (
            len(sys.argv) > 1 and r["family"] != sys.argv[1]
        ):
            continue
        q = read_pose(s, k)
        W = world(q, s.b)
        profile = owner(k, r)
        for side in SIDES:
            q.update(solve(W, side, plans[k]["hz"], plans[k]["loop"], profile["bias"]))
        rows[k] = check(q, s.b)
    report(rows)
    old.write(old.HOME.with_name("motion824") / "explore.json", rows)
