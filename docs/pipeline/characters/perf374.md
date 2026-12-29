# Parallel panel proposals with the original contact veto

374 derives directly from [372](perf372.md). Each wall worker first
publishes the original outer, lining, material frame and face axes in
its current ticket's buffer. It computes possible recovery and unfolding
in separate ranges, using the same 64 directions as the main thread.
A single complete first-strength pass without any thigh hit is required
before using these proposals. Any retry or loaded cut keeps the original
main-thread path for the whole batch. The worker never applies forces
or decides which geometry reaches the draw.

Commit in panel order. Check any corrected lining against the current
thigh. If rejected, restore the lining and recompute unfold on that
restored state. If the subsequent unfold fails contact, restore both
walls to the last accepted result. Both paths leave pinned positions
unchanged.

Build with python -B tools/acg-character/perf374.py, serve on 19184 via
--serve. Run node tools/acg-character/test374.cjs and repeat with
--folded. The first seven batches matched the 326 wall solve and both
postpasses across 196 panels with no stall or fallback. The second test
injects difficult walls at the proposal boundary and compares with the JS
recovery and unfold functions. Of 196 panels, 65 lining changes triggered
22 vetoes. There were 40 unfolding changes and 13 vetoes. All positions
and veto query counts matched. These are synthetic vetoes.

measure374.py checks the actual outfit independently after 373 and
requires positive current proposal usage. Supervisor log
perf374/status1798170891778496200.log.

Native match1798170951673514100 recorded 441 submissions per control draw
and matched all 24 ordered input sets and native images. Independent
trajectories matched. The scaled captures had differences. Unprofiled
live1798171087128858800 completed 59 current steps, 2,655 parallel
recoveries, four corrected linings and no vetoes at 2.9231 FPS. Recovery
after panel fitting took 0.071 ms per step with the proposals included
in wall work at 23.946 ms. Debt grew 18.200 s. Release 326 stays selected.
