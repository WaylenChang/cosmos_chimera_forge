"""Inspect actual GLB curves at both native and viewer sample rates."""

from motion821_stage import c, STAGE, OUT, parent, write, read
from motion821_arms import SIDES, LIMBS
from motion810_blades import world
import numpy as np


def measure(s, k):
    clip = s.clips[k]
    q = {}
    wanted = set(
        LIMBS
        + [
            "Root",
            "Hips",
            "hip",
            "UpperChest",
            "Spine",
            "Chest",
            "Neck",
            "Head",
            "LeftShoulder",
            "RightShoulder",
        ]
    )
    for ch in clip["channels"]:
        n = (
            s.d["nodes"][ch["target"]["node"]]["name"]
            if ch["target"]["path"] == "rotation"
            else "hip"
        )
        if n in wanted:
            q[n] = s.a(clip["samplers"][ch["sampler"]]["output"]).astype(float)
    hz = round(
        (len(q["hip"]) - 1) / float(s.a(clip["samplers"][0]["input"])[-1].item())
    )
    assert hz in (120, 240)
    W = world(q, s.b)
    steps = []
    crossings = []
    details = []
    skip = hz // 30
    for side in SIDES:
        A, E, P = [W[side + n][1] for n in ("UpperArm", "LowerArm", "Hand")]
        h = (E - A)[:, 1]
        details.extend(h[[0, -1]].tolist())

        def flips(p):
            v = np.diff((p - q["hip"])[::skip], axis=0) * 30
            return int(np.sum((v[:-1] * v[1:]).sum(1) < -0.04))

        def peak(x):
            return float(np.max(np.linalg.norm(np.diff(x[::skip], axis=0), axis=1)))

        steps.append((flips(E), flips(P), peak(E - A), peak(P - A)))
        heights = h[::skip]
        v = np.diff((E - A)[::skip], axis=0) * 30
        # A reversal relative to the shoulder in the three samples around
        # a crossing merits review, even if both endpoints are low.
        reversal = (v[:-1] * v[1:]).sum(1) < -0.04
        crossed = np.diff(heights > 0)
        for j in np.flatnonzero((crossed[:-1] | crossed[1:]) & reversal):
            crossings.append(
                [side, int(j + 1), np.round(heights[j : j + 3] * 1000, 1).tolist()]
            )
    x = np.stack([q[b] for b in LIMBS], axis=1)
    x = x / np.linalg.norm(x, axis=2, keepdims=True)

    def angle(xx):
        return np.degrees(
            2 * np.arccos(np.minimum(1, np.abs((xx[1:] * xx[:-1]).sum(2))))
        )

    a = angle(x)
    i, j = np.unravel_index(a.argmax(), a.shape)
    p = angle(x[::skip])
    f, g = np.unravel_index(p.argmax(), p.shape)
    return dict(
        ends=details,
        crossings=crossings,
        over=sum(h > 0 for h in details),
        native=float(a[i, j]),
        at=float((i + 1) / skip),
        joint=LIMBS[j],
        step=float(p[f, g]),
        tick=int(f + 1),
        bone=LIMBS[g],
        elbow=sum(e[0] for e in steps),
        palm=sum(e[1] for e in steps),
        elbowMove=1000 * max(e[2] for e in steps),
        handMove=1000 * max(e[3] for e in steps),
    )


def run():
    data = {}
    for name, stage in (("820d", parent.STAGE), (STAGE.name, STAGE)):
        cache = (
            parent.HOME.with_name("motion821") / "arms-820d.json"
            if name == "820d"
            else OUT / "arms.json"
        )
        if (
            name == "820d"
            and cache.exists()
            and "crossings" in next(iter(read(cache).values()))
        ):
            a = read(cache)
        else:
            s = c.Study(stage)
            a = {
                k: measure(s, k) for k, r in s.menu.items() if r["family"] != "unarmed"
            }
            write(cache, a)
            del s
        data[name] = a
        flags = [(k, r) for k, v in a.items() for r in v["crossings"]]
        print("Shoulder reversals", len(flags), flags[:5], flush=True)
        print(
            name,
            len(a),
            {b: sum(v[b] for v in a.values()) for b in ["over", "elbow", "palm"]},
            "max elbow",
            round(max(max(v["ends"]) for v in a.values()) * 1000, 3),
            flush=True,
        )
        print(
            "steps over 60",
            sum(v["step"] > 60 for v in a.values()),
            "native > 20",
            sum(v["native"] > 20 for v in a.values()),
            flush=True,
        )
    old, new = data.values()
    assert old.keys() == new.keys()
    for key in ["native", "step", "elbow", "palm", "elbowMove", "handMove"]:
        print(
            key,
            sorted(
                [(round(v[key], 2), k, v["joint"], v["at"]) for k, v in new.items()],
                reverse=True,
            )[:5],
        )
        print(
            "increases",
            sorted(
                [(round(v[key] - old[k][key], 2), k) for k, v in new.items()],
                reverse=True,
            )[:4],
        )
    assert len(new) == 1468 and not any(x["over"] for x in new.values())


if __name__ == "__main__":
    run()
