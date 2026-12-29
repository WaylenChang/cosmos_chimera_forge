# 393 | Ordered lining edge lengths

Separate 387 derivative on 19203. Measure pattern distances for each panel
before the two full ten-pass sweeps. Keep the active lining position live
for each neighbor, in up/down/left/right order, alternating traversal each
pass. A one-column panel retains the original side exclusion.

Build with python -B tools/acg-character/perf393.py. Run node on
test374.cjs --393 with and without --folded, then test393.cjs. 196 jobs
per case and 40 direct grids including width 1 matched. In 387/393/393/
387/393/387/387/393 order isolated panel batches took 70.03/62.70/62.43/
65.33/59.74/62.44/61.09/58.88 ms. Roughly 6 percent less time under
concurrent load. No full player claim. measure393.py follows measure392.py.
Log perf393/status1798173954591441400.log. No adoption.

Native 24 pairs and draw inputs matched. Independent histories matched.
live1798174336589197200 covered 62 steps at 3.0959 FPS with 17.974 s of
added debt. The isolated lining improvement is not an overall speed claim.
