# Ring and webbing scheduling studies

355 derives from [354](perf353.md). Pack the initial material path and seam
lengths with the current world points. Project each row in the same order
as strip291, including bend319 and degenerate tangents. Then run rings332
in that memory before returning the current coordinates to the player.
No fitted state survives a call.

356 reuses one idle panel worker before its regular panel batch. It copies
the current ring job into an exclusive ticket while the main thread computes
the independent webbing rays from the chest snapshot. Each request either
claims the ticket once or leaves the unclaimed work to the main thread.
A claimed worker must publish before any panel is fitted. Local fallbacks
and extra contact passes are counted separately. Webbing contacts remain
after skirt, trim and hardware work.

Use the corresponding perf scripts under tools/acg-character to build both
studies. Run node tools/acg-character/test355.cjs with and without --parallel.
Both paths matched Release 326 positions and seam offsets in 48 solves
(2,832 rows) covering closed and open groups, reversed panel order, loaded
routes, degenerate tangents and all four tensions. Three isolated runs took
137/151/141 ms for 354 and 139/144/136 ms for 355. This small difference
does not establish a repeatable speedup. The separate-thread test dispatched
48 jobs, with no fallback or stall. Its callback only counts invocations.
The full player must independently verify actual ray queries and scheduling.

Serve 356 on 19166. measure356.py requires current remote ring work for
every timed live step as well as the existing independent, native and
full-load checks. Log file perf356/status1798166415656436800.log.

The 24 native pairs matched and the independent histories passed.
48 measured live steps completed at 2.361 FPS with 18.731 seconds of
additional debt. All 48 ring jobs ran remotely with no stalls. The skirt
phase averaged 97.843 ms but sleeve join averaged 35.719 ms. Overall
throughput was close to the 354 single sample. See [357](perf357.md).

The separate compare356.py job writes status1798166918991653400.log.
It uses 356, 326, 326, 356 with fresh 90-step warmups and at least 20
seconds of live measurements per run. Compare camera poses on common
simulation ticks, since the last pose depends on throughput. Keep the
paired native capture and the independent replay separate from timings.

## Four-run comparison

| Player | Receipt | FPS | Steps | Added debt (s) |
|---|---|---:|---:|---:|
| 356 | live1798166920192228900 | 2.410 | 49 | 18.692 |
| 326 | live1798166992915354300 | 0.726 | 15 | 20.200 |
| 326 | live1798167155110281600 | 0.739 | 15 | 19.833 |
| 356 | live1798167315992180200 | 2.519 | 51 | 18.387 |

The mean rose from 0.7323 to 2.4643 FPS (+236.50%). Both orders improved.
All runs failed the sustained 30 Hz gate. The controls shared the same
mount, camera on matched ticks, 430 calls and 766,544 triangles. Local
builds and Node tests overlapped portions of the run, so the exact ratio
is sensitive to background load. Release 326 remains selected.
