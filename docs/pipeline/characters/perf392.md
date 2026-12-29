# 392 | Sleeve path constants with ordered skirt continuation

Separate derivative using 391 with 387's proven prefix logic on 19202.
Compute the rest edge lengths, summed paths, residual amplitudes and
smooth blends for the mounted cut. Preserve the original roll and all
five ordered seam corrections. The last pass has no subsequent attempt,
so the final unused length error can be omitted. Recompute the tangent
field and both current faces at every step.

Build with python -B tools/acg-character/perf392.py and run node on
test392.cjs. Sixty changed pose pairs matched the original reconstruction.
Four batches per path of 1,000 calls each took 1274.68 ms for the control
and 1252.85 ms for 392 in total. Variation dominates that difference.
No isolated improvement claimed. measure392.py follows measure391.py.
See perf392/status1798173774853394500.log. No adoption.

24 matched native captures, snapshots and draw records. Independent
histories passed. live1798174132131634100 measured 74 current renders
and steps at 3.6860 FPS and 0.12287 times real time. 1,924 accepted rows,
296 secondary panel jobs and no fallback. Debt grew 17.689 s. Unchanged
phases also ran faster in this sample. Use compare392.py for a matched
transport check and 392/326/326/392 sequence.

The single sample had median / nearest-rank p95 / worst intervals of
273.375 / 321.090 / 356.400 ms. Initial/final debt was
30.276 / 47.965 seconds. Combined worker compute
was 211.787 ms per two sleeves, overlapping other phases. Actual main
thread waiting averaged 5.165 ms. Further join avoidance alone will
not meet the budget. The second supervisor writes
perf392/status1798174253071437200.log after measure394.py.

## Four-run verification

The 18 transport states and visible snapshots matched. The four distinct
climb runs at 1x used the same camera progression and 96 warmup steps.
Each measured frame advanced one complete current physics step.

| Player | Recording | FPS and physics Hz | Added debt (s) |
| --- | --- | ---: | ---: |
| 392 | live1798174694542632300 | 3.18455 | 17.958 |
| 326 | live1798174756883109000 | 0.74749 | 19.554 |
| 326 | live1798174917185990100 | 0.80240 | 20.581 |
| 392 | live1798175080782017600 | 3.25392 | 18.088 |

Both orders improved. Mean throughput rose from 0.7749 to 3.2192 FPS
(4.154 times). The final sample overlapped with a short build and
server startup for 399. This comparison does not isolate small effects.
The 30 Hz gate failed in both candidate runs. Keep 326 selected.
This check does not cover the full catalog, pack switching or OS sleep.
