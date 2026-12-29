"""Compare 728 with E without feeding any mounted rotations to the solver."""

from hashlib import sha256
import json
import numpy as np
from motion740_candidate import (
    OUT,
    CLIPS,
    BASE,
    setup,
    fk,
    br,
    IDLE,
    DASH,
    FRONT,
    BLOCK,
    RANGED,
    SWEEP,
)


def measured(ctx, q):
    m, d = fk(*ctx[:2], q)

    def p(name):
        return m["Right" + name][:, :3, 3]

    c, a, e, w = [p(n) for n in ("Shoulder", "UpperArm", "LowerArm", "Hand")]
    gap = (a - e)[:, 1] * 1e3
    return dict(
        min_gap=float(gap.min()),
        min_gap_at=float(gap.argmin() / 4),
        median_gap=float(np.median(gap)),
        min_clavicle_to_elbow=float((c - e)[:, 1].min() * 1000),
        right_clavicle=c.tolist(),
        right_shoulder=a.tolist(),
        right_elbow=e.tolist(),
        right_wrist=w.tolist(),
        shaft=q["rotation"][:, :, 1].tolist(),
    )


def run():
    ctx = setup()
    targets = {}
    for group in ("516/source", "524"):
        targets.update(json.loads((BASE / f"motion{group}/targets.json").read_bytes()))
    oldctx = br.setup()
    report = {}
    stats = json.loads((OUT / "metrics.json").read_bytes())
    for k, s in stats.items():
        folder = "body" if k in CLIPS else "transitions"
        path = OUT / folder / (k + ".npz")
        q = dict(np.load(path))
        if k in CLIPS:
            prev = br.sample(oldctx, k)
            if k in (BLOCK, IDLE):
                prev.update(dict(np.load(br.OUT / "body" / (k + ".npz"))))
        else:
            prev = dict(np.load(br.OUT / folder / (k + ".npz")))
        assert set(q) == set(prev) and np.allclose(q["time"], prev["time"])
        before = measured(ctx, prev)
        after = measured(ctx, q)
        assert after["min_gap"] > 40
        assert all(
            s[name]["grip_mm"] < 0.05
            and s[name]["max_bend_deg"] < 30
            and s[name]["max_abs_roll_deg"] < 86
            for name in ["Left", "Right"]
        )
        assert s["Left"]["axis_dot"][1] < -0.9999 and s["Right"]["axis_dot"][0] > 0.9999
        assert s["max_joint_step_deg"] < 7
        assert all(np.max(abs(np.linalg.norm(q[b], axis=1) - 1)) < 1e-5 for b in ctx[2])
        assert all(
            np.min(abs((prev[b] * q[b]).sum(1))) > 0.99999
            for b in ctx[2]
            if any(t in b for t in ("Thumb", "Index", "Middle", "Ring", "Little"))
        )
        tip = br.tip(q)
        dest = dict(
            sha256=sha256(path.read_bytes()).hexdigest(), before=before, after=after
        )
        if k in (DASH, FRONT, RANGED, SWEEP):
            t = targets[k]
            i = 4 * t["frame"]
            axis = q["rotation"][i, :, 1]
            ray = t["aim_target_m"] - tip[i]
            error = np.linalg.norm(tip[i] - t["actor_space_m"])
            diff = np.linalg.norm(axis - t["direction"])
            velocity = (tip[i + 4] - tip[i - 4]) * 15
            assert error < 1e-5 and diff < 1e-4 and axis[2] > 0.88
            assert np.linalg.norm(ray - (3 * axis if k == RANGED else 0)) < 1e-4
            assert np.linalg.norm(br.tip(prev) - tip, axis=1).max() < 1e-5
            assert (
                velocity[0] > 4
                if k == SWEEP
                else True
                if k == RANGED
                else velocity[2] > 0
            )
            dest["event"] = dict(
                frame=t["frame"],
                name=t["mark"],
                tip=tip[i].tolist(),
                axis=axis.tolist(),
                tip_error_mm=error * 1e3,
                dir_residual=diff,
                velocity=velocity.tolist(),
                aim=t["aim_target_m"],
                elbow_drop_mm=(
                    after["right_shoulder"][i][1] - after["right_elbow"][i][1]
                )
                * 1e3,
            )
        if k == DASH:
            assert abs(q["hip"][-1, 2] - q["hip"][0, 2] - 0.82) < 1e-6
        report[k] = dest
        print(
            k,
            round(before["min_gap"], 1),
            round(after["min_gap"], 1),
            round(after["min_clavicle_to_elbow"], 1),
            dest.get("event", {}).get("tip_error_mm", ""),
            flush=True,
        )
    (OUT / "audit.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    run()
