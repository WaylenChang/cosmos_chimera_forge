# Amemori 330 live study

[Selected 326](release326.md) · [328 baseline study](perf328.md) · [330 room](http://127.0.0.1:19140/)

The 329 derivative replaces the tridiagonal strip solve in strip291 with
strict binary64 WebAssembly. Row projection, routing, lengths and the order
of the 16/8/4/2 stride passes are unchanged. A 330 module adds fold212,
including directed boundary fans, all ten candidate angles, oriented wall
thresholds, strain tests and area bounds. The rest area of a fan stays
constant during the ten trials. Three.js half-angle trigonometry stays in
JavaScript. Both kernels run synchronously on the current step, without
workers, joins or stored poses. Unsupported sizes use the matching JS
solver and increment a counter. Keep the user-selected 326 and 324F rollback.

## Reproduction

From the repository root, run python -B tools/acg-character/perf329.py
and python -B tools/acg-character/perf330.py. These verify 326 and use
the local zig97 compiler under the fitting directory. Add --serve for
the corresponding hidden server when its port is free (19139 or 19140).
Use node tools/acg-character/test329.cjs and node tools/acg-character/test330.cjs.
Use the existing dedicated Chrome session on 19383 with 19136 and 19140
available for python -B tools/acg-character/measure330.py. The supervisor
prints a fresh status log path, records worker liveness and alerts locally
on failure or overrun. Check for surviving Node children before retrying.
Do not run simultaneous live benchmarks in this browser. For the separate
paired diagnostic run python -B tools/acg-character/paired329.py --330.
Omit --330 for 329.

## Evidence

- Strip tests matched 192 configurations and 1,728 rows with no fallback.
  On a synthetic 40-row three-panel ring the two JavaScript batches took
  35.7 and 37.8 ms per solve, WebAssembly 8.2 and 8.1 ms.
- Fold tests matched 240 grids across both signs, three modes and collapsed
  edges, with 58,813 moved vertices and no fallback. A synthetic paired
  41-row sleeve took 20.6 ms in JS and 7.4–7.5 ms in WebAssembly.
  These are isolated timings, not live throughput.
- 329 uninstrumented replay match1798160942872324300 matched 326
  match1798160484936589300 on all 24 state snapshots. The eight scaled
  images differed by 6–12 pixels each, peak channel delta 7/255. See the
  per-frame pixel deltas in the receipt.
- Paired diagnostic receipts perf329/match1798161032831167300 and
  perf330/match1798161205882215000 each rebuild the rig on every motion
  in one document. The diagnostic replaces the script only for that tab,
  preserves the instrumented source, and switches all changed functions
  between the original 326 bodies and the candidate. The mounted model,
  materials, GPU context and viewer are shared. On climb, run and walk
  steps 0–3 all 12 states and six 320 px PNGs matched exactly. Each
  candidate action recorded 296 strip jobs with zero fallback. In the
  330 comparison the cumulative sleeve count rose from 72 to 216 with
  zero fallback. Startup uses the candidate before control selection.
  This test does not establish cross-document image equality.
- The first 330 live comparison writes perf330/status1798161304090231500.log.
  Live rows report completed frames, FPS (= Hz after one-step validation),
  initial and final debt, median/p95/worst interval, skirt/sleeve/render ms.
  Full 30 Hz without debt growth, visual approval, full-resolution parity,
  other actions, transport controls, remount and deployment remain open.

## Completed 330 live comparison

The four full-outfit 1x climbing trials used the same 1160 × 820, DPR 1
room and 430 calls / 766,544 triangles. Each row began after 90 completed
warmup ticks and lasted at least 20 wall seconds. Each distinct viewer render
advanced exactly one step. No resets or missing marks were observed.

| Room | Receipt | Steps | FPS = Hz | Speed | Debt s | Median / p95 / worst ms | Skirt / sleeve ms |
|---|---|---:|---:|---:|---|---|---|
| perf330 | live1798161305249894700 | 18 | 0.858 | 0.02861× | 112.369 → 132.725 | 1163 / 1240 / 1240 | 499 / 544 |
| release-326 | live1798161453963998300 | 16 | 0.757 | 0.02524× | 122.526 → 143.178 | 1315 / 1476 / 1476 | 660 / 540 |
| release-326 | live1798161614365336900 | 16 | 0.759 | 0.02530× | 122.404 → 142.995 | 1293 / 1725 / 1725 | 660 / 541 |
| perf330 | live1798161774455027100 | 19 | 0.918 | 0.03060× | 97.282 → 117.333 | 1100 / 1185 / 1185 | 497 / 470 |

Two-run means were 0.7581 and 0.8881 FPS, up 17.15%. The skirt stage
improved in both orders. The first sleeve measurement was slightly slower
than the adjacent control. CPU load was not isolated. The candidate reported
8,362 / 8,436 strip calls and 1,392 / 1,404 fold calls including warmup,
with no fallback. All four failed the live gate. Recheck with audit332.py
and the four receipt paths in the order above.

Unmodified replay match1798161908351387500 matched all 24 reference states.
The eight scaled images differed by 4–11 pixels each, peak channel delta 7.
See the signed deltas beside the receipt. The paired test described above
remains distinct from these cross-document captures. Continue at [332](perf332.md).
