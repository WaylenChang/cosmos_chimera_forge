# Per-row convergence across disconnected seams

373 starts with [370](perf370.md). A worker first preserves the relaxed
positions for its component group. It also computes eight ordered sweeps
per row, recording a bit for each local peak that requires continuing.
The main thread combines these bits by row. If any of the first seven
bits is missing on any row, discard all trial positions and perform the
original global sweeps from the preserved state. Otherwise every earlier
iteration has at least one component requiring continuation. By induction
on the row and iteration, this gives exactly the same number of updates
in the same order within each connected component. The eighth iteration
always terminates. Taller inputs beyond the 32-row buffer use the ordered
path. All data belongs to this ticket and no subsequent pose.

Build via python -B tools/acg-character/perf373.py and serve with --serve
on 19183. Run node tools/acg-character/test355.cjs --parallel --split --373.
48 coupled jobs, 2,832 rows and 144 component batches matched the Release
world and offset vectors. 44 jobs used the parallel result, four required
ordered convergence on a zero-pitch fixture. No worker fallback or stall.
Timings in this fixture include a trivial ray callback. Only measure373.py
checks real webbing overlap and live speed. See perf373/status1798170651278760400.log.

The archived native controls for 368 and 370 at run step 4 have identical
mesh multisets and camera but different traversal order starting at index
46 (Silk_lock014 versus Silk_lock001). Their raw alpha at (266,202)
differs. This cross-document observation cannot explain away a mismatch
within one document. Keep comparing the ordered draw evidence and all
pixels within each pair.

Rejected in native playback. The ordered submissions, mesh inputs and
snapshots matched, but run step 4 at (266,202) changed from RGBA
(63,43,64,255) to (47,32,48,191). Preserve the raw probe and delta.
The server was stopped. No live speed claim.
