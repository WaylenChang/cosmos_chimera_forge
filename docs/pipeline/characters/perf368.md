# Current thigh and skirt contact

368 derives from [365](perf365.md), independently of the 367 ray
experiment. Use the existing arm kernel in the main instance. The two
sleeve workers have their own memories. Each thigh evaluation uploads
the current tree order, updates the live body vertices with the exact
four-term skinning product and refits the bounds. Check all triangles
in both skirt walls. On a nearest-point request, refit the JS tree once
for this pose before scanning with the existing shared-edge tie break.
The capacity fallback retains the original traversal and disqualifies
a performance sample. Never reuse results across poses.

Build with python -B tools/acg-character/perf368.py. Run node
tools/acg-character/test368.cjs from the repository root. On alternating
rigs with changed positions and bone frames, all 180 traversal calls,
102,600 tested faces and 180 nearest-point comparisons matched Release
326. The test included isolated lining shifts, clean poses and duplicate
triangles. The 30 poses triggered 20 JS refits and no capacity fallback.

Serve on 19178. measure368.py checks per-step builds and searches and
records pressure, fit, projection, coupled solve, panel fitting, contact,
recovery, spread, write and trim intervals. The coupled interval includes
the concurrent webbing query callback. Do not add it to the separately
reported ray time. Recovery includes retries after the last panel batch.
The supervisor writes perf368/status1798169331006845100.log.

Full dress rejected. The native images matched all 24 pairs but
match1798169445100890200 recorded zero accelerated builds, zero fast
checks, 3,214 fallback calls and 24 JS refits across the sampled delta.
The selected body exceeds the 32,768 triangle capacity. See [370](perf370.md).
