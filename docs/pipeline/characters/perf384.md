# 384 | Current waist cut interpolation

Separate 380 derivative on 19194. Reuse the 357 frame kernel with the
current 362 contact solver. Batch the two ordered linear interpolations,
inverse and final float position write. Compute the separate carrier
displacement in double precision. Cache only immutable index and blend
coordinates per mounted map. Every call uploads current shifts, carrier
differences, matrices and positions. Irregular layouts retain the JS path.

Build with python -B tools/acg-character/perf384.py. Run node
tools/acg-character/test357.cjs --384 and node tools/acg-character/test384.cjs.
140,400 matrix and inverse pairs and 173,572 vertex results matched 326.
Open and closed maps included changed poses, a full 4096 row block,
and two blocks plus a tail. Closed carrier vectors matched exactly.

measure384.py waits for measure383.py. Its watchdog writes
perf384/status1798172589664154400.log. Require positive matrix and offset
counters alongside the 380 gates. No adoption.

All 24 native images, draws and states matched. The independent pose
history passed. live1798173035451909900 completed 60 steps and paints,
1,736,400 frames and vertex offsets, 12,960 projection passes and
13,475 slip updates. Waist time was 48.551 ms but sleeve join took
24.219 ms. Overall 2.9517 FPS and 18.332 s debt. No overall gain shown.
