# Amemori sleeve study 126

[Open the room](http://127.0.0.1:18927/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk) or [compare against 114](../../../Art/_incoming/astraArt18/fitting/rain82silk126/review.html). This is a local candidate. [114](silk114.md) was the control for this study. See [current choices](../../../MEMORY.md). No GLB, Release or timing change.

## Scope

- Preserve the 113 material redistribution and the 114 load response. No new force, time filter, retiming or change to the cut. On idle, walk and run only, turn the lining toward the nearest local surface normal while retaining thickness. Leave the outer points, facing and seams alone.
- On long idle and talk idle only, evaluate the fitted pleats once before the free span. Sample the horizontal envelope in 32 directions at 20 mm height intervals. Apply a tapered outward correction shared across faces and lining. Smooth the pressure in material coordinates, never the cloth positions. This approximation bridges gaps between folds and does not model friction or swept collision. Its dimensions and gains are estimates.
- 122 produced contact jumps. 123 was staged only. 124 still raised same-panel pairs. 125 lowered total counts but introduced 15 new sleeve/pleat combinations across mining, rescue and pickup. Keep these gestures on 114 until their contact direction and transitions are resolved. Preserve the separate climb and forge paths.
- The local grid replay uses sampled outer points at the recorded times and excludes wrap. It is a diagnostic. Use the mounted room for visual review. Check garment coverage, full skin, binding, props, transitions, remount, alternate outfits and sustained timing separately before wider use.

## Reproduce

Run from the repository root. Use Python 3.11+, NumPy, Node and the existing dedicated room browser. Never rebuild an occupied study. The 115 directory supplies the saved 114 control and probe only.

- Run `python -B tools/acg-character/silk125.py --limited --verify` to verify 126. Replace the last flag with --serve only when port 18927 is free or --build only for an absent directory. Run node tools/acg-character/test_contact125.cjs and node tools/acg-character/test_swing114.cjs.
- Follow the [matched capture](silk114.md#compare-motion) with the new verify.cjs. Use check and checkhit for fresh captures. Use resume_silk114.py --compare with check and write softness.json. Then run audit115.py 126 and review115.py 126. Pass the 126 room directory to curve122.py, summary122.py and play_sleeves.py. The last script appends the synchronized views once to the fresh review.

## Matched 114 to 126 evidence

453 samples across eight actions including wrap. Mount, bone matrices, support loads and cuff anchors matched. Seams stayed below 0.01 mm. Mean vertical drop was unchanged. Six clips matched at the sampled outer grid. Long idle and talk idle shifted at most 10.93 and 12.80 mm. Their mean sampled bend angles changed from 30.316 to 30.081 and 30.451 to 30.151 degrees. Lower-panel residuals changed from 0.6101 to 0.6077 and 0.7118 to 0.7058 mm per interval. Distal residuals changed from 0.1104 to 0.1100 and 0.1379 to 0.1347. RMS speed ratios were 0.995 and 0.984. On talk idle panel four the largest relative tip step switched from interval 34 to 9. The two peaks were nearly tied and the maximum vector change was 0.032 mm per interval. The largest absolute change in wrap residual was 0.011 mm or less.

Four poses per action, discrete triangle pairs. No newly affected mesh-pose combinations in these checks. Counts include pre-existing defects.

| Pair | 114 | 126 | Worsened combinations |
| --- | ---: | ---: | ---: |
| Same panel including lining | 144968 | 138881 | 11 |
| Between panels | 22487 | 22283 | 19 |
| Subset excluding shared seams | 19472 | 19238 | 0 |
| Pleats | 65444 | 60463 | 13 |
| Kosode | 75775 | 75788 | 12 |

See contacts.json for individual changes, including five worse pleat combinations on long idle and eight on talk idle. Long idle and talk idle mean p99 edge ratios increased from 2.487 to 2.499 and 2.543 to 2.555 despite lower peak ratios. 821 of 1812 panel samples increased either p99 or the maximum by more than 1e-6. See regressions.json. This study does not resolve the deep folds or skirt crossings on active gestures. The action-specific switch needs interruption and settling checks.
Raised-arm control at about 12 Hz including wrap. All 62 climb idle, climb move and forge pose records and the captured pictures matched 114 exactly. Compare rain82silk125/raised114 with rain82silk126/raised126. The review test exercised both projections of all eight clips, scrubbing, pause and image decoding.
