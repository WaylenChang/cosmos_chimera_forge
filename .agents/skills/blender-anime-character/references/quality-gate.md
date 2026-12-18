# Character review

Use `Art/_incoming/current/<character-id>/`. For revision work preserve originals under `baseline`. Put only matching BLEND, GLB, LODs and dependencies under `candidate`. Keep tests in `qa`. Follow [incremental verification](human-deformation.md) and run full coverage for uncertain scope or release.

From the project root, replace the placeholder with the real ID. Use `look` only for static appearance.

```powershell
python tools/acg-character/quality_gate.py review <character-id> --prepare motion
python tools/acg-character/quality_gate.py review <character-id>
```

Between commands fill `qa/review.json` with reviewer, per-row result (pass, fail or pending) and observed differences or failure locations. Regenerate overall and technical evidence and prepare again when the build changes. A GLB-only preview cannot borrow another version's BLEND.

<a id="&#23436;&#25972;&#24490;&#29872;&#33287;&#36880;&#23652;&#27298;&#26597;"></a>
## Playback and layers

- **reference and overall**. Compare approved views with front, oblique, profile and back exports and matched before views. Inspect proportions, cuts, palette and face, neck and limb lighting under [production shading](head-and-expressions.md).
- **worst**. Show revealing close-ups and surrounding regions. Include expression and customization extremes, garment seams and loading. Fail material regressions or unresolved visual defects.
- **technical**. Reopen delivered formats. Check dependencies, deformation, [clothing weights](body-and-wardrobe.md), contacts, exceptions and requested combinations. Record Unity separately.
- **playback**. Attach [full-speed media and log](motion-preview.md). Apply [visual review](motion-art.md) to idle, walk, run, jump, crouch, roll with recovery and requested actions. Record clip, time and observations. Set `watched_1x` only after watching the actual export.
- For ordinary clothing and non-held accessories check material lag, sliding, settling and fixed anchors. At normal play scale document minor hidden or momentary overlap with screenshot and time, then move on. Fail visible breakthrough, flicker, damaged silhouette, detachment or obstructed movement. Apply the separate [body overlap policy](human-deformation.md#body-overlap) and held-object rules.

## Motion checks

Select motion for animation, transitions and equipment. Follow [held-object checks](motion-source-coverage.md#held-objects-and-transitions) and [human operation and loads](human-tool-motion.md). Save actual trajectories, actuator assumptions, failures and new regressions in the same-version technical report. Record observations for each finger, wrist, forearm and object. Use the existing `motion_checks` schema in `tools/acg-character/compact_review.py`.

| Fields | Required evidence |
|---|---|
| held, loadouts | Boolean and coverage reference for each version, clip and loadout. Explain empty-hand scope and leave held-only counts null. |
| wrist_reference, switches | Both wrist baselines, measured curves, switch matrix and replay parameters. |
| mesh | Use evaluated only after testing actual deformed surfaces. |
| body_crossings, wrist_violations, finger_faults | Count self-crossing, overrotation or distortion, and skeletal or skinned digit faults separately. |
| held_body_crossings, grip_faults, equipment_faults | Count prohibited intersections, wrong holds or configurations and equipment clashes. |
| finger_exceptions, exception_evidence | Count only individually reviewed minute grip overlaps. Link each exception when nonzero. |

Keep raw body counts intact. The existing compact checker flags any positive body count for repair. Record the user-permitted minor overlaps separately with their evidence and the candidate decision. Never rewrite counts or mark formal acceptance to bypass the checker.

Use null for unknowns. Zero requires measurement. A known violation fails technical review even during an incomplete scan. Counts cannot replace visual or geometric evidence. Keep pending work editable.

## Repair and release

Retain defect IDs. Use `pre-repair --begin` and `record-round` only for repairs. Map each failed row to its defect ID and original finding in `repair_defects`. Change method or gather evidence before a third attempt. After three rounds without improvement stop that approach and document new evidence before reopening. Use legacy v8 cards only with `check`.

Set `coverage=full` only after full review and append `--release` to the review command. Nonzero exit means unresolved work. Separate user-authorized adoption from quality status. Record sources, backup and restore index. Verify sizes, SHA-256 and entry points before updating the adoption index. Inventory regenerable data before cleanup. Preserve licenses, motion sources, recovery versions and verification dependencies. Never cross junctions or delete cloud backups. Verify hashes after lossless compression.
