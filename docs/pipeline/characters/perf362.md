# Waist support and contact substeps

362 combines [360](perf360.md) and the shared waist transforms from 351.
It does not use 357's matrix kernel. The slot for the first visible or
transport cut owns the matrices only for this waist evaluation. The new
module applies all six ordered link and hip-contact passes within each
substep. It reads both radial fields, the current interpolated hip frame,
its inverse and the previous interpolated frame. Each contact still
accumulates normal load and selects the actual support velocity. The
original integrator applies gravity, slip, velocity and reset logic. The
existing damped slip history remains in the player.

Build with python -B tools/acg-character/perf362.py. The independent
Wasm module imports the browser's two- and three-component Math.hypot
and Math.atan2. Compile without contraction and retain binary64 throughout.
Run node tools/acg-character/test362.cjs. It compares the actual 326
and 362 fabric loops using controlled moving hip transforms and radial
fields, both visible and transport layers, apron and narrow strips.
The 16 evaluations include 36 initial substeps and a second reset. All
node fields and support histories matched, including 576 substeps, 3,456
passes, 96,647 loaded node-substeps and 45,055 with slip. These counts
are for the controlled fixture only.

Serve with --serve on 19172. measure362.py uses the same full browser
checks as 360 with an additional six-passes-per-substep check. See
perf362/status1798168094260402800.log.

The 24 native pairs and independent histories matched. In
live1798168240764717200 all 50 current steps completed, with 1,800
substeps, 10,800 passes and 11,006 loaded node-substeps with slip.
Waist work averaged 57.269 ms and the sleeve join phase took 57.052 ms.
The overall rate was 2.470 FPS with 18.547 seconds of added debt.
The shorter waist pass did not close the end-to-end gap.
