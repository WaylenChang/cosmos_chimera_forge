"""Verify the mounted 819 guards and compare all unchanged takes to 818C."""

from motion819_stage import base, c, TAG, STAGE, OUT, META, patch, write, read
from motion819_sword import h, np, balance, triangle, STEM, grips, chest, tr, phase
from motion818_brace import mv
from motion817_audit import measure
from motion815_heavy import Scan
import motion816_audit as audit


def check():
    with patch.multiple(
        audit,
        STAGE=STAGE,
        META=META,
        OUT=OUT,
        TAG=TAG,
        Study=lambda stage=base.STAGE: c.Study(stage),
    ):
        audit.run()
    integrity = read(OUT / "integrity.json")
    assert integrity["edited"] == 48 and not integrity["largeSteps"][1]
    assert all(
        r["mode"] in ("guard", "block", "parry")
        for r in read(OUT / "changes.json").values()
    )


def sword(s):
    h.b = h.source.b = s.b
    h.kit = {499: s.kit(499)}
    data = {}
    for k in read(OUT / "owners.json")["motion819_sword"]:
        held = s.track(k)["held"]
        scan = Scan(s.d, s.a, dict(held=held, camera=499))
        com = balance(STEM, triangle(h.kit[499]["parts"][held]))
        q = s.read(k)
        t = phase(q)
        C, B = chest(q)
        off = mv(tr(B), q["origin"] + q["rotation"] @ com - C)
        normal = tr(B) @ q["rotation"]
        active = (t >= 8) & (t <= t[-1] - 9)
        g = grips(q)
        m = measure(s, k, q)
        idx = np.unique(
            np.r_[
                np.arange(0, len(t), 8),
                len(t) - 1,
                4 * np.array([5, 7, 11, 13, 15, 19, 29, 33]),
            ]
        )
        r = data[k] = dict(
            keys=len(t),
            active_keys=int(active.sum()),
            balance_mm=(1000 * com).tolist(),
            center_mm=float(np.linalg.norm(off[active, :2], axis=1).max() * 1000),
            all_center_mm=float(np.linalg.norm(off[:, :2], axis=1).max() * 1000),
            depth_mm=[float(f(off[:, 2]) * 1000) for f in (min, max)],
            normal_deg=float(
                np.rad2deg(np.arcsin(np.linalg.norm(normal[:, :2, 0], axis=1).max()))
            ),
            axis_deg=float(np.rad2deg(np.arcsin(np.abs(normal[:, 2, 1]).max()))),
            hand_mm={
                d: [float(f(g[d][0][:, 1]) * 1000) for f in (min, max)] for d in g
            },
            peak_wrist_deg={d: m[d]["wrist"] for d in g},
            skin_ticks=t[idx].tolist(),
            flags=scan.audit(q, idx),
        )
        write(OUT / "sword.json", data)
        print(k, {n: v for n, v in r.items() if n != "skin_ticks"}, flush=True)
    for k, r in data.items():
        assert (
            r["center_mm"] < 0.01 and r["axis_deg"] < 0.001 and r["normal_deg"] < 0.001
        ), k
        assert all(
            abs(y - v) < 0.01
            for d, v in [("Left", 605), ("Right", 52)]
            for y in r["hand_mm"][d]
        ), k
        assert not r["flags"], k


def stocks(s):
    from motion819_stock import world, pose, geo, norm
    from motion817_guards import wrist
    from motion818_guards import dot

    data = {}
    for k in read(OUT / "owners.json")["motion819_stock"]:
        r = s.menu[k]
        q = s.read(k)
        W = world(q, s.b)
        C = W["UpperChest"][0] @ s.b["UpperChest"][:3, :3].T
        chest = 0.4 * W["Chest"][1] + 0.6 * W["Neck"][1]
        table = s.track(k)
        M, P = pose(table, W, "Right")
        mid, axis = geo(s, r, table, "Right", None)
        off = mv(tr(C), P + M @ mid - chest)
        t = phase(q)
        active = (
            (t >= 10) & (t <= t[-1] - 10)
            if r["mode"] == "guard"
            else (t >= 12) & (t <= 18)
        )
        row = data[k] = dict(
            keys=len(t),
            center_mm=float(norm(off[active, :2]).max() * 1000),
            axis_deg=float(
                np.degrees(np.arcsin(abs(dot(M[:, :, axis], C[:, :, 2])[active]).max()))
            ),
        )
        for side in ("Left", "Right"):
            H, hand = W[side + "Hand"]
            x = mv(tr(M), hand - P)
            row[side] = dict(
                wrist_deg=float(wrist(W, side).max()),
                drift_mm=float(norm(x - x[0]).max() * 1000),
            )
            if side == "Left":
                rel = x - [0.074, -0.0598, 0.0549]
                a = (tr(M) @ H)[:, :, 0]
                height = dot(rel, a)
                radius = norm(rel - a * height[:, None])
                row["advance_mm"] = float((height.max() - height[0]) * 1000)
                row["radius_drift_mm"] = float(abs(radius - radius[0]).max() * 1000)
    write(OUT / "stock.json", data)
    for metric in ("center_mm", "axis_deg", "advance_mm", "radius_drift_mm"):
        print(metric, max((r[metric], k) for k, r in data.items()))
    for k, r in data.items():
        assert (
            r["center_mm"] < 0.01
            and r["axis_deg"] < 0.001
            and abs(r["advance_mm"] - 12) < 0.01
        ), k
        assert r["Right"]["drift_mm"] < 0.01 and r["radius_drift_mm"] < 0.01, k


if __name__ == "__main__":
    import sys

    if "--pose" in sys.argv:
        s = c.Study(STAGE)
        stocks(s)
        sword(s)
    else:
        check()
