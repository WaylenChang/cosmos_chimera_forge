# Current arm probe reuse

361 derives directly from 356. Between read-only tests of the same arm
geometry, a triangle with all three vertices bit-identical to a prior
clean probe cannot acquire an intersection. Compare all coordinates on
both walls and both panels using Object.is. A hit invalidates the shortcut.
Every new arm pose, even at zero elapsed time, invalidates it. Full
response, contact forces and active-column searches always run unchanged.

Run node tools/acg-character/test361.cjs for moved arm, repeated clean
queries, changed inner vertex, repeated hits and full correction. The
first fixture moved the arm too little to cross the four surfaces. The
corrected fixture requires four verified hits after invalidation.
From the root run python -B tools/acg-character/test335.py 13 --361 for
26 real sleeve outputs against 326 and time342.py --361 for worker timings.
All outputs matched. The summed warm times for 356/361/361/356 were
3976/3639/3803/4012 ms, a 6.84% saving. Including setup and cold poses
the change was 2.99%. Browser work overlapped these standalone tests.
This does not establish an end-to-end improvement.

Build and serve via perf361.py on 19171. measure361.py runs the separate
browser gates in the existing session.

The supervised run writes perf361/status1798167849608895600.log. Its
worker began native histories after 360 exited successfully.

All 24 native pairs matched and independent histories passed.
live1798168012862326600 completed 50 steps at 2.466 FPS with an additional
18.593 seconds of debt. Each sleeve averaged 144.42 ms of work and
0.04 ms waiting for publication. Waist integration still took 83.960 ms.
The change alone did not improve overall throughput beyond the 356 range.
