# Amemori 424 · Elbow and free hem

[Run](http://127.0.0.1:19236/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run) · [Walk](http://127.0.0.1:19236/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk) · [Matched views](../../../Art/_incoming/astraArt18/fitting/cloth424/compare424.html) · [423 recovery](cloth423.md#completed-review-of-c4bfafe9) · [414](perf414.md)

Local study d303a1a4e9cac7dfa39680c2f8caa333bf4f533213fec725c191b8873654a129. The unchanged 423 sibling matched the served c4bfafe9 player and the 5867ebc7 Amemori GLB before the new kernel. The original 326 Release and player saves remain unchanged. No new GLB, motion edits or exported assets.

## Mechanism

The 423 attachment pulled several successive rows toward one shoulder point and then reconstructed the sleeve around a common axis. The [new kernel](../../../tools/acg-character/drape424.h) continues the displacement of the last stitch below the seam. The crown follows a signed torque from the current integrated load. It turns gradually into the elbow plane as the two arm segments close. The free midline follows the integrated sheet and rolls over the elbow before hanging. A conservative bounding box around each tapered arm avoids distant narrow-phase tests. The second box checks the corrected point. The cut, shoulder sampling, contact passes, lining and final pins are retained. Pleats carry additional tangential displacement under partial load. No motion names, cached poses, skipped frames or time scaling enter the solver.

## Matched 1× pose history

[414](../../../Art/_incoming/astraArt18/fitting/perf414/match1798247297357928800) · [423](../../../Art/_incoming/astraArt18/fitting/cloth423/match1798224661162761200) · [424](../../../Art/_incoming/astraArt18/fitting/cloth424/match1798248333028761600) · [Seams](../../../Art/_incoming/astraArt18/fitting/cloth424/match1798248333028761600/seams423.json)

All 70 observations match on clip, original outfit, step, clock, phase and bone hash. The 424 capture took 15.09 seconds for 68 advances and two entries. It includes wrap at walk 33 and run 23. Each of the 66 linked images is a separate mounted render. The comparison shows 11 selected steps per motion and version. The table uses medians over the whole trace including wrap. Distance measures the two outermost tips in 3D. Deformation removes rigid motion per wall. Hem displacement is relative to the moving waist in the hip frame.

| Metric | 423 | 424 | 414 |
|---|---:|---:|---:|
| Run tip distance mm | 550.6 | 627.3 | 655.9 |
| Run tip drop mm | 375.7 | 328.7 | 309.9 |
| Run tip deformation mm/step | 5.56 | 6.65 | 10.05 |
| Run hem motion mm/step | 13.72 | 16.05 | 21.89 |
| Walk tip distance mm | 372.3 | 261.1 | 170.1 |
| Walk tip drop mm | 302.4 | 311.1 | 300.2 |
| Walk tip deformation mm/step | 1.07 | 1.54 | 1.70 |
| Walk tip bend degrees | 9.73 | 17.94 | 26.67 |
| Walk hem motion mm/step | 7.06 | 8.73 | 14.50 |
| Walk skirt bend degrees | 4.59 | 5.69 | 5.12 |

Neither lip turned upward in the two 35-pose traces. The maximum sampled shoulder gap stayed below 0.00008 mm. The front run shows more separation at step 5. The tips still narrow into sharp folds at entry and the walking skirt travels less than 414. The original orbit changes the view between steps. Matched views do not certify continuous clearance or static-camera visual parity.

## Rejected attempts

The archived trials under cloth424/trials include 82c6e14a with closer running tips and walk contact, f63e9499 with eight upward lip samples, 95d10e0a with an abrupt turn near walk 19 and accumulated playback debt, c67ca9a2 with insufficient throughput, ff819015 with 615 sleeve-arm hits and 86dbd8c7 with higher tension and contact. The 30.029 FPS run and 29.937 FPS walk belong to ff819015. Only timing records matching d303a1a4 apply to the restored candidate.

## Reproduction

From tools/acg-character use python -B stage424.py for live verification or --serve if port 19236 is free. For a fresh sibling use --rebuild followed by --stage with 423 verified. Run node test424.cjs and python -B compare424.py --build match1798248333028761600. Run python -B perf424.py --watch for a new five-action audit only when the existing CDP session on 19383 is free. Keep the jobs serial. The original 423 alarm remains as evidence. python -B recover423.py verifies those five recordings offline.

## Final candidate evidence

[Live review status](../../../Art/_incoming/astraArt18/fitting/review424_1798248622926872700/status.html) · [Matched contact audit](../../../Art/_incoming/astraArt18/fitting/cloth424/control416_1798248463803952200/summary424.json) · [Run changes](../../../Art/_incoming/astraArt18/fitting/cloth424/control416_1798248463803952200/vs423-120.json) · [Walk changes](../../../Art/_incoming/astraArt18/fitting/cloth424/control416_1798248463803952200/vs423-137.json)

The 56.6 s geometry pass scored every scheduled pose through the exact end of each clip. The fixed-clock trace above separately covers wrap. Both use the full original outfit. Direction flags measure the two-wall surface and do not establish visible penetration.

| Motion | Poses | Sleeve-arm hits 423 → 424 | Skirt-thigh hits | Max longitudinal error mm 423 → 424 | Max transverse excess mm 423 → 424 | Wall flags 423 → 424 |
|---|---:|---:|---:|---:|---:|---:|
| Run | 24 | 324 → 202 | 0 | 260.5 → 133.2 | 214.2 → 294.2 | 30,221 → 27,664 |
| Walk | 34 | 0 → 0 | 0 | 92.3 → 55.4 | 74.8 → 48.2 | 16,041 → 17,307 |

The worst run paths coincide at step 2 on wall 1. The transverse figure sums the edges of a single row against its original cut. The turn around the compressed elbow stretches that row. The extra tension trial increased contact and was rejected. Keep the defect open. There were 110 added and 151 removed unique recorded contact keys, with 22 new step, wall and limb combinations across steps 1, 2, 11–14 and 18–23. Step 12 gained 11 keys each for the left upper and lower arm on wall 3. Wall flags increased on 30 run and 65 walk wall/pose pairs. The largest increases were 326 at run step 3 on wall 2 and 200 at walk steps 0 and 20 on wall 0. No new walk contact keys.

| Live interval | Draws = steps | FPS = Hz | Median / p95 / worst ms | Debt start / end ms |
|---|---:|---:|---:|---:|
| [Walk](../../../Art/_incoming/astraArt18/fitting/cloth424/live1798248520368228500/timing415.json) | 601 | 30.034 | 32.80 / 39.74 / 74.46 | 21.31 / 0.71 |
| [Run](../../../Art/_incoming/astraArt18/fitting/cloth424/live1798248574480865800/timing415.json) | 601 | 30.028 | 32.81 / 39.68 / 55.49 | 20.13 / 0.48 |

Each of the two gait intervals at 1× exceeds 20 s after warm-up at 1160 × 820, DPR 1, 431 draws per frame and 767,308 triangles. All three garment workers finished each current tick without errors. Warm-up debt reached 1.95 s on walk and 1.12 s on run. Measured viewer frames include jitter. Display scanout, extended pacing, interactive pause, seek, playback rate, hidden-tab recovery, full catalog, Unity and adoption remain unverified. The [five-action job](../../../Art/_incoming/astraArt18/fitting/review424_1798248622926872700/progress.json) completed with 149 poses and a remount. Climb, get-up and axe dash recorded 61/40, 0/56 and 0/60 arm/thigh hits respectively. Their live intervals passed at 30.039, 30.024 and 30.033 Hz. The [later dash control](../../../Art/_incoming/astraArt18/fitting/cloth424/live1798250734952727500/timing415.json) failed at 29.898 Hz. Preserve both outcomes.
