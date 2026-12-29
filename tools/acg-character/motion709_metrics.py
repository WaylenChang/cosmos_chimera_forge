"""Contract, hand coordinates and archery seam measurements."""

from hashlib import sha256
import json
from motion709_arms import OUT, R, setup, details, h
from motion709_arms import patched, prop, np


def ang(a, b):
    return np.degrees((R.from_quat(a) * R.from_quat(b).inv()).magnitude())


def run():
    doc, arr, inv, pose, sources = setup()
    report = {}
    states = {}
    for k, (t, q) in sources.items():
        state = patched(k, q, t)
        states[k] = state
        before = pose(q, 4)
        after = pose(state, 4)
        vv = prop(k)
        file = OUT / "body" / (k + ".npz")
        rec = report[k] = {
            "keys": len(t),
            "hash": sha256(file.read_bytes()).hexdigest(),
        }
        with np.load(file) as data:
            rec["steps_deg"] = {
                b: float(ang(data[b][1:], data[b][:-1]).max())
                for b in data.files
                if b != "time"
            }
        for s in h.SIDES:
            B = details(before, inv, s)
            A = details(after, inv, s)
            wrist = s + "Hand"
            elbow = s + "LowerArm"
            dist = (
                np.linalg.norm(before[wrist][:, :3, 3] - after[wrist][:, :3, 3], axis=1)
                * 1000
            )
            rot = np.degrees(
                (
                    R.from_matrix(before[wrist][:, :3, :3])
                    * R.from_matrix(after[wrist][:, :3, :3]).inv()
                ).magnitude()
            )
            hold = vv["release"] < 1 if s == "Right" else np.ones(len(t), bool)
            rec[s] = dict(
                raw_peak_deg=np.max(abs(B), axis=1).tolist(),
                solved_peak_deg=np.max(abs(A), axis=1).tolist(),
                native_mm=float(dist[::4].max()),
                dense_mm=float(dist.max()),
                holding_palm_deg=float(rot[::4][hold].max()),
                dense_palm_deg=float(rot[: np.flatnonzero(hold)[-1] * 4 + 1].max()),
                max_elbow_delta_mm=float(
                    1000
                    * np.linalg.norm(
                        after[elbow][:, :3, 3] - before[elbow][:, :3, 3], axis=1
                    ).max()
                ),
            )
        print(
            k,
            [
                (
                    round(rec[s]["solved_peak_deg"][0], 2),
                    round(rec[s]["solved_peak_deg"][1], 2),
                    round(rec[s]["dense_mm"], 2),
                )
                for s in h.SIDES
            ],
            round(max(rec["steps_deg"].values()), 1),
        )
    report["seams"] = {}
    for pair in [
        ("bow_notch", "bow_2h_draw"),
        ("bow_2h_draw", "bow_aim_idle"),
        ("bow_aim_idle", "bow_2h_release"),
        ("bow_aim_idle", "bow_aim_idle"),
        ("wpn_bow_idle", "wpn_bow_idle"),
    ] + [("wpn_bow_idle", "atk_bow_" + k) for k in ["line", "cone", "arc"]]:
        a, b = [states["chr_" + name] for name in pair]
        report["seams"][" -> ".join(pair)] = max(
            float(ang(a[c][-1], b[c][0])) for c in a if c[1] == "rotation"
        )
    print("seam peak", max(report["seams"].values()))
    (OUT / "metrics.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    run()
