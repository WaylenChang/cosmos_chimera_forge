"""Motion 674 optional horizontal correction at the hips, preserving the event."""

from motion674_audit import rig, OUT, P, h, read, digest
from motion666_roll import contacts, sample, order_all
import numpy as np
import json


def run():
    d, a, t, q, m, inv, _ = rig()
    assert read(OUT / "audit.json")["input_sha256"] == digest(P)
    x = contacts(d, a)

    def soles(p):
        data = {}
        for side in h.SIDES:
            idx = x[-1][side + "Sole"]
            w = p[side + "Foot"] @ inv[side + "Foot"]
            data[side] = w[:, :3, :3] @ x[1][idx].T + w[:, :3, 3:4]
        return data

    before = soles(m)
    ids = {s: np.argmin(v[120, 1]) for s, v in before.items()}
    left = before["Left"][:, :, ids["Left"]]
    target = (left[120] - left[::4]) * [1, 0, 1]
    # Preserve the native sample clock. A light temporal regularizer
    # rejects tiny one-key lateral reversals while preserving the plant.
    D = np.diff(np.eye(len(t)), 2, axis=0)
    weight = np.eye(len(t)) + 0.09 * D.T @ D
    correction = np.linalg.solve(weight, target)
    correction -= correction[30]
    hip = q["Hips", "translation"].copy()
    hip += np.einsum("nji,nj->ni", m["Root"][::4, :3, :3], correction)
    assert np.array_equal(hip[30], q["Hips", "translation"][30]) and np.array_equal(
        hip[:, 1], q["Hips", "translation"][:, 1]
    )
    edited = q.copy()
    edited["Hips", "translation"] = hip
    order, _, _ = h.rig(d, a)
    order_all(d, order)
    posed = h.pose(d["nodes"], order, sample(edited, len(t), 4), 193)
    after = soles(posed)
    assert np.array_equal(m["Root"], posed["Root"])
    worst_event = max(np.max(abs(posed[k][120] - v[120])) for k, v in m.items())
    assert worst_event == 0
    for k, v in m.items():
        assert np.array_equal(v[:, :3, :3], posed[k][:, :3, :3])

    def metrics(foot):
        out = {}
        for s, v in foot.items():
            track = v[:, :, ids[s]]
            # Track horizontal movement at the same near-floor material point.
            xz = track[:, [0, 2]] * 1000
            low = v[:, 1].min(axis=1)
            same = (v[1:, 1] - low[1:, None] < 0.002) & (
                v[:-1, 1] - low[:-1, None] < 0.002
            )
            speed = np.linalg.norm(np.diff(v[:, [0, 2]], axis=0), axis=1) * 120
            near = speed[same]
            out[s] = dict(
                xz_span_mm=np.ptp(xz, axis=0).tolist(),
                max_drift_mm=float(np.linalg.norm(xz - xz[120], axis=1).max()),
                near_floor_rms_mps=float(np.sqrt((near**2).mean())),
                near_floor_peak_mps=float(near.max()),
                floor_mm_range=(1000 * np.array([low.min(), low.max()])).tolist(),
            )
        return out

    result = dict(
        before=metrics(before),
        after=metrics(after),
        event_delta=worst_event,
        entry_mm=(correction[0] * 1000).tolist(),
        exit_mm=(correction[-1] * 1000).tolist(),
        max_step_mm=float(
            np.linalg.norm(np.diff(correction, axis=0), axis=1).max() * 1000
        ),
        max_offset_mm=float(np.linalg.norm(correction, axis=1).max() * 1000),
    )
    for s in h.SIDES:
        assert (
            result["after"][s]["near_floor_rms_mps"]
            < result["before"][s]["near_floor_rms_mps"]
        )
        assert np.max(abs(before[s][:, 1] - after[s][:, 1])) < 1e-6
    print(json.dumps(result), flush=True)
    assert result["after"]["Left"]["max_drift_mm"] < 4
    (OUT / "optional.json").write_text(json.dumps(result, indent=2))
    np.savez(OUT / "optional.npz", time=t, hip=hip)
    return before, after


if __name__ == "__main__":
    run()
