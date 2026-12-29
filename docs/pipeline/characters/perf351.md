# Amemori 351 waist solver

Based on [350](perf349.md). The red and outer skirt carrier calculations
and their visible partners still integrate independently. The first
calculation supplies the current matrices for identical skin weights on
the same mesh during this invocation only. The new Wasm kernel performs
one ordered link pass at a time and hands all free points back to the
original contact solver. Position, velocity and relative slip remain
separate on both layers. All six alternating passes and the current
moving support updates remain in place. Other garments using solveFabric
retain their original path.

Build via python -B tools/acg-character/perf351.py and serve with --serve
on 19161. Run node tools/acg-character/test351.cjs. The synthetic test uses
a moving pair of bones, two closed skirts, an apron, a deterministic
contact callback, resets and regular updates. It checks precise positions,
velocities, slip displacement and output vertices against Release 326.
Across 120 updates there were 19,620 passes, 360 matrix table preparations
and 240 reuses. Warm totals for the last 90 updates went from 407 to 355 ms
on one run and 450 to 704 ms on another. The reset-heavy first 30 updates
took 402 versus 525 ms on the latter run. Timing was variable on the shared
host. Do not infer a speedup from the synthetic test.

measure351.py uses native, independent and live checks, including nonzero
waist preparations and reuses and a multiple of six passes in each live
step. See perf351/status1798165648587012500.log. perf_features.py records
the required diagnostics for each generation.

## 350 native evidence and 351 live results

350 match1798165611643530900 failed strict native comparison on run step 4.
The control alpha at (266,202) was 191 and the trial alpha was 255. The
same step and pixel differed in the opposite direction on 338, both with
RGB (63,43,64). The 350 reference and trial state records were equal.
Preserve the discrepancy. The first queued 351 worker exited before opening
a browser tab. The 351 retry began after both prior workers and children
exited. It is recorded in status1798165751864080500.log.

351 matched all 24 same-document native pairs. The live diagnostic in
live1798165893086240600 delivered 41 renders and current steps at 2.019 Hz
with 18.937 seconds of debt growth. The solver reported 8,856 waist passes,
3,649 prepared mesh tables and 3,444 table reuses. All 82 sleeve jobs and
1,845 panel jobs completed without fallback. Waist integration averaged
57.18 ms, thigh preparation 24.72 ms, material frames 95.47 ms, early
skinning 13.58 ms, skirt finish 119.65 ms and attachments 29.94 ms.

control352.py runs five independent selections of run steps 0–4 in one
untouched 326 document. It records draw attributes and the WebGL pixel
before the PNG copy. Its log is perf351/status1798165807326996800.log.
See [353 and 354](perf353.md) for the next independent studies.

The original-player diagnostic in release-326/match1798165983118004500
matched all five repetitions, including recorded draw inputs. The step 4
WebGL and PNG pixel was (63,43,64,255) in all five. The independent run
did not reproduce the intermittent difference. Do not waive the native gate.
