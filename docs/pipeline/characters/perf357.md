# Combined waist, skirt and sleeve study

Build with python -B tools/acg-character/perf357.py and serve the sibling
on 19167 using --serve. Release 326 remains selected. This combines
[356](perf356.md) with the 351 ordered waist links and batches the waist
matrices separately. The waist path multiplies (world times inverse bind)
by the blend before multiplying by bind. The skirt path keeps its original
association. Only the topology persists between steps. Every pass reads
current bones and weights, and shared visible and transport frames are
scoped to one waist evaluation. The shared Wasm scratch belongs to the
main instance and is consumed synchronously.

node tools/acg-character/test357.cjs matched all 140,400 frame and inverse
pairs against the Release loop with changing weights, bones, transforms
and a split batch. Both paths rejected singular frames.

Run measure357.py on the existing CDP session after measure356.py.
The supervisor log is perf357/status1798166692983871200.log. It requires
24 exact paired native captures, a separate player replay and a live
diagnostic. Queue compare357.py with AMEMORI_AFTER set to the measure357
worker PID. The first queue (status1798166760367082400.log) was cancelled
before it ran because the camera follows the current pose. The replacement
runs four fresh samples in candidate, Release, Release, candidate order.
It compares position, quaternion, field of view and zoom at the same
simulation times across runs, including the common starting tick.
Comparison log perf357/status1798166849021287500.log. The comparison checks camera,
mount, viewport, load, current physics, phase activity and worker counts.
A successful process may still report a failed 30 Hz gate. No full
catalog, transport control regression or release change is implied.

## Rejected at native parity

match1798166786127417000 matched all 24 pose records but changed alpha by
+64 at (266,202) in run tick 4. RGB was unchanged. This repeats the
location seen in 338 and 350. Cause unconfirmed. The native replay ran
10,368 waist passes and 694,560 waist rows, 749,400 material rows and
24 remote ring solves. The independent replay, live test and queued
comparison did not run. Both interruption alerts fired. Keep the native
evidence. The comparison moved to 356.
