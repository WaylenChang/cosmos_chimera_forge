# 387 | Resume ordered seam sweeps at the first uncertain row

Separate 380 derivative on 19197. The component search from 373 publishes
a per-row mask along with the untouched relaxed positions and the proposed
eight-pass positions. A row is accepted only if at least one component
requires continuation on each of its first seven passes and all earlier
rows are accepted. The current sweep only reads its own row and the previous
one. Therefore a rejected row and every later row can restart in the
original order from untouched relaxation data while the proven prefix
stays in place. Tall or unclaimed jobs retain the original full path.

Build via python -B tools/acg-character/perf387.py. Run node
tools/acg-character/test355.cjs --parallel --split --387. All 48 solves,
2,832 rows and 144 component batches matched 326 worlds and offsets,
including 40 fully proven jobs, four partial restarts and four fully
ordered jobs. 1,056 row indices accepted. Zero stalls or worker fallback.
The first local build failed JS parsing before serving. The replacement
was built from a fresh 326 script with the source offsets recomputed.

measure387.py follows measure385.py. Log perf387/status1798173062551299100.log.
Require native parity, independent histories, positive accepted rows and
live gates separately. No adoption.

24 native image, state and draw pairs matched. Independent histories
passed. live1798173493871226200 measured 62 steps and paints, all 62
proved in full with 1,612 accepted row indices. No partial restart was
needed here. 186 remote groups, no local fallback or stalls. Mean skirt
time 66.071 ms, 3.0736 FPS and 18.093 s additional debt. No adoption.
