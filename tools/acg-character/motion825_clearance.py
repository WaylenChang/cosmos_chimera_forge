"""Inspect fitted body contact through problem windows on native poses."""

from motion825_stage import c
import motion824_contact as skin
from motion822_body import BONES
import numpy as np


def probe(s):
    names, x, _, _, faces, j, w = skin.skin_mesh(s.d, s.a)
    blocks, checks = skin.regions(names, faces, j, w, x)
    linear = skin.linear(names, x, j, w)

    def count(k, q, ticks):
        whole = skin.pose(s.d, s.a, s.clips[k])
        ids = np.array(ticks) * 4
        whole.update({n: q[n] for n in BONES})
        _, d = skin.fk(s.d, s.a, {n: v[ids] for n, v in whole.items()})
        records = {}
        for i, t in enumerate(ticks):
            pts = linear @ np.stack([d[n][i, :3].T for n in names]).reshape(-1, 3)
            r = skin.hits(pts, blocks, checks)
            if r:
                records[t] = r
        return records

    return count


def scan():
    from motion825_stage import STAGE, OUT, read, write
    from motion822_body import read_pose

    s = c.Study(STAGE)
    checks = probe(s)
    rows = {}
    for k, v in read(OUT / "changes.json").items():
        hit = v["plan"]["event"]
        ticks = [hit + i for i in [-4, 0, *range(3, 18)]]
        rows[k] = checks(k, read_pose(s, k), ticks)
        if rows[k]:
            print(k, rows[k], flush=True)
    count = sum(len(obj) for obj in rows.values())
    write(
        OUT / "windows.json",
        dict(relativeTicks=[-4, 0, *range(3, 18)], poses=17 * len(rows), hits=rows),
    )
    print("Checked", len(rows) * 17, "poses. Flags", count)
    assert not count


if __name__ == "__main__":
    scan()
