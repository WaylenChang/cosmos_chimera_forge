"""Verify mounted paths against the offensive contact and direction controls."""

import json
import numpy as np
from motion723_stage import OUT, prev
from motion716_stage import require, matrix
import motion499_stage as sword
import motion572_stage as staff
import motion601_stage as blade
import motion632_stage as reap
import motion618_stage as heavy


def run():
    result = {}
    for room in [prev.OUT, OUT]:
        for row in json.loads((room / "trial.json").read_bytes()):
            k = row["clip"]
            if room == prev.OUT and (k == reap.KEY or k in sword.EVENT):
                continue
            frames = json.loads((room / f"views/{k}.json").read_bytes())["frames"]
            m = matrix(frames, row["held"])

            def point(local):
                return m[:, :3, 3] + m[:, :3, :3] @ local

            record = {}
            if k in sword.EVENT or k == reap.KEY:
                if k == reap.KEY:
                    c = json.loads((reap.SOURCE / "events.json").read_bytes())[k][
                        "contact"
                    ]
                    i, anchor, local = c["frame_30"], c["point_m"], c["local_m"]
                else:
                    i, anchor = sword.EVENT[k]
                    local = [0, 0.76, 0]
                pos = point(local)
                v = (pos[i + 1] - pos[i - 1]) * 15
                distance = float(np.linalg.norm(pos[i] - anchor))
                alignment = float(m[i, :3, 2] @ v / np.linalg.norm(v))
                if k != reap.KEY:
                    require(
                        distance < 0.1
                        and np.linalg.norm(v) > 2
                        and alignment > 0.9
                        and pos[i, 2] > 0.9,
                        k + " aim",
                    )
                    require(v[0] > 4 if k.endswith("sweep") else v[1] < -2, k + " path")
                else:
                    require(
                        distance < 0.025 and v[0] > 4 and pos[i, 2] > 1.1,
                        k + " inner edge",
                    )
                record = dict(
                    frame=i,
                    contact=pos[i].tolist(),
                    velocity=v.tolist(),
                    normal_dot=alignment,
                    reference=anchor,
                    offset_mm=distance * 1000,
                )
            elif k in staff.EVENT:
                i = staff.EVENT[k]
                tip = point(staff.tools.FOCUS)[i]
                axis = m[i, :3, 2]
                require(
                    axis[2] > 0.75
                    and tip[2] > 0
                    and (k != staff.ARC or axis[1] > 0.25),
                    k + " aim",
                )
                record = dict(
                    frame=i,
                    focus=tip.tolist(),
                    direction=axis.tolist(),
                    plane_3m=(tip + axis * (3 - tip[2]) / axis[2]).tolist(),
                )
            elif k == blade.DASH:
                path = point(blade.tools.edge())
                with np.load(prev.sources()[k][1]) as q:
                    x = q["origin"] + q["rotation"] @ blade.tools.edge()
                v = (x[57] - x[55]) * 60
                require(
                    m[14, :3, 2] @ v > 5
                    and v[1] < -5
                    and path[14, 2] > 1.13
                    and np.allclose(path[14], x[56]),
                    k + " blade",
                )
                record = dict(frame=14, contact=path[14].tolist(), velocity=v.tolist())
            elif row["design"] == 610:
                e = json.loads(
                    (OUT.parent / "motion712/C/body/events.json").read_bytes()
                )[k]["contact"]
                i = e["frame_30"]
                p = heavy.tools.geometry(k)[0]
                local = (
                    p[(m[i, 1, :3] @ p.T).argmin()]
                    if k == heavy.GROUND
                    else heavy.tools.mark(k)
                )
                x = point(local)[i]
                require(np.linalg.norm(x - e["point_m"]) < 0.004, k + " target")
                record = dict(frame=i, contact=x.tolist())
            elif k == prev.GUARD:
                with np.load(prev.sources()[k][1]) as q:
                    tip = q["impact"]
                require(
                    np.linalg.norm(tip - [0.00261, 0.86791, 1.15155]) < 0.001,
                    k + " tip",
                )
                record = dict(frame=12, contact=tip.tolist(), shield="high")
            result[k] = dict(study=room.name, **record)
    require(len(result) == 18, "coverage")
    (OUT / "events.json").write_text(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    run()
