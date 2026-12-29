"""Measure compiled 809 heavy source identity, event velocity and loop continuity."""

from motion809_heavy import np, h, json, OUT


def main():
    rows = {r["clip"]: r for r in json.loads((OUT / "trial.json").read_bytes())}
    audit = json.loads((OUT / "audit.json").read_bytes())
    assert len(rows) == len(audit) == 128
    slices = {}
    count = 0
    events = []
    guards = []
    for k, r in rows.items():
        assert h.m.digest(OUT / r["file"]) == r["source"]
        q = dict(np.load(OUT / r["file"]))
        assert np.allclose(q["time"], np.arange(4 * r["frames"] + 1) / 120)
        count += len(q["time"])
        assert all(np.isfinite(v).all() for v in q.values())
        if k.endswith("_whirlwind"):
            start, loop, end = [
                dict(np.load(OUT / rows[k + "_" + a]["file"]))
                for a in ("start", "loop", "finish")
            ]
            peak = {}
            for key, v in q.items():
                if key == "time":
                    continue
                whole = np.concatenate(
                    (start[key][:-1], loop[key][:-1], loop[key][:-1], end[key])
                )
                delta = abs(v - whole)
                if key[0].isupper():
                    delta = np.minimum(
                        np.linalg.norm(v - whole, axis=1),
                        np.linalg.norm(v + whole, axis=1),
                    )
                peak[key] = float(delta.max())
            slices[k] = max(peak.values())
        obs = audit[k]["observed"]
        if k.startswith("chr_atk_") and "_whirlwind_" not in k:
            events.extend(obs)
            assert all(o["peak_relative"] == -1 for o in obs)
        elif k.startswith("chr_def"):
            guards.append(obs[0]["chest_delta"])
    ranges = {
        key: [min(o[key] for o in events), max(o[key] for o in events)]
        for key in (
            "elbow",
            "axis",
            "forward_angle",
            "offset_x",
            "reach_z",
            "arrival",
            "after",
        )
    }
    summary = dict(
        clips=len(rows),
        samples=count,
        complete_events_including_alias_and_inferred=len(events),
        ranges=ranges,
        floor_min_mm=min(r["low_mm"] for r in audit.values()),
        max_wrist_offset_mm=max(r["grip_mm"] for r in audit.values()),
        max_joint_step_deg=max(r["largest_angle"][1] for r in audit.values()),
        guard_count=len(guards),
        guard_range=[np.min(guards, axis=0).tolist(), np.max(guards, axis=0).tolist()],
        stitch_errors=slices,
    )
    print(summary)
    h.write(OUT / "verified.json", summary)
    assert max(slices.values()) < 1e-5


if __name__ == "__main__":
    main()
