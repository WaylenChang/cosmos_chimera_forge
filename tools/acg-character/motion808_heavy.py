"""Re-time the upper chain of grounded heavy strikes on the fitted 807B rig."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
import motion807_heavy as h

BASE = h.FITTING / "motion807b"
OUT = h.ROOT.parent / "motion808/heavy"
ROWS = h.ROOT / "room807b/trial.json"


def inputs():
    for filename, sha in {
        "studio.js": "924da69cdffe395a77c55da2b448f1e52855fb64d0ab2983ac1b0bb4733a7286",
        h.m.MODEL: "37fb9a76bf4d4c811174ec1795590a843a7af57f9c2ebca204a60158ab9dd300",
    }.items():
        assert h.m.digest(BASE / filename) == sha
    rows = [
        r
        for r in json.loads(ROWS.read_bytes())
        if r["folder"] == "heavy"
        and r["held"] in {"sword", "blade", "hammer", "axe"}
        and r["clip"].startswith("chr_atk_")
        and r["clip"].endswith(("_front", "_burst", "_dash", "_sweep"))
    ]
    assert len(rows) == len({r["clip"] for r in rows}) == 13
    js = (BASE / "studio.js").read_text("utf8")
    _, doc, arr = h.m.read(BASE / h.m.MODEL)
    h.b = h.source.b = h.profile(doc, arr)
    h.kit = {tag: h.group(js, tag)[2] for tag in {r["camera"] for r in rows}}
    clips = {c["name"]: c for c in doc["animations"]}
    for r in rows:
        assert h.m.digest(h.OUT / r["file"]) == r["source"]
        assert clips[r["clip"]]["extras"]["events30"] == r["events"] == [r["event"]]
    return rows, doc, arr


def phase(t, r):
    f = t - r["event"]
    swing = r["clip"].endswith(("_sweep", "_dash"))
    sword = r["held"] in ("sword", "blade")
    # Planted legs lead the head into contact. Spread cross-cut follow-through
    # over more frames. Separate rebound from blade recovery.
    if swing:
        release = {-6: -6.83, -4: -4.63, -2: -2.35, -1: -1.17, -0.25: -0.27}
        settle = {1: 0.68, 2: 1.90, 3: 2.83, 4: 3.54, 5: 4.33, 7: 6.50, 10: 9.92}
        # The tool passes the hip on recovery. Match the planted
        # lower body before the closest approach to the pelvis.
        if not sword:
            settle = {1: 0.68, 2: 1.90, 3: 2.83, 4: 3.54, 5: 4.33, 7: 7, 8: 8}
            if r["held"] == "axe" and r["clip"].endswith("_dash"):
                # The travelling hip arrives half a tick earlier than the
                # planted sweep. Rejoin before the closest fractional key.
                settle = {
                    1: 0.68,
                    2: 1.90,
                    3: 2.83,
                    4: 3.54,
                    5: 4.51,
                    6.25: 6.25,
                    6.5: 6.5,
                }
    else:
        release = {-6: -7.23, -4: -4.98, -2: -2.51, -1: -1.24, -0.25: -0.28}
        if sword:
            settle = {1: 0.73, 2: 1.93, 4: 4.26, 6: 6.49, 8: 7.83, 10: 9.82}
        else:
            settle = {1: 0.66, 2: 2.01, 4: 4.83, 6: 6.89, 8: 8.39, 10: 10.13}
    anchors = {
        -16: -16,
        -14: -14,
        -10: -10.80,
        **release,
        0: 0,
        **settle,
        14: 14,
        16: 16,
    }
    u = np.where(abs(f) < 14, h.curve(f, anchors) + r["event"], t)
    assert np.all(np.diff(u) > 0)
    return u


def wrists(q):
    return [h.fk(q, h.b, s)[s + "Hand"][1] for s in h.SIDES]


def grip(q):
    return [h.mv(h.tr(q["rotation"]), w - q["origin"]) for w in wrists(q)]


def strike(src, r):
    t = np.arange(len(src["time"])) / 4
    u = phase(t, r)
    q = h.retime(src, u, t)
    h.transform(q, h.b, h.rot("x", 0 * t), src)
    # Spherical interpolation can separate the wrists slightly. Fit the
    # handle to both interpolated stations in the current actor pose.
    target = [PchipInterpolator(t, w)(u) for w in grip(src)]
    a, b = wrists(q)
    axis = h.mv(q["rotation"], target[1] - target[0])
    q["rotation"] = h.align(axis, b - a) @ q["rotation"]
    q["origin"] = (a + b - h.mv(q["rotation"], target[0] + target[1])) / 2
    fixed = t == u
    for k, v in src.items():
        q[k][fixed] = v[fixed]
        assert np.isfinite(q[k]).all()
    assert fixed[r["event"] * 4]
    assert all(np.array_equal(src[k], q[k]) for k in h.LOWER + ["time"])
    error = max(
        np.linalg.norm(w - ref, axis=1).max() for w, ref in zip(grip(q), target)
    )
    return q, error


def speeds(q, r):
    v = h.mesh(r)
    j = 1 if r["held"] in ("sword", "blade") else 2
    p = v[v[:, j] > v[:, j].max() - 0.001].mean(0)
    x = q["origin"] + q["rotation"] @ p
    mm = np.linalg.norm(np.diff(x, axis=0), axis=1) * 120
    e = r["event"]
    speed = mm.reshape(-1, 4).mean(1)
    return dict(
        speed_mps=speed.tolist(),
        arrival=speed[e - 1],
        resistance=speed[e],
        follow=speed[e + 1 : e + 11].max(),
        floor_mm=h.elevation(q, v).min() * 1000,
        peak_120=mm.max(),
        max_joint_step=h.summarize(q, h.b, r, v)["largest_quarter_step"],
    )


def main():
    rows, _, _ = inputs()
    OUT.mkdir(exist_ok=True, parents=True)
    receipts = {}
    for r in rows:
        src = dict(np.load(h.OUT / r["file"]))
        q, slip = strike(src, r)
        k = r["clip"]
        before, after = speeds(src, r), speeds(q, r)
        receipts[k] = dict(control=before, candidate=after, grip_error_mm=slip * 1000)
        print(
            k,
            np.round(
                [
                    slip * 1000,
                    after["floor_mm"],
                    after["peak_120"],
                    after["arrival"],
                    after["resistance"],
                    after["follow"],
                ],
                3,
            ),
            after["max_joint_step"],
            flush=True,
        )
        p = OUT / r["file"]
        np.savez(p, **q)
        r["source"] = h.m.digest(p)
    h.write(OUT / "comparison.json", receipts)
    for k, v in receipts.items():
        a, b = v["control"], v["candidate"]
        assert b["arrival"] > max(b["follow"], a["arrival"]), k
        assert b["resistance"] < a["resistance"], k
        assert b["floor_mm"] > -0.11 and v["grip_error_mm"] < 0.3, k
    h.write(OUT / "trial.json", rows)


if __name__ == "__main__":
    main()
