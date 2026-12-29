"""Compare mounted 30 Hz take samples with exported poses and audit live render pacing."""

from motion827_stage import HOME, TAG, OUT, c, STAGE, read, write
from motion825_arc import lower, shape
from motion822_body import read_pose, matrix, norm, dot
from motion826_arc import bearing
import numpy as np
import motion812_evidence as ev
import sys


def mounted():
    changes = read(OUT / "changes.json")
    s = c.Study(STAGE)
    samples = {}
    for f in sorted(OUT.glob("check-*/chr_atk_*.json")):
        rows = read(f)
        k = f.stem if f.stem in changes else f.stem.rsplit("_", 1)[0]
        plan = changes[k]["plan"]
        event = plan["event"]
        ticks = np.array([r["tick"] for r in rows])
        assert np.all(np.diff(ticks) == 1), k
        props = np.asarray([r["prop"] for r in rows])
        hips = np.asarray([r["hips"] for r in rows])
        q = read_pose(s, k)
        path = np.asarray(s.track(k)["pose"])
        rate = (len(path) - 1) // (len(q["time"]) - 1)
        ref = path[4 * rate * ticks]
        floor = lower(props[:, :3], matrix(props[:, 3:]), shape(s, k)[0]) * 1000
        target = np.where(ticks == event + (9 if "_jump_" in k else 8))[0][0]
        turn = np.degrees(bearing(matrix(hips)[:, :, 2]))
        hipErr = np.max(abs(1 - abs(dot(hips, q["Hips"][4 * ticks]))))
        pos = norm(ref[:, :3] - props[:, :3]).max() * 1000
        ori = np.max(abs(1 - abs(dot(props[:, 3:], ref[:, 3:]))))
        samples[f.stem] = dict(
            count=len(rows),
            positionErrorMM=float(pos),
            hipDotError=float(hipErr),
            propDotError=float(ori),
            floorMM=float(floor[target]),
            hipYawRange=float(np.ptp(turn)),
        )
        print(
            f.stem[8:],
            len(rows),
            *(
                round(float(x), 6)
                for x in [pos, ori, hipErr, floor[target], np.ptp(turn)]
            ),
            flush=True,
        )
    assert len(samples) == 17
    for k, m in samples.items():
        assert (
            0.4 < m["floorMM"] < 1
            and m["positionErrorMM"] < 0.05
            and m["hipDotError"] < 1e-6
            and m["propDotError"] < 1e-6
        ), (k, m)
    write(OUT / "mounted.json", samples)


def live():
    ev.HOME = HOME
    records = []
    for f in sorted(OUT.glob("check-*/summary.json")):
        item = read(f)
        assert (
            "chr_atk_spear_2h_sweep_r" in item["names"]
            or "chr_atk_axe_hammer_2h_sweep_r" in item["names"]
        )
        task = (
            "長槍左右橫掃"
            if "chr_atk_spear_2h_sweep_r" in item["names"]
            else "重錘滑握上撈"
        )
        r = dict(tag=TAG, task=task, receipt=f.parent.name, **item)
        r.update(screen=ev.timing(TAG, r))
        records.append(r)
        print(task, r["screen"], r["cold"]["end"])
    assert len(set(x["task"] for x in records)) == 2
    (OUT / "live").mkdir(exist_ok=True)
    write(OUT / "live/review.json", records)


if __name__ == "__main__":
    if "--live" in sys.argv:
        live()
    else:
        mounted()
