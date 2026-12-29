"""Compare the independent 817 corrections with their skin evidence."""

import json
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parents[2] / "Art/_incoming/motion817/heavy"
before = json.loads((root / "regrip.json").read_text("utf-8"))
after = json.loads((root / "clearance.json").read_text("utf-8"))
assert after.keys() == before.keys()
flags = {}
changed = []
for k, r in after.items():
    if k.endswith("_rise") or k == "chr_atk_axe_2h_roll":
        changed.append(k)
    else:
        for tag in ("before", "after"):
            for metric, value in r[tag].items():
                assert metric == "contact" or value == before[k][tag][metric], (
                    k,
                    metric,
                )
    sample = r if "contact" in r["after"] else before[k]
    if "contact" in sample["after"]:
        flags[k] = {tag: sample[tag]["contact"] for tag in ("before", "after")}
assert len(changed) == 5
summary = dict(
    tracks=dict(Counter(k.split("_")[1] for k in after)),
    changed_after_regrip=changed,
    attacks_ending_at_balance=sum(
        k.startswith("chr_atk_") and r["after"]["front_end_mm"] > 400
        for k, r in after.items()
    ),
    attacks_ending_at_balance_before=sum(
        k.startswith("chr_atk_") and r["before"]["front_end_mm"] > 370
        for k, r in after.items()
    ),
    worst_wrist_deg={
        tag: max((r[tag]["wrist_deg"], k) for k, r in after.items())
        for tag in ("before", "after")
    },
    worst_step_deg={
        tag: max((r[tag]["joint_step"][1], k) for k, r in after.items())
        for tag in ("before", "after")
    },
    minimum_floor_mm=min(r["after"]["floor_mm"] for r in after.values()),
    events=sum(len(r["after"].get("front_events_mm", [])) for r in after.values()),
    max_event_mm=max(r.get("event_displacement_mm", 0) for r in after.values()),
    max_station_error_mm=max(r["error_mm"] for r in after.values()),
    skin_samples=sum(6 if k.startswith("chr_adv") else 10 for k in flags),
    flags=flags,
)
print(json.dumps(summary, indent=2))
(root / "summary.json").write_text(
    json.dumps(summary, indent=2) + "\n", encoding="utf-8"
)
