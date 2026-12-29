"""Check 810 weapon timing, continuous hand stations, and stitched spins."""

from motion809_heavy import point
from motion810_heavy import (
    HORSE,
    OUT,
    h,
    np,
    json,
    baseline,
    inputs,
    arms,
    wrist,
    unit,
    leg,
    R,
    geometry,
)


def check(q, r, src):
    k = r["clip"]
    assert np.array_equal(src["time"], q["time"])
    assert all(np.isfinite(v).all() for v in q.values())
    metrics = {}
    for tag, take in (("809C", src), ("810", q)):
        tip = take["origin"] + take["rotation"] @ point(r, geometry(r))
        _, E, W = arms(take)["Right"]
        cos = (unit(W - E) * unit(tip - W)).sum(1)
        arc = np.rad2deg(np.arccos(cos.clip(-1, 1)))
        probe = 4 * (r["event"] + np.array([-10, -6, -3, -1, 0, 2, 5, 8]))
        pose = R.from_quat(take["RightLowerArm"])
        step = np.rad2deg((pose[1:] * pose[:-1].inv()).magnitude())
        metrics[tag] = dict(
            elbow_step_deg=float(step.max()),
            arm_tip_deg=arc[probe[probe < len(arc)]].round(2).tolist(),
        )
    if k in HORSE:
        for side, station in [("Left", -0.28), ("Right", -0.144)]:
            assert np.max(abs(wrist(q, side)[140:173, 1] - station)) < 0.001
        legs = [leg(q, s)[0] for s in h.SIDES]
        assert np.max(abs(legs[0][20:61, 0] + legs[1][20:61, 0])) < 0.001
        assert max(abs(p[20:61, 1] - 0.145).max() for p in legs) < 0.001
        assert (legs[0][60, 0] - legs[1][60, 0]) >= 0.719
        assert legs[0][200, 1] > 0.205 and legs[1][200, 1] < 0.15
        assert legs[1][232, 1] > 0.18 and legs[0][232, 1] < 0.15
        assert np.max(abs(h.elevation(q, geometry(r))[166:173] - 0.00045)) < 0.00001
    if k.endswith("_whirlwind"):
        parts = [
            dict(np.load(OUT / (k + "_" + s + ".npz")))
            for s in ["start", "loop", "finish"]
        ]
        error = 0
        for name, v in q.items():
            if name == "time":
                continue
            a, b, c = [part[name] for part in parts]
            combined = np.concatenate([a[:-1], b[:-1], b[:-1], c])
            diff = abs(v - combined)
            if name[0].isupper():
                diff = np.minimum(
                    np.linalg.norm(v - combined, axis=1),
                    np.linalg.norm(v + combined, axis=1),
                )
            error = max(error, float(diff.max()))
        metrics["stitch"] = error
        assert error < 1e-5, (k, error)
    return metrics


def main():
    base, _, _ = inputs()
    rows = json.loads((OUT / "trial.json").read_bytes())
    assert len(rows) == len(base) == len({r["clip"] for r in rows})
    audit = json.loads((OUT / "audit.json").read_bytes())
    stats = {}
    events = []
    samples = 0
    for r in rows:
        k = r["clip"]
        assert r["events"] == base[k]["events"]
        assert h.m.digest(OUT / r["file"]) == r["source"]
        q = dict(np.load(OUT / r["file"]))
        samples += len(q["time"])
        if "_whirlwind_" in k:
            continue
        stats[k] = check(q, r, baseline(base[k]))
        events.extend(audit[k]["observed"])
    summary = dict(
        count=len(rows),
        samples=samples,
        contacts=len(events),
        floor_mm=min(a["low_mm"] for a in audit.values()),
        stitch=max(a.get("stitch", 0) for a in stats.values()),
        lateral_mm=max(abs(e["offset_x"]) * 1000 for e in events),
        grip_mm=max(a["grip_mm"] for a in audit.values()),
        peak_steps=max(a["largest_angle"][1] for a in audit.values()),
    )
    print(summary)
    assert all(e["peak_relative"] == -1 for e in events)
    for k, entry in stats.items():
        if k.endswith("_front") or k == "chr_atk_sword_2h_sweep":
            print(k, entry)
    h.write(OUT / "verified.json", dict(summary=summary, clips=stats))


if __name__ == "__main__":
    main()
