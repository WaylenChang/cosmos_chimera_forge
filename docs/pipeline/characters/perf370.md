
# Dedicated full thigh surface

Reuse [368](perf368.md) with a separate main-thread Wasm arena for up
to 65,536 triangles. Preserve both sleeve arenas. Build with python -B
tools/acg-character/perf370.py and serve with --serve on 19180.
The node tools/acg-character/test368.cjs --370 fixture uses repeated
triangles at full count on two moving rigs. All 18 calls matched across
three builds, including 2,529 contacts and three clear cases with no
fallback. The actual vertex count is checked separately in the room.
Run measure370.py for native and live checks.
See perf370/status1798169742169424900.log.

## Parity

match1798169743318985700 matched 24 native pairs at 560 by 650 including
draw inputs, raw probe, snapshots and every RGBA pixel. The new draw and
raw checks were also reapplied to the saved receipt. The native run
averaged 53,304 body triangles and 26,943 vertices per step with zero
fallback and one accelerated refit per pose. Independent trajectory
match1798169844459500700 matched 24 snapshots. Its eight scaled 320 by
320 captures differed from the archived 326 reference by 3/3/3/1/7/3/7/11
pixels, maximum absolute channel difference 6. Keep the scaled differences
separate from the matched native result. No visual approval or adoption.

compare370.py checks 18 transport states on both players, then measures
370/326/326/370 with the same live audit as [356](perf356.md). See
perf370/status1798169896502911200.log for the supervised comparison.

Single unprofiled live1798169878876423400 completed 56 current steps and
paints at 2.7717 Hz. Simulation advanced at 0.09239 times real time.
Debt grew by 18.385 s. Every pose refreshed all thigh geometry, no
fallback. Thigh preparation averaged 12.778 ms versus 26.435 ms in the
separate [365](perf365.md) sample. The sleeve join phase grew from
12.201 to 24.270 ms, absorbing most of that difference. Shortening work
already overlapped with sleeves has little effect on frame time here.
The sustained 30 Hz gate failed. Release 326 stays selected.

## Transport and four-run comparison

The independent 18-point transport and visible-state comparison passed.
In status1798169896502911200.log, the candidate and Release were measured
in a single sequence. All runs used 430 draws and 766,544 triangles at
1160 by 820, DPR 1, with the same camera on common simulation ticks.

| Player | Receipt | FPS | Steps | Added debt (s) |
|---|---|---:|---:|---:|
| perf370 | live1798170029889364200 | 2.7467 | 55 | 18.184 |
| release-326 | live1798170097281993100 | 0.7781 | 16 | 20.049 |
| release-326 | live1798170261273924000 | 0.7534 | 16 | 20.553 |
| perf370 | live1798170424282690600 | 2.7443 | 55 | 18.212 |

Both orders improved. The control averaged 0.7658 FPS and the candidate
2.7455 FPS (+258.53%). All four runs failed sustained current playback.
Background compilation and fixture tests overlapped parts of this
sequence. The percentage is specific to these runs. Trials [371](perf371.md)
and [372](perf372.md) are independent descendants and retain the same
live requirements.
