# Amemori 426 · Sleeve length, area and opening

[Run](http://127.0.0.1:19238/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run) · [Walk](http://127.0.0.1:19238/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk) · [Matched views](../../../Art/_incoming/astraArt18/fitting/cloth426/compare426.html) · [425 control](cloth425.md)

This is a separate local study. Release 326 remains selected. The original model starts with 5867ebc7 and the source player with b2f868e1. The room uses the original outfit, 1× clock, 30 Hz simulation, 425 arm support, gravity and inertial corner. No gait or elbow-angle target selects a sleeve direction. No changes to keys, pack, skirt solver, sampling density or playback history.

## Measurements

Opening is the 3D distance between opposing shell panels on each arm at row 32, column 56, in millimetres. The sewn edge is row 40. Rows 28–36 across columns 40–56 are a second check. Both use 35 consecutive observations per gait through wrap. Drop is the vertical crown-to-hem distance at the outer column. A change in drop alone cannot establish a change in fabric length.

The geometry pass advances from entry to the exact end, separately from the wrap sequence. Each panel contributes its largest absolute longitudinal path error per pose, measured along the skinned grid against the cut. Area is the absolute percent deviation of each panel's triangle area summed across 4,480 shell triangles including the binding. This can hide local compression and folds. The signed grid estimate in strain[2] uses a different estimator. Wall flags sum opposing and reversed triangles. Hits are contact test records, not distinct visible flaws.

## Rejected intermediate

[First full run](../../../Art/_incoming/astraArt18/fitting/review426_1798252052811404500/status.html) · [Gait](../../../Art/_incoming/astraArt18/fitting/review426_1798252052811404500/compare-first.html)

The 92d13fb3 player repeated the corrections inside the three final contact passes. Median opening moved from 37.4 to 41.8 mm running and from 97.1 to 67.8 mm walking. Mean absolute shell area errors improved across five actions. However, the running mean of the per-wall maximum length error rose from 44.5 to 57.3 mm, particularly wall 1 at the terminal sample. New arm combinations appeared on the left upper arm at run step 3 and the right forearm at get-up step 27. During climbing the terminal band turned upward on wall 2 at steps 4–10 and wall 0 at 24–26, peaking at 15.75 mm. The initial alternatives are archived under cloth426/trials.
## Intermediate with protected contacts

The [aa17548d pass](../../../Art/_incoming/astraArt18/fitting/review426_1798252500098832700/status.html) kept the 425 solution near the arm and eliminated the new climbing reversals. However, measuring all 57 paths showed that mean length error increased on three actions. Projecting the path residual before closing the seam in 6b94b4ac also left the walk opening stretched. Both are superseded.

## Final kernel

[Source](../../../tools/acg-character/drape426.h) · [Fixed views](../../../Art/_incoming/astraArt18/fitting/cloth426/fixed426.html) · [Five-action audit](../../../Art/_incoming/astraArt18/fitting/review426_1798253134596465800/status.html) · [Per-pose changes](../../../Art/_incoming/astraArt18/fitting/review426_1798253134596465800/material426.json)

The ad55fc88 player first completes 425's drape and arm contact passes. One subsequent correction uses the two panels' own cut spacing, transverse distance perpendicular to each yarn, measured longitudinal strain on both walls and available path length below the last shoulder pin. Local displacement is bounded relative to the free solution and fades to zero near the supporting arm. The final seam, contact, pins and actual lining calculation still run. The same three WASM embeddings are replaced together. The 424 flexion steering functions remain unused.

Both panels rejoin before the length projection. Two passes distribute the measured remaining error along the mobile yarn using differences in incident tangents. The terminal movement uses a shared degree of freedom and neighbouring columns smooth the correction. The last capsule and pin pass remains active.

[All paths](../../../Art/_incoming/astraArt18/fitting/cloth426/match1798253099641204100/yarns426.json) were measured in separate paired fixed-clock replays of 425 and 426, including wrap. Each replay sampled 170 poses, four panels and 57 paths per panel. Each of the 38,760 paths sums all 40 edge lengths in the final skinned surface. The comparison uses absolute differences from the equivalent path on the source cut. Control and trial took 22.72 and 22.39 seconds with matched bones, phases, clock and sampled loads. The mouth includes columns 40 through 56.

| Mean absolute length error, mm | All paths 425 | All paths 426 | Mouth 425 | Mouth 426 |
|---|---:|---:|---:|---:|
| Run | 14.47 | 10.18 | 20.38 | 12.17 |
| Walk | 7.85 | 6.33 | 2.92 | 0.19 |
| Climb | 17.90 | 11.96 | 32.92 | 18.75 |
| Get up | 17.65 | 15.76 | 6.77 | 2.93 |
| Axe dash | 9.11 | 6.13 | 10.31 | 5.25 |

Mean absolute error across the 38,760 paths fell from 13.47 to 10.13 mm. The largest residual in the wrap test is get-up step 33 on wall 3 at column 56, 368.78 to 362.65 mm, after the clip restarts at step 30. In the dressed capture this region is partly concealed by the torso and leg. Walk step 5 wall 3 column 2, climb step 20 wall 0 column 4 and axe dash step 8 wall 0 column 1 remain at 72.11, 123.10 and 60.11 mm. The run peak at step 1 wall 0 column 34 fell from 160.17 to 131.66 mm. Do not infer pointwise conservation from the means.

### Gait response

[Matched gait](../../../Art/_incoming/astraArt18/fitting/cloth426/match1798253136314339600/gait426.json) covers the walk wrap at 33 and run wrap at 23. The sampled sewn edge stayed closed within 0.001 mm. Run opening at the 5th percentile increased from 18.9 to 29.1 mm. The walk opening still exceeds the original cut at rest. The two motions retain different silhouettes.

| Median in mm | Run 425 | Run 426 | Walk 425 | Walk 426 |
|---|---:|---:|---:|---:|
| Lower opening | 37.4 | 41.2 | 97.1 | 79.0 |
| Lower band | 39.1 | 42.3 | 89.8 | 74.3 |
| Drop | 363.7 | 350.2 | 339.6 | 341.9 |
| Nonrigid tip change per step | 6.25 | 7.33 | 1.70 | 2.26 |

### Geometry and contact

The separate 149-pose pass took 52.9 + 32.8 + 54.8 = 140.5 seconds. Mean absolute shell area error across 596 panel samples dropped from 8.97% to 8.25%. Sleeve-arm contact identities matched 425 at all five actions, with no added or removed triangle records. Run still has 175 contacts. The 40 climb, 56 get-up and 60 axe dash skirt-thigh records persist. No full-body self-contact or prop clearance claim.

| Clip | Poses | Area error 425 → 426 | Peak path error mm 425 → 426 | Wall flags 425 → 426 |
|---|---:|---:|---:|---:|
| Run | 24 | 10.16% → 8.73% | 160.17 → 131.66 | 18,253 → 18,331 |
| Walk | 34 | 12.06% → 11.17% | 72.11 → 72.11 | 13,685 → 13,404 |
| Climb | 32 | 5.92% → 6.20% | 123.10 → 123.10 | 26,146 → 26,517 |
| Get up | 31 | 8.42% → 8.27% | 240.74 → 240.74 | 26,310 → 27,065 |
| Axe dash | 28 | 8.30% → 6.59% | 60.11 → 60.11 | 16,068 → 16,200 |

The largest new local area penalty was 4.07 percentage points at climb step 24 on wall 1. Walk and get-up peak absolute area errors grew to 16.85% and 18.78%. At get-up step 30 wall 0, the maximum longitudinal error increased by 12.15 mm. Other local increases are listed in the per-pose report. Width is also imperfect, including 362.8 mm transverse excess during run. Near the arm the existing support takes priority.

The full dressed wrap audit took 15.24 + 19.28 seconds for 165 advances and five entries. Bone hashes, clocks, phases, sampled loads, panel identities and draw counts matched in all 170 observations. No upward terminal band across the five clips, including both raised arms at climb steps 4–10 and 24–26. The maximum shoulder seam gap was under 0.00008 mm. All 14 wardrobe redraw counts matched 425 after pack and clothing toggles. The front and profile views still show tight folds around the elbow in early run. Some walking flare remains. Contact and direction flags are separate from visual acceptance.

## 1× playback

[First run](../../../Art/_incoming/astraArt18/fitting/review426_1798253134596465800/progress.json) · [Three repeats](../../../Art/_incoming/astraArt18/fitting/review426_1798253134596465800/repeat426.json) · [Paired dash](../../../Art/_incoming/astraArt18/fitting/review426_1798253134596465800/paired426.json)

Each measurement uses a fresh tab in the same existing Chrome session, the dressed 1160 × 820 room at DPR 1 and at least 20 seconds of wall time. One current physical tick per render, no skipped ticks, no worker errors. The checker requires current time at the start and end, no accumulating debt and at least 30 FPS at 1×. A high count while draining old debt fails. All passing intervals include 601 advances. These are viewer renders, not monitor scanout.

| Clip | FPS and Hz | P95 ms | Worst ms | Debt in → out ms | Result |
|---|---:|---:|---:|---:|---|
| [walk](../../../Art/_incoming/astraArt18/fitting/cloth426/live1798253328251030900/timing415.json) | 32.232 | 35.12 | 45.98 | 7027.2 → 5537.3 | Fail |
| [run](../../../Art/_incoming/astraArt18/fitting/cloth426/live1798253404488510300/timing415.json) | 26.197 | 64.26 | 416.55 | 24.8 → 2552.1 | Fail |
| [climb_move](../../../Art/_incoming/astraArt18/fitting/cloth426/live1798253456070944200/timing415.json) | 30.037 | 43.09 | 68.23 | 24.8 → 3.9 | Pass |
| [getup](../../../Art/_incoming/astraArt18/fitting/cloth426/live1798253498523181500/timing415.json) | 30.049 | 40.62 | 70.20 | 31.7 → 0.9 | Pass |
| [atk_axe_1h_dash](../../../Art/_incoming/astraArt18/fitting/cloth426/live1798253544224334200/timing415.json) | 29.384 | 43.36 | 472.75 | 24.0 → 425.7 | Fail |
| [run](../../../Art/_incoming/astraArt18/fitting/cloth426/live1798253644519833200/timing415.json) | 30.043 | 42.74 | 85.94 | 22.7 → 5.9 | Pass |
| [walk](../../../Art/_incoming/astraArt18/fitting/cloth426/live1798253696857561100/timing415.json) | 30.033 | 44.01 | 85.27 | 24.9 → 4.8 | Pass |
| [atk_axe_1h_dash](../../../Art/_incoming/astraArt18/fitting/cloth426/live1798253740537386800/timing415.json) | 27.722 | 48.05 | 434.53 | 29.1 → 1548.1 | Fail |
| [atk_axe_1h_dash](../../../Art/_incoming/astraArt18/fitting/cloth426/live1798253840204325900/timing415.json) | 30.015 | 43.06 | 65.66 | 18.9 → 6.5 | Pass |

The first walk interval began with 7.03 seconds of debt. Run and dash initially had interruptions over 400 ms. Run and walk passed on repeat. The first dash repeat also failed. The paired dash measured 425 first at 30.027 and 426 second at 30.015. Each action has one successful interval. The cause of the stalls is unresolved. Consistently sustained performance across multiple runs is unproven. No transitions, full catalog, long sessions, Unity export or Release adoption tested.

## Reproduction

From tools/acg-character, use python -B stage426.py for a live check or --serve to restart on a free 19238. On a fresh installation use --rebuild with 425 running, then --stage. Run node test426.cjs for the shared solver invariants. Use python -B perf426.py --watch in the existing, idle 19383 browser. Run python -B yarns426.py for the separate all-path comparison. Run python -B material426.py with the resulting job folder name and python -B views426.py for a separate fixed-angle capture. The fixed views use the live painted renderer and a hips-relative orthographic camera. The framing prioritizes the sleeves.
