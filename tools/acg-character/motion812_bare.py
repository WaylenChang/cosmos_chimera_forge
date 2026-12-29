"""Focused Amemori 812 unarmed jump and legacy punch checks."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from types import SimpleNamespace
from motion812_blades import (
    SRC,
    PROOF,
    HOME,
    read,
    write,
    pose,
    base,
    m,
    np,
    h,
    world,
    smooth,
    legs,
)

DEST = HOME.with_name("motion812") / "bare"


def wrist(q, b):
    W = world(q, b)
    rate = round(1 / q["time"][1])
    out = {}
    for side in ("Right", "Left"):
        p = W[side + "Hand"][1]
        v = np.diff(p, axis=0) * rate
        a = np.diff(v, axis=0) * rate
        j = np.diff(a, axis=0) * rate
        velocity = np.linalg.norm(v, axis=1)
        out[side] = dict(
            peak_jerk=float(np.linalg.norm(j, axis=1).max()),
            peak_acceleration=float(np.linalg.norm(a, axis=1).max()),
            velocity=velocity.round(4).tolist(),
        )
    return out


def build():
    pins = read(SRC / "811.json")["inputs"]
    assert m.digest(SRC / m.MODEL) == pins[m.MODEL] and pins[m.MODEL].startswith(
        "1539d3a3"
    )
    _, doc, a = m.read(SRC / m.MODEL)
    clips = {
        c["name"]: c
        for c in doc["animations"]
        if c["name"].startswith("chr_atk_unarmed_")
    }
    menu = read(PROOF / "menu.json")["actions"]
    b = h.b = base.profile(doc, a)
    rig = SimpleNamespace(b=b)
    DEST.mkdir(exist_ok=True)
    rows = []
    reports = {}
    for k, c in clips.items():
        q = pose(doc, a, c)
        n = round(q["time"][-1] * 30)
        events = c.get("extras", {}).get("events30", [])
        row = dict(
            menu[k],
            clip=k,
            folder=DEST.name,
            file=k + ".npz",
            template=k,
            frames=n,
            held="unarmed",
            events=events,
            event=events[0] if events else 0,
        )
        if len(c["channels"]) != 54:
            # Legacy channels include scales, helper bones and animated root
            # translation. Read Hips explicitly instead of the last scale.
            for ch in c["channels"]:
                ta = ch["target"]
                name = doc["nodes"][ta["node"]]["name"]
                if ta["path"] == "translation" and name in ("Root", "Hips"):
                    q[name + "Translation"] = a(
                        c["samplers"][ch["sampler"]]["output"]
                    ).astype(float)
            q["hip"] = q["RootTranslation"] + q["HipsTranslation"]
            assert len(q["time"]) == n + 1
            report = reports[k] = dict(channels=len(c["channels"]), rate=30)
            W = world(q, b)
            tick = int((W["RightHand"][1][:, 2] - q["RootTranslation"][:, 2]).argmax())
            left, right = [h.leg(q, s)[0] for s in ("Left", "Right")]
            report.update(
                reach_tick=tick,
                left_lead_m=float(left[tick, 2] - right[tick, 2]),
                ankle_lift_m=[float(np.ptp(p[:, 1])) for p in [left, right]],
                original=wrist(q, b),
            )
            assert report["left_lead_m"] > 0
            print(k, tick, report["left_lead_m"], report["ankle_lift_m"])
            continue
        assert k == "chr_atk_unarmed_jump" and events == [43]
        assert np.allclose(q["time"], np.arange(4 * n + 1) / 120)
        q["time"] = np.arange(4 * n + 1) / 120
        report = reports[k] = dict(channels=54, rate=120, original=wrist(q, b))
        legs(q, row, rig)
        smooth(q, row, rig)
        report["trial"] = wrist(q, b)
        for s in ("Right", "Left"):
            old = report["original"][s]
            new = report["trial"][s]
            print(s, old["peak_jerk"], new["peak_jerk"], new["velocity"][168:186])
            assert new["peak_jerk"] < old["peak_jerk"]
        path = DEST / row["file"]
        if path.exists():
            with np.load(path) as original:
                assert all(np.array_equal(q[key], original[key]) for key in q)
        else:
            np.savez(path, **q)
        rows.append(dict(row, source=m.digest(path)))
    if (DEST / "trial.json").exists():
        assert rows == read(DEST / "trial.json")
    else:
        write(DEST / "trial.json", rows)
    write(DEST / "report.json", reports)


if __name__ == "__main__":
    build()
