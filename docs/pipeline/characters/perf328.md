# Amemori 326 performance study 328

[Selected 326](release326.md) · [Isolated player](http://127.0.0.1:19138/)

Run from the repository root with the existing isolated Chrome session on 19383.
Use python -B tools/acg-character/perf328.py for a verified rebuild, then --serve
on a free loopback port 19138. Keep 19136 running for comparisons. The model,
motion files, Wasm, materials, draw settings and fixed tick scheduling remain
those of 326. The derivative changes the two cloth routines and the verifier URL.

- A lining triangle retains its pre-move flags only until one of its three
  vertices moves. Each invocation starts with all flags invalid.
- For orientation, a vertex with no incident face below the target threshold
  has a zero target. A changed vertex marks all vertices of incident triangles
  active for the remainder of that invocation.
- The sleeve tension pass checks its existing row and edge strain exclusions
  before computing the fan energy. Eligible trials retain the same order.

Run node tools/acg-character/test328.cjs after building. It checks both
lining passes, reference changes and sleeve tension against the original
on 40 seeded grids. Run python -B tools/acg-character/measure328.py for
candidate, control, control, candidate and then two deterministic replays.
Use --parity for replay alone. Use --report followed by the receipt directories
to verify saved results. The measurements use the normal player at 1x,
90 completed warmup steps and at least 20 wall seconds on the dressed climb.
Replay compares all sampled visible position and normal hashes with multiplicity,
bones, phase, loads and scaled 320 px images. Never use replay timing for FPS.

The target is sustained 30 distinct viewer renders and 30 current physics steps
per second without debt growth. This experiment leaves the selected room intact.
Pause, seek, step, speed, hidden-tab recovery, replay controls, remount, full
catalog coverage and artistic approval remain separate.

## Local results

Chrome 159 on Core Ultra 5 228V, 1160 × 820, DPR 1, original outfit and pack,
430 calls and 766,544 triangles. All measured paints advanced exactly one tick.
No measured interval reset or lost a paint. FPS counts viewer renders only.
Each row exceeded 20 seconds. Receipts are under Art/_incoming/astraArt18/fitting
in the named room directories.

| Room | Receipt | Frames | FPS and Hz | Debt s | Median / p95 / worst ms | Skirt / sleeve ms |
|---|---|---:|---:|---|---|---|
| perf328 | live1798159824850078600 | 18 | 0.889 | 108.239 → 127.883 | 1123 / 1193 / 1193 | 501 / 518 |
| release-326 | live1798159968514225400 | 16 | 0.796 | 121.353 → 140.903 | 1261 / 1303 / 1303 | 598 / 546 |
| release-326 | live1798160125249690500 | 15 | 0.745 | 126.033 → 145.675 | 1343 / 1448 / 1448 | 640 / 577 |
| perf328 | live1798160286748020000 | 17 | 0.846 | 115.970 → 135.474 | 1184 / 1226 / 1226 | 543 / 520 |

The two-run mean rate improved about 12.6%. Both orders improved, but
the samples are small and the live gate failed in every run. Rendering
averaged 6–8 ms per frame. The two cloth stages dominate.

The original measurement worker stopped at an obsolete load probe. The failure
alert fired. The corrected standalone parity run used both current side loads
and position, velocity and shift for all 47 nodes per strap. Reference
match1798160484936589300, derivative match1798160557919893700 and reference
repeat match1798160655879690600 agreed on all 24 snapshots and 441 visible
mesh records per snapshot. Climb steps 0–12, run 0–6 and walk 0–3 were
sampled consecutively after a reset for each action.

Strict image equality failed. Eight scaled frames differed at 6–12 pixels
each against the first reference, maximum absolute channel change 7/255.
Reference repeats differed at 3–13 pixels, maximum 6/255. The second reference
versus candidate differed at 7–19 pixels, maximum 7/255. Cause unresolved.
Run python -B tools/acg-character/pixels328.py LEFT RIGHT with two match
directories to regenerate the per-frame signed RGBA deltas in RIGHT.
Preserve the strict assertion. No adoption or visual acceptance.
