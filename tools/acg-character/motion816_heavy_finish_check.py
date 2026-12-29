"""Inspect the three sword finishes before export."""

from motion816_stage import Study, HOME, write
from motion816_heavy import apply, h, geometry, np, grips
from motion816_heavy_strike import strike
from motion814_heavy import check, point
from motion815_heavy import Scan, saved
from copy import deepcopy
from scipy.spatial.transform import Slerp, Rotation as R


def audit():
    s = Study()
    apply(s)
    keys = ["chr_atk_sword_2h_" + suffix for suffix in ("front", "jump", "roll")]
    old = {k: deepcopy(s.edits[k]) if k in s.edits else s.read(k) for k in keys}
    strike(s)
    v = geometry()["sword_2h"]
    cam = s.menu[keys[0]]["camera"]
    h.kit = {cam: s.kit(cam)}
    scan = Scan(s.d, s.a, dict(held="sword", camera=cam))
    out = HOME / "heavy" / "finish.json"
    assert not out.exists()
    results = {}
    for k in keys:
        a, b = old[k], s.edits[k]
        (event,) = s.clips[k]["extras"]["events30"]
        j = event * 4
        item = results[k] = dict(event=event)
        st = grips(a)
        err = max(
            abs(x - y).max()
            for side, frame in grips(b).items()
            for x, y in zip(frame, st[side])
        )
        assert err < 1e-5
        item["max_abs_grip_difference"] = float(err)
        assert all(
            np.abs(a[name][: j + 1] - b[name][: j + 1]).max() < 1e-6
            for name in ("origin", "rotation", "hip")
        )
        ticks = j + 4 * np.array([2, 4, 6, 7, 8, 10, 12])
        item["ticks"] = (ticks / 4).tolist()
        for name, q in (("before", a), ("after", b)):
            r = item[name] = check(q, dict(clip=k), v, saved("sword_2h"))
            pos = q["origin"] + q["rotation"] @ point({"held": "sword"}, v)
            r["working_end_at_forward_contact"] = pos[j].tolist()
            r["working_end_at_ground"] = pos[j + 28].tolist()
            y = h.elevation(q, v)
            r["min_tick"] = float(y.argmin() / 4)
            r["upward_steps_on_descent"] = int((np.diff(y[j : j + 29]) > 1e-6).sum())
            n = 8 * (len(y) - 1) + 1
            dense = dict(
                origin=np.array(
                    [
                        np.interp(np.linspace(0, q["time"][-1], n), q["time"], col)
                        for col in q["origin"].T
                    ]
                ).T,
                rotation=Slerp(q["time"], R.from_matrix(q["rotation"]))(
                    np.linspace(0, q["time"][-1], n)
                ).as_matrix(),
            )
            r["dense_min_mm"] = float(h.elevation(dense, v).min() * 1000)
            r["screen"] = scan.audit(q, ticks)
        print(k, item, flush=True)
        write(out, results)


if __name__ == "__main__":
    audit()
