"""Compare the two wrist paths on the delivered 30 Hz clock, including both endpoints."""

import re
import numpy as np
from motion807_stage import profile
from motion797_floor import fk
from motion814_stage import m, src, STAGE, OUT, write, read, digest

SIDES = ("Right", "Left")
NEEDED = {"Root", "Hips", "Spine", "Chest", "UpperChest"} | {
    s + part for s in SIDES for part in ("Shoulder", "UpperArm", "LowerArm", "Hand")
}


def wrists(doc, get, clip, bones):
    q = {}
    for ch in clip["channels"]:
        target = ch["target"]
        key = doc["nodes"][target["node"]]["name"]
        if target["path"] == "translation" and key == "Hips":
            key = "hip"
        elif key not in NEEDED or target["path"] != "rotation":
            continue
        s = clip["samplers"][ch["sampler"]]
        t = get(s["input"]).ravel().astype(float)
        stride = int(round(1 / (30 * (t[1] - t[0]))))
        assert stride > 0 and s.get("interpolation", "LINEAR") == "LINEAR"
        grid = t[::stride]
        assert np.max(abs(30 * grid - np.arange(len(grid)))) < 1e-4
        assert len(grid) == len(q.setdefault("time", grid))
        q[key] = get(s["output"])[::stride].astype(float)
    assert NEEDED <= q.keys(), (clip["name"], NEEDED - q.keys())
    # Static root translation has no effect on derivatives.
    q.setdefault("hip", np.zeros((len(q["time"]), 3)))
    return np.array([fk(q, bones, side)[side + "Hand"][1] for side in SIDES])


def stats(p):
    velocity = np.diff(p, axis=1) * 30
    speed = np.linalg.norm(velocity, axis=-1)
    low = np.minimum(speed[:, :-2], speed[:, 2:])
    dot = np.sum(velocity[:, :-2] * velocity[:, 2:], axis=2)
    # A near-zero sample at a directional reversal is a separate case.
    dips = (low > 0.1) & (speed[:, 1:-1] < 0.3 * low)
    jerk = np.linalg.norm(np.diff(velocity, n=2, axis=1), axis=2) * 900
    assert np.isfinite(jerk).all()
    return dict(
        intervals=int(speed.shape[1]),
        peak=float(jerk.max()),
        rms=float(np.sqrt(np.mean(jerk**2))),
        dips=[[SIDES[i], int(j + 1)] for i, j in zip(*np.where(dips & (dot > 0)))],
        turns=int((dips & (dot <= 0)).sum()),
    )


def collect(stage, entries):
    _, doc, get = m.read(stage / m.MODEL)
    bones = profile(doc, get)
    clips = {c["name"]: c for c in doc["animations"]}
    take = {
        k
        for k in clips
        if k.startswith("chr_atk_")
        or re.search(
            r"^chr_wpn_.*(slash|cut|dash|strike|thrust|attack|swing|sweep|shoot|front|smash|whirlwind)",
            k,
        )
    }
    take.update(entries)
    print(
        "Other weapon tracks",
        [k for k in clips if k.startswith("chr_wpn_") and k not in take],
    )
    return {k: stats(wrists(doc, get, clips[k], bones)) for k in sorted(take)}


def main():
    assert digest(STAGE / m.MODEL) == read(OUT / "verified.json")["model"]
    entries = {
        r["clip"]
        for r in read(OUT / "trial.json")
        if r["clip"].startswith("chr_wpn_") and r["events"] and "block" not in r["clip"]
    }
    base, room = [collect(stage, entries) for stage in (src.STAGE, STAGE)]
    assert base.keys() == room.keys()
    for k in base:
        assert base[k]["intervals"] == room[k]["intervals"]
    print(
        "Total attacks",
        len(room),
        "intervals",
        sum(x["intervals"] for x in room.values()),
    )
    for field in ("rms", "peak"):
        change = np.array([room[k][field] - base[k][field] for k in base])
        print(
            field,
            "lower, equal, higher",
            int(sum(change < -1e-5)),
            int(sum(abs(change) <= 1e-5)),
            int(sum(change > 1e-5)),
        )
    for data in (base, room):
        print(
            "Dips",
            [(k, x["dips"]) for k, x in data.items() if x["dips"]],
            "Reversals",
            sum(x["turns"] for x in data.values()),
        )
    write(OUT / "wrist-speed.json", dict(control=base, candidate=room))


if __name__ == "__main__":
    main()
