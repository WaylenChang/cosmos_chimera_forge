"""Physical contracts retained across role-specific changes. Run on reopened files."""

from motion816_stage import Study, STAGE, OUT, TAG, read, write, digest, m, np
from motion816_blades import leg
from motion816_heavy import grips, h, saved
from motion816_support import floor
from motion815_heavy import Scan
from collections import Counter
import sys


def strikes(s):
    # Every new lateral sweep needs an actual split stance. Check the landing
    # of a jump independently from the airborne strike direction.
    count = Counter()
    poses = {}
    for k in s.routes:
        row = s.menu[k]
        mode = row.get("mode")
        if mode in ("sweep_l", "sweep_r"):
            mode = "ground"
            tick = s.clips[k]["extras"]["events30"][0]
        elif mode in ("roll", "jump") and row.get("direction") in ("left", "right"):
            tick = 52 if mode == "roll" else 46
        else:
            continue
        q = s.read(k)
        i = tick * 4
        L, R = [leg(q, s.b, side)[-1][1] for side in ("Left", "Right")]
        stride = abs(L[i, 2] - R[i, 2])
        assert stride > 0.45, (k, tick, stride)
        poses[k] = dict(
            stance=mode,
            tick=tick,
            stride_mm=float(1000 * stride),
            hip_mm=float(1000 * q["hip"][i, 1]),
        )
        count[mode] += 1
        if row["family"] in ("heavy", "mobile"):
            height = float(floor(s, k, q).min())
            assert height >= 0, (k, height)
            poses[k]["floor_mm"] = 1000 * height
    assert count == dict(ground=86, roll=86, jump=86), count
    return poses


def heavy(s):
    rows = {}
    for part, at in (("front", 42), ("jump", 50), ("roll", 53)):
        k = "chr_atk_sword_2h_" + part
        q = s.read(k)
        height = floor(s, k, q)
        (hit,) = s.clips[k]["extras"]["events30"]
        assert int(height.argmin()) == 4 * at and at == hit + 7, k
        assert (
            0 <= height.min() < 0.001
            and max(np.diff(height[4 * hit : 4 * at + 1])) < 1e-6
        ), k
        rows[k] = dict(contact=hit, ground=at, gap_mm=float(height.min() * 1000))
    for stem in ("axe_2h", "axe_hammer_2h"):
        for part in (
            "rise",
            "sneak_rise",
            "sweep_l",
            "sweep_r",
            "jump_left",
            "jump_right",
            "jump_backward",
            "roll_left",
            "roll_right",
            "roll_backward",
        ):
            k = "chr_atk_" + stem + "_" + part
            q = s.read(k)
            i = 4 * s.clips[k]["extras"]["events30"][0]
            stations = {side: p[:, 1] for side, (p, _) in grips(q).items()}
            for side, pos in (("Left", -0.28), ("Right", -0.144)):
                assert abs(stations[side][i] - pos) < 1e-4, (k, side, stations[side][i])
                assert abs(stations[side][-1] - saved(stem)[side][0][1]) < 0.001, (
                    k,
                    side,
                )
            rows[k] = dict(
                stations_mm={side: float(a[i] * 1000) for side, a in stations.items()}
            )
    return rows


def contacts(s):
    old = Study()
    review = read(OUT.parent / "heavy" / "final.json")
    result = {}
    for k, row in review.items():
        if "ticks" not in row:
            continue
        cam = s.menu[k]["camera"]
        h.kit = {cam: s.kit(cam)}
        scan = Scan(s.d, s.a, dict(held=s.track(k)["held"], camera=cam))
        idx = (np.array(row["ticks"]) * 4).astype(int)
        a, b = [scan.audit(source.read(k), idx) for source in (old, s)]
        result[k] = dict(
            ticks=row["ticks"],
            before=a,
            after=b,
            added=sorted(set(b) - set(a)),
            removed=sorted(set(a) - set(b)),
        )
        print(k, a, b, flush=True)
    assert sum(len(x["ticks"]) for x in result.values()) == 38
    write(OUT / "contacts.json", result)
    print(
        "Flagged poses",
        *[sum(len(x[field]) for x in result.values()) for field in ("before", "after")],
    )


if __name__ == "__main__":
    s = Study(STAGE)
    h.b = h.source.b = s.b
    result = dict(
        tag=TAG,
        model=digest(STAGE / m.MODEL),
        player=digest(STAGE / "studio.js"),
        sweeps=strikes(s),
        heavy=heavy(s),
    )
    write(OUT / "contracts.json", result)
    print(
        "Reopened",
        len(result["sweeps"]),
        "sweeps and",
        len(result["heavy"]),
        "heavy strikes",
        flush=True,
    )
    if "--contacts" in sys.argv:
        contacts(s)
