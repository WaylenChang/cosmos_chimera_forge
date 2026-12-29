"""Keep the head down while the lead hand returns. Load both knees before lifting."""

from motion817_heavy_lift import downward, AXES
from motion816_support import floor
from motion816_blades import move_ankle
from motion817_carry import SIDES, phase, np, ease, leg, norm


def plant(s, k, q):
    t = phase(q)
    e = s.clips[k]["extras"]["events30"][0]
    dt = t - e - 8
    if not k.endswith("_roll"):
        from motion817_carry import world, frame, grips, hull
        from motion816_heavy import arms, solve, pulse

        # The butt must pass the rib cage before it travels behind the hips.
        B, _ = frame(world(q, s.b), s.b)
        center = sum(x[-1] for x in arms(q).values()) * 0.5
        u = pulse(t, e + 11, 3)
        v = hull(s.kit(s.menu[k]["camera"])["parts"][s.track(k)["held"]])
        solve(
            q,
            q["rotation"],
            center + u[:, None] * (B @ np.array([0.12, 0, 0.04])),
            grips(q),
            u > 0,
            v,
            cap=0.371,
        )
    y = floor(s, k, q)
    level = y[4 * (e + 8)]
    target = np.minimum(y, level + 0.0015)
    # The lead hand arrives at tick seven. Transfer the load from the
    # ground through both feet, without sliding either plant.
    shift = np.zeros_like(q["hip"])
    shift[:, 1] = (target - y) * (dt > 0) * (1 - ease(dt, 7, min(16, dt[-1])))
    for d in SIDES:
        move_ankle(q, s.b, d, shift, np.zeros_like(shift))
    q["hip"] += shift
    q["origin"] += shift


def apply(s):
    for k, q in s.edits.items():
        if s.menu[k]["stem"] in AXES and downward(k):
            plant(s, k, q)


if __name__ == "__main__":
    import motion816_stage as c, motion817_heavy as H, motion817_heavy_lift as L
    from motion816_audit import peak
    from motion815_heavy import Scan

    s = c.Study(c.STAGE)
    H.apply(s)
    L.apply(s)
    for k, q in s.edits.items():
        if s.menu[k]["stem"] not in AXES or not downward(k):
            continue
        old = {d: leg(q, s.b, d)[-1][1] for d in SIDES}
        plant(s, k, q)
        e = s.clips[k]["extras"]["events30"][0]
        err = max(norm(leg(q, s.b, d)[-1][1] - old[d]).max() for d in SIDES)
        print(
            k,
            "ankle",
            round(1e3 * err, 3),
            "hip",
            q["hip"][:, 1].min().round(3),
            "knee",
            min(leg(q, s.b, d)[-2][1][:, 1].min() for d in SIDES).round(3),
            "step",
            peak(
                (
                    4,
                    None,
                    np.stack(
                        [q[z] for z in s.names if z not in ("hip", "time")], axis=1
                    ),
                )
            ),
            flush=True,
        )
        if k.startswith("chr_atk_axe") and k.endswith(("front", "jump")):
            cam = s.menu[k]["camera"]
            H.h.kit = {cam: s.kit(cam)}
            scan = Scan(s.d, s.a, dict(held=s.track(k)["held"], camera=cam))
            print(
                "new",
                scan.audit(q, np.arange(4 * (e + 9), 4 * (e + 14), 1)),
                flush=True,
            )
