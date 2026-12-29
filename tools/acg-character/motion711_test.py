"""Offline 711 acceptance and event checks on 428."""

import motion711_body as b
from motion711_body import OUT, P, np, json
from hashlib import sha256

targets = {}
for source in ["516/source", "524"]:
    targets.update(json.loads((P / f"motion{source}/targets.json").read_bytes()))
game = json.loads((P / "motion700/branches.json").read_bytes())["modes"]["two_handed"]
report = json.loads((OUT / "validation.json").read_bytes())
assert set(report) == set(b.K)
out = {}
for k, r in report.items():
    path = OUT / "body" / (k + ".npz")
    q = np.load(path)
    assert set(q) == {"time"} | {
        side + joint
        for side in ("Left", "Right")
        for joint in ("UpperArm", "LowerArm", "Hand")
    }
    row = next(v for v in game if "chr_" + v[0] == k)
    assert not row[1] and len(q["time"]) == 4 * (row[3] - 1) + 1
    assert np.allclose(q["time"], np.arange(len(q["time"])) / 120)
    for key in set(q) - {"time"}:
        assert np.max(np.abs(b.norm(q[key]) - 1)) < 1e-6
        assert b.dot(q[key][:-1], q[key][1:]).min() > 0.99
    assert not r["body_hits"] and not r["tool_hits"]
    assert all(0 <= min(pair) <= max(pair) < 2.0 for pair in r["digit_gap_mm"].values())
    assert max(r["step_peak_degrees"].values()) < 7
    for side, metrics in r["solved"].items():
        assert max(map(abs, metrics["plane"])) < 86
        assert metrics["grip_mm"][1] < 0.01 and metrics["axial_error_deg"][1] < 0.03
        assert metrics["wrist"][1] < 30
    if k in targets:
        t = targets[k]
        assert t["frame"] == r["reference_frame_30hz"] == row[-1][0][1]
        assert row[-1][0][0] == t["mark"]
        assert np.linalg.norm(np.array(t["actor_space_m"]) - r["tip_m"]) < 1e-5
        v = r["tip_velocity_mps"]
        if k.endswith("sweep"):
            assert v[0] > 4
        if k.endswith(("front", "dash")):
            assert v[2] > 0
        if k.endswith("ranged"):
            assert np.linalg.norm(t["aim_target_m"] - np.array(r["tip_m"])) > 2.99
    out[k] = {
        "sha256": sha256(path.read_bytes()).hexdigest(),
        "samples": len(q["time"]),
        "game_events": row[-1],
    }
(OUT / "receipt.json").write_text(json.dumps(out, indent=2))
print("Passed", len(out), sum(r["samples"] for r in out.values()))
