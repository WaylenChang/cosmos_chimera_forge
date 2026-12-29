"""Summarize the 652 full-resolution support, hand and unchanged-curve review."""

import csv
import json
from hashlib import sha256
from motion652_support import h, source, OUT, STAGE, OLD, NAMES, MODEL, read, np, R, fk
from motion652_check import live
from motion430_fist import deform, surface
from motion502_digits import test_points


def review():
    raw, d, a = read(STAGE / MODEL)
    _, control, arr = read(OLD / MODEL)
    report = {"641_sha256": sha256(raw).hexdigest()}
    for name in NAMES:
        q = source(d, a, name)
        old = source(control, arr, name)
        assert all(np.array_equal(q[k], old[k]) for k in q)
        patch = dict(np.load(OUT / (name + ".npz")))
        assert patch.keys() <= q.keys() and np.array_equal(q["time"], patch["time"])
        rows = list(csv.DictReader((OUT / (name + "_fit.csv")).open()))
        start, end = (22, 44) if name == NAMES[0] else (6, 9)
        active = [r for r in rows if start <= float(r["frame"]) <= end]
        assert (
            len(rows) == 4 * (len(q["time"]) - 1) + 1
            and len(active) == 4 * (end - start) + 1
        )

        def span(rs, k):
            vals = [float(r[k]) for r in rs]
            return [min(vals), max(vals)]

        rec = {
            "updated": sorted(set(patch) - {"time"}),
            "keys": len(q["time"]),
            "dense": len(rows),
            "support": [start, end],
            "641_matches_445": True,
            "pose_npz_sha256": sha256((OUT / (name + ".npz")).read_bytes()).hexdigest(),
            "minimum_mm": span(rows, "min_mm")[0],
            "hand_forearm_contacts": [
                (r["frame"], r["arm_skin_at_key"])
                for r in rows
                if r["arm_skin_at_key"] not in ("", "{}")
            ],
            "local_step_deg": {},
            "skin_support": {
                k: span(active, k)
                for k in rows[0]
                if k.endswith("_mm")
                or k
                in ["palm_down", "roll", "bend", "twist", "elbow_flex", "elbow_plane"]
            },
        }
        for b, v in patch.items():
            if b in ("time", "hip"):
                continue
            rot = R.from_quat(v)
            speed = np.rad2deg((rot[1:] * rot[:-1].inv()).magnitude())
            rec["local_step_deg"][b] = [
                round(float(speed.max()), 3),
                int(speed.argmax() + 1),
            ]
        m, delta = fk(d, a, live(q | patch, 4))
        P = m["RightHand"][start * 4 : end * 4 + 1, :3, 3].copy()
        if name == NAMES[1]:
            P[:, 2] += np.arange(len(P)) * 0.065 / 4
        rec["wrist_drift_from_initial_mm"] = round(
            float(1000 * np.max(np.linalg.norm(P - P[0], axis=1))), 4
        )
        if name == NAMES[0]:
            rec["hip_y_m"] = patch["hip"][:, 1].astype(float).round(6).tolist()
            rec["peak_drop_mps"] = round(
                float(30 * np.diff(patch["hip"][:, 1]).min()), 5
            )
        rec["finger_crossings"] = {}
        for side in h.SIDES:
            f, labels, g, x = surface(d, a, side)
            ids = [
                np.flatnonzero([k.startswith(b) for k in labels])
                for b in (*h.DIGITS, "Hand")
            ]
            hits = {}
            for i in range(len(rows)):
                verts = deform(g, {k: delta[k][i] for k in g}, len(x))
                counts = test_points(verts, f, ids, labels)
                if counts:
                    hits[i / 4] = dict(counts)
            rec["finger_crossings"][side] = hits
        report[name] = rec
        print(
            name,
            rec["skin_support"],
            rec["wrist_drift_from_initial_mm"],
            rec["finger_crossings"],
            flush=True,
        )
    (OUT / "summary.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    review()
