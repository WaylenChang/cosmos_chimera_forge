"""Update the old single-action weapon blocks using matching revised guards."""

import numpy as np
from motion807_stage import read, write, m
from motion797_travel import quat, matrix


def sample(t, v, count, rot):
    from scipy.spatial.transform import Rotation, Slerp

    samples = np.linspace(t[0], t[-1], count)
    if rot:
        return Slerp(t, Rotation.from_quat(v))(samples).as_quat()
    return np.array([np.interp(samples, t, k) for k in v.T]).T


def legacy(home):
    dst = home / "legacy"
    dst.mkdir(exist_ok=True)
    rows = {
        r["clip"]: r
        for branch in ("heavy", "shield")
        for r in read(home / branch / "trial.json")
    }
    out = []
    for stem, source, n, tag in [
        ("sword_2h", "sword_2h", 31, 499),
        ("spear_2h", "spear_2h", 29, 585),
        ("axe_hammer_2h", "axe_2h", 33, 585),
        ("dagger_wand_1h", "dagger_wand_1h", 25, 605),
    ]:
        r = rows["chr_def_" + source + "_block"]
        src = home / r["folder"] / r["file"]
        assert m.digest(src) == r["source"]
        q = dict(np.load(src))
        t = q["time"]
        count = n * 4 + 1
        for k, v in list(q.items()):
            if k == "time" or not v.ndim or len(v) != len(t):
                continue
            if v.ndim == 3 and v.shape[1:] == (3, 3):
                q[k] = matrix(sample(t, quat(v), count, True))
            elif v.ndim == 2 and v.shape[1] in (3, 4):
                q[k] = sample(t, v, count, v.shape[1] == 4)
        q["time"] = np.arange(count) / 120
        clip = "chr_wpn_" + stem + "_block"
        p = dst / (clip + ".npz")
        np.savez(p, **q)
        out.append(
            dict(
                r,
                clip=clip,
                camera=tag,
                template=clip,
                source=m.digest(p),
                folder=dst.name,
                file=p.name,
                frames=n,
                events=[],
                event=round(r["event"] * n / r["frames"]),
            )
        )
    write(dst / "trial.json", out)
    return out
