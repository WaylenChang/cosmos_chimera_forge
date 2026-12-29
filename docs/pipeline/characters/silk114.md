# Amemori sleeves | Historical control 114

[Room 114](http://127.0.0.1:18915/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run) and [matched review](../../../Art/_incoming/astraArt18/fitting/rain82silk114/review.html). The user restored 114 on 2026-12-23 because the later sleeves looked rigid. For current action choices see [the handoff](../../../MEMORY.md). [Rejected trials and evidence](silk117.md) remain available. Retain [105](playback105.md) as the fixed-step control and 63c as the separate Release.

- 110 and 111 derived the hammer bow from slack. Both increased same-panel contacts. 110 also raised peak stretch to 3.462. Rejected.
- [112](../../../Art/_incoming/astraArt18/fitting/rain82silk112/review.html) keeps the fan and moves intermediate stations along its deformed arc. Across 200 forge panel samples, mean p99 fell from 1.830 to 1.722, same-panel pairs from 10,386 to 9,910. Opposing pairs rose from 7,189 to 7,199 and nonshared pairs from 6,846 to 6,881. No new affected combinations. The climb paths are unchanged.
- [113](../../../Art/_incoming/astraArt18/fitting/rain82silk113/review.html) extends horizontal redistribution below row 10 to the remaining actions. 157 clip averages improved, two unchanged, but same-panel and skirt contacts rose. The hem still flares during pickup.
- 114 also turns the free span toward the existing simulated grid pull without adding gravity again. Both faces and the lining rotate about a common moving pivot per column with one pivot across the facing. The response is an estimated bend, with uncalibrated coefficients. It leaves climbing and forging on 112. Run, mining and rescue have 25, 37 and 55 matched poses including wrap. Bone matrices, loads, seam and supported cuff checks passed. Mean drop increased by 22, 58 and 50 mm. World RMS speed ratios were 0.975, 0.978 and 1.011. See trial/metrics.json for regional areas, strain and motion.
- Same-panel pairs rose in all three actions. Mining added seven sleeve/pleat combinations. Rescue added two and one opposing combination. See trial/contacts.json for per-pose changes including nonshared pairs. Inspect inward folds and pleat clearance before adoption. The four-phase action screen samples the outer lower grid, rows 11–40 and columns 14–56. It is separate from the full-panel dense measurements and three-action contact tests. Neither covers swept collision, hidden body, held props, generated binding, interruptions, alternate outfits or sustained live performance.

## Restore 114

Run from the repository root with Python 3.11+, NumPy and Node. The source is `Art/_incoming/astraArt18/fitting/rain82silk114`. Preserve the player, three GLBs, stage, shared assets, `rain82silk115/base` and receipts. The 115 folder contains the **114** eight-action control. Resolve identity from served bytes.

1. Run `python -B tools/acg-character/resume_silk114.py` and `node tools/acg-character/test_swing114.cjs`. If a hash differs, recover the matching archive. Never repin a changed file.
2. Only if port 18915 is free and the server is down, run `python -B tools/acg-character/silk110.py --swing --serve`. Omitting the serve flag can rebuild the archive. Keep 63c, cloud adoption and exports separate.
3. Add `--live` to the resume command for HTTP hashes or `--mount` with ROOM_CDP_PORT set to the existing dedicated Chrome session. The latter also verifies the dressed 276-bone rig, 159 clips, four panels, bend overlay, walk and complete outfit.
4. Preserve the [114 swing](../../../tools/acg-character/swing114.js) and [113 material mapping](../../../tools/acg-character/freeHem113.js). Apply gravity and support inertia once. Keep climb and forge paths separate.

## Compare motion

Capture in a new sibling room with the 115 probe and its eight-action order. Use the candidate server and player hash, a fresh OUT, DENSE=1 and no CONTACT or control override. Use a separate contact run with CONTACT=1 and no DENSE. Preserve the historical capture scripts as evidence.

Run `python -B tools/acg-character/resume_silk114.py --compare Art/_incoming/astraArt18/fitting/rain82silk117/check` to reproduce a rejected case. Substitute the candidate capture directory. Add `--output` with a new JSON path for per-panel and wrap results. Run `python -B tools/acg-character/test_resume_silk114.py` after changing this check.

The script matches poses, bones, loads, panel identity and mount. It removes the best translation and proper rotation independently per face at adjacent poses. It reports RMS residual in mm per sampled interval for rows 10–40, columns 16–56 and separately 44–56 on the sampled grid. The two wrap frames are excluded from the main mean. Compare the boundary separately. This diagnostic cannot distinguish flutter, impact and natural bending by itself. Follow the [softness review](../../../.agents/skills/gravity-drape-review/SKILL.md#softness-in-motion).

## Broad screen

Mean lower-panel p99 fell from 2.664 to 2.565. 152 clip means improved and two were unchanged. chr_idle, chr_idle_long, chr_interact_pickup, chr_talk_idle and chr_walk worsened. Across 2,544 panel poses, 92 p99 ratios and 90 maxima increased. Worst edge remained 7.795. Keep 113 as historical evidence for these poses. Inspect the interaction with gait guidance and verify the real pleat surface before revising the swing.
