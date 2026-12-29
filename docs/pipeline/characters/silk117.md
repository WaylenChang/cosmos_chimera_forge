# Amemori sleeve response 115–121

**Rejected for stiffness.** [114](silk114.md) was the rollback. Follow [the current handoff](../../../MEMORY.md). The user described the sleeves as hard and unlike soft fabric. On 2026-12-23 the 118–121 sweep was cancelled during 119. Preserve [117 comparisons](../../../Art/_incoming/astraArt18/fitting/rain82silk117/review.html), 118 evidence and the partial 119 capture. Versions 120–121 were planned only. Do not resume watch118.py or treat the newest folder as selected.

## Findings

The 114 control was captured again on the default dressed 276-bone rig. The order was run, mining, rescue, idle, long idle, walk, talk idle and pickup. The dense grid has 453 pose samples including wrap. The contact grid has 32 poses. Both include four sleeve faces. Count intersecting triangles separately for each panel including lining, opposite faces, the nonshared subset, pleats and equipment. See contacts.json for worsened and newly affected pose and mesh combinations. Zero in a missing class means no recorded hits in this screen. These tests do not cover concealed skin, generated binding, held items, containment, swept collisions, remount, other outfits, interruptions, or sustained playback.

| Version | Same panel | Opposing | Nonshared | Pleats |
|---|---:|---:|---:|---:|
| 114 | 144968 | 22487 | 19472 | 65444 |
| 115 | 178068 | 28265 | 25291 | 61040 |
| 116 | 189758 | 25735 | 22887 | 24915 |
| 117 | 146672 | 21278 | 18332 | 36457 |
| 118 | 132461 | 33566 | 30551 | 40380 |

- 115 resamples both faces on the current curve after the inertial turn and orients the lining at its measured thickness. The front pressure envelope moved the two sleeves toward one another. Reject despite lower stretch.
- 116 uses diagonal support from the fitted pleats and fans the bend. Reject. Lower area fell to 62% of cut on long idle and the RMS speed ratio was 0.485. The contact reduction does not justify loss of motion.
- 117 removes that fan. It releases compressed spans along the existing grid pull before applying side pressure. For non-gait actions which use this solver, the existing independent skirt step runs once before sleeve finishing. Coupled gaits keep the original skirt order. The contact envelope uses sampled pleat vertices and horizontal clearance rather than exact swept contact. The shared pull increased lower-panel area during mining and rescue. Long idle, talk idle and pickup still have worse same-panel folds. There were 38 newly affected pleat combinations, two glove combinations and one shoulder strap combination. Do not adopt.
- 118 blended the folded span toward the support-to-tip chord, further reducing local motion in long idle and talk. No single onset explains every clip. The first observed loss on rescue was in 115. The strongest broad loss appeared in 116. The comparison does not isolate any one cause.

## Why strain and hit counts failed

Mean lower-sleeve p99 fell from 2.565 in 114 to 1.928 in 117. The five previous regressions improved on that measure. Yet same-panel contacts increased, the mining lower area reached 187% of cut and rescue lost more than half its distal deformation. Lower strain, a sewn edge, world speed and a longer drop do not establish softness.

| Local RMS displacement, mm per interval | 114 | 115 | 116 | 117 | 118 |
|---|---:|---:|---:|---:|---:|
| Long idle, lower | 0.610 | 0.561 | 0.285 | 0.473 | 0.318 |
| Talk idle, lower | 0.712 | 0.689 | 0.346 | 0.592 | 0.407 |
| Rescue, distal | 5.994 | 5.514 | 4.785 | 2.769 | 3.395 |
| Walk, lower | 1.913 | 1.881 | 1.881 | 1.881 | 1.881 |
| Run, lower | 13.809 | 13.769 | 13.769 | 13.769 | 13.769 |

[Reproduce the comparison](silk114.md#compare-motion) on each archived check directory. Walk and run share a different path. Trace earlier gait guidance if those look stiff. Do not generalize the long-idle diagnosis. Test one local correction at a time, inspect continuous phase lag, reversals and recovery, then check regional strain, contact and appearance together.
