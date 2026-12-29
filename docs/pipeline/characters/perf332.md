# Amemori 332 live study

[Selected 326](release326.md) · [330 live results](perf330.md) · [332 room](http://127.0.0.1:19142/)

## Current-frame work

- 331 moves both inner lining passes, material-frame reconstruction, oriented
  triangle checks and longitudinal strain repair into a single synchronous
  binary64 call. The original index order determines adjacency. The current
  wall normals, intermediate frame and final lining return to the JS contact
  steps. All three kernels use disjoint arrays within one Wasm instance.
- 332 adds the complete ordered active set after strip preconditioning,
  including the 12 force passes and up to eight alternating seam passes.
  The solver keeps the 326 convergence test. A partial ring falls back to JS.
- No changes to triangle count, fit, textures, contact pairs, pose history,
  playback clock, precision or temporal sampling. The compiler disables
  contraction. None of the derivatives replace the selected Release.

Run python -B tools/acg-character/perf331.py and perf332.py from the repository
root using the same paths and Zig installation as 330. Use --serve on a free
19142 for 332. The original player and shared viewer stay intact.

The seeded tests test331.cjs and test332.cjs run with Node. They compared
216 two-pass lining solves, including frame and triangle axes, and 40 fabric
solves, including seam offsets in both traversal orders at four tensions.
All coordinates matched with zero fallbacks. The synthetic panel tests took
13.9–14.1 ms in JS and 3.9–4.4 ms in Wasm. The combined strip and fabric
tests took 15.8–23.7 ms and 3.6–3.8 ms respectively. These are isolated tests.

## Verification and recovery

The supervised measure332.py uses the existing dedicated Chrome CDP session
on 19383 and both rooms. AMEMORI_AFTER may name a running measure330.py worker
to reserve the browser after its exit. Check status1798161633310116400.log
in Art/_incoming/astraArt18/fitting/perf332 for the initial run. Inspect the
supervisor, worker and Node child before recovery. The independent supervisor
logs a heartbeat every 30 seconds and alerts on failure or overrun.

The paired diagnostic uses the actual renderer canvas dimensions for every
sample. It switches functions in the same document after mount, remounts
each motion, clears between captures, and checks control and candidate paths.
The native delta receipt records the clip, step, x/y and signed RGBA changes.
A separate untouched player replay compares 24 snapshots with 326 and
retains scaled cross-document differences. The continuous measurement uses
the same order, warmup and load as 330. Use audit332.py with the four live
receipt directories in chronological order. The script fails on short runs,
draw load or fixed tick drift, unexpected worker activity, fallbacks, debt
growth or insufficient rate. The older room 105 tension method has no
caller in 326. The current release records a matrix batch, body job,
parallel job and 47 fields per step. Preserve the historical gate for 105.

## Offline sleeve experiments

333 translates the paired wall search and exact guard intersections with
the original JS trigonometry. test333.cjs matched 36 synthetic solves and
both seams. 334 keeps 18 rotations and six path corrections in the existing
weave memory, with the same transfer points before and after the sequence.
Run replay333.py 13 and replay333.py 13 --334 with python -B to compare
against 326 using the preserved rain82cloth293 bowShots data. The test runs
both solvers on the same stored inputs. It is separate from live evidence.

Across 13 bow, backward dodge and swim samples, both sides, two faces per
side and 2,337 vertices per face, positions and directors matched exactly.
Each trial used 156 fold and 78 shell jobs without fallback. The 334 trial
completed 116 sequences, 2,088 balances and 696 path corrections. Aggregate
offline timings for 326 versus 333 were 12.58 versus 11.42 seconds and for
326 versus 334 were 12.24 versus 11.53 seconds. No reliable incremental
334 win is established. Both remain offline studies. No full-catalog,
transport, remount, visual acceptance or deployment claim.

## First 332 native paired result

Receipt perf332/match1798161978981135000 contains both outputs and the
instrumented source. The 24 snapshots and 24 full 560 × 650 canvas PNGs
matched exactly, including all four channels (native-deltas.json is empty).
Climbing steps 0–12, running 0–6 and walking 0–3 each began at step zero.
Control strip jobs were zero. Trial strip jobs were 962, 518 and 296.
After subtraction of the common startup, the candidate completed 288
fold, 1,080 panel and 24 ring jobs without fallback. This is a controlled
paired comparison, not sustained playback or independent page parity.

## Completed 332 live comparison

All four 1x climbing intervals passed receipt integrity at 1160 × 820 DPR 1
with the original outfit and pack, 430 calls, 766,544 triangles and 90
completed warmup steps. Every distinct paint advanced exactly one step.
No observed resets, gaps or kernel fallbacks. The machine also ran offline
development work. These are local observations under variable CPU load.

| Room | Receipt | Steps | FPS = Hz | Speed | Debt s | Median / p95 / worst ms | Skirt / sleeve ms |
|---|---|---:|---:|---:|---|---|---|
| perf332 | live1798162159664322200 | 21 | 1.002 | 0.03340× | 100.554 → 120.904 | 999 / 1070 / 1081 | 376 / 499 |
| release-326 | live1798162295829345000 | 15 | 0.747 | 0.02491× | 126.073 → 145.777 | 1364 / 1409 / 1409 | 623 / 595 |
| release-326 | live1798162458451734900 | 18 | 0.864 | 0.02878× | 119.886 → 140.427 | 1265 / 1400 / 1400 | 553 / 494 |
| perf332 | live1798162615579953400 | 21 | 1.041 | 0.03470× | 95.452 → 115.005 | 964 / 1000 / 1007 | 334 / 503 |

Mean throughput increased from 0.8054 to 1.0215 FPS (+26.83%). The skirt
improved in both orders. The second candidate sleeve time was slightly
higher than its adjacent control. The 30 Hz gate failed on all intervals.
The independent match1798162101099796200 replay matched all 24 state
snapshots. Each of eight scaled images differed by 3–13 pixels against the
first 326 reference, peak channel delta 6. The original repeat had similar
variation. Preserve the signed deltas and avoid a cross-page parity claim.
See [parallel sleeves](perf335.md) for the next experiments.
