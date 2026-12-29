# Amemori 347 final panel correction

This isolated study derives from [346](perf342.md). It retains both thigh
queries and restores both walls if the second query finds a collision.
The module computes face flags from the current outer and inner walls.
After a successful adjustment only incident flags can have changed. Each
call rebuilds these flags. All 64 original JS ray directions are copied
as doubles, and pivot order, grid order, the three passes and length limits
are unchanged. No step is reused. The main module uses the immutable cut
and triangle buffers only after the panel worker barrier. The original JS
solver remains the paired reference and fallback.

Run python -B tools/acg-character/perf347.py and node tools/acg-character/test347.cjs.
The seeded check compares both surfaces and collision query counts on 72
panels, each evaluated twice. Cases include reversed winding, zero gauge,
collapsed edges, contact on entry and post-adjustment collision rollback.
Of 144 calls, 120 entered the kernel, 70 changed geometry and 24 reverted.
No fallback occurred. Isolated totals were 43.74 ms reference and 6.31 ms
candidate. These are synthetic inputs and do not predict viewer FPS.

Serve via --serve on 19157. Run measure347.py with the existing dedicated
Chrome after the preceding test exits. The supervisor writes
perf347/status1798164996892661700.log. The check requires active kernel
jobs without fallback during both native comparison and live playback.

## Invalid 346 and 347 rooms and corrected 348

Both original rooms failed the native diagnostic with zero strip, ring and
panel jobs. The injected return was inside stitchTrim instead of skirtFinish.
The closure was absent even for the paired control. Discard all playback
timings from these two rooms. Both servers were stopped after their Node
children exited. Preserve perf346/status1798164806112586000.log and
perf347/status1798164996892661700.log. The isolated inversion tests above
do not exercise the original mounting defect.

The corrected generator anchors on finishHardware assignment and checks the
return location. The failed artifacts cannot be rebuilt in place. Build a
fresh room using python -B tools/acg-character/perf348.py and --serve on
19158. Run node tools/acg-character/test347.cjs perf348. This repeated all
144 cases including the 24 rollbacks, 39.16 ms versus 6.51 ms in isolation.
Use measure348.py on the dedicated browser. In addition to the 342 checks,
the paired candidate and every measured live step must complete a batch
and at least 45 panel solves for the full outfit. The new receipt is
perf348/status1798165119077354600.log.

The corrected 348 comparison in match1798165120231224300 matched the 24
state records and all 24 native PNGs byte for byte. Each step solved exactly
45 panels in one batch. All 48 sleeve jobs completed. The new wall kernel
ran 1,008 times, changed eight panels and neither reverted nor fell back.
See [349](perf349.md) for the next scheduling study.
