# Independent ornaments during sleeve processing

371 builds on [370](perf370.md). Once the chest is ready and before the
sleeve join, transform only ornaments with private cloned geometry outside
the bottoms slot. The second batch reads current positions after sleeve
pressure, panel recovery and trim. Preserve each visible piece's original
matrix offsets and vertex range. Finish hardware once, after both stages.
No change to support integration, skinning, normals or the player clock.

The two stages share one per-step matrix batch. The fit and tension
scratch can overwrite the first 256 KiB. If the matrix region starts
inside that area the whole draw stays on the original path. Each late
range is repacked from live attributes and dispatched only after contact.
A layout change during the split fails the step.

Build with python -B tools/acg-character/perf371.py and serve via --serve
on 19181. Run node tools/acg-character/test371.cjs. The 12 batches of
10,000 authored fixture vertices each matched 326 with visibility changes,
moving bones, a changed late position and a deliberate NaN overwrite of
the scratch region. The full outfit has 19,708 visible accessory vertices
in the 370 climbing control. Browser validation requires both batches
on every live step, a stable split and complete coverage.

measure371.py waits for compare370.py. The supervisor writes
perf371/status1798170174289208600.log. The original 326 release remains
selected until all gates are verified.

Rejected on native parity. match1798170502157271800 matched the draw inputs but
had one changed pixel. The saved delta is [["chr_walk", 1, 266, 202, -38, -12, -6, 0]]. No live
throughput or adoption claimed. Keep this result independent of 372.
