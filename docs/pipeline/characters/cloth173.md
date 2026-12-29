# Amemori cloth 173

[Local player](http://127.0.0.1:18974/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run) · [Matched renders](../../../Art/_incoming/astraArt18/fitting/rain82cloth173/review.html) · [Regressions](../../../Art/_incoming/astraArt18/fitting/rain82cloth173/faces/comparison.json) · [172](cloth172.md)

Local candidate only. Keep 155, the older studies and release pointers. Build cloth173.py on the pinned 172 player. Use --serve on free port 18974 and reuse CDP 19383.

wall173.js projects signed lining area and thickness along the actual face normal. Rotate displacement directions on the sphere of the original gauge plus loft. Limit excursions from the local centred normal, keep sewn rows fixed and revisit faces when their incident vertices change. Upper arm support still follows this solve. There is no clip selector.

Run stress164.py faces 173 --walls on a fresh output and archive the player in that folder before audit164.py faces 173. The 172 control uses the same instrumentation. Generate surface166.py surface 173 and probe172.capture(room), then normal171.measure(room) and review173.py. For this study the first screenshot runner exited before writing results. A repeat in the same browser succeeded. The result was copied from repeat after checking both original receipts. The separate 173 wall run predates the new triangle instrumentation.

Across 78 steps in three clips, all 312 outer panel strain records and lower garment measurements agreed between the two faces runs. Neither showed arm hits. The largest actual mesh area deviation was 22.08% at running step 21. The old alternate diagonal gave 31.21%. Compare only the same estimator. Frame costs exclude drawing and do not meet 30 Hz.

Out of 1397760 face samples, opposing normals fell from 21196 to 4915 without a per-panel increase. Reversed projections fell from 6854 to 5264 with 8 panel increases. Thin projections including reversed fell from 17865 to 16818 with 58 panel increases. The largest increase was 44 faces on running step 21 panel 0. Running and pickup still have angular folds. These directional measurements do not establish self-contact clearance.

check173.cjs agrees with the independent Python implementation on the same ten captured poses. For both versions the separate capture and continuous runs differ on panels 0 and 1 at running steps 21 and 22. Preserve faces/capture_drift.json in each room. The initial matched comparison and the instrumented comparison each agreed within the pair, but repeatability across runs is unresolved. Diagnose divergence before relying on absolute comparisons of different runs. The ten captures do not establish full playback parity. All-motion coverage, interruption, skirt contact, performance and adoption remain open.
