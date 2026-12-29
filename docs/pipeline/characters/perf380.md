# Present each current pose before pumping another

380 adds a live presentation guard to [379](perf379.md). In 377 a queued
message could run twice between animation frames. If a current pose
awaits display, defer the next scheduled pump until present has consumed
it. Preserve the elapsed time origin so the next pump charges the full
interval, including delayed rendering. The direct controlled pump remains
available for explicit stepping. Cancellation invalidates queued tickets.
No change to gravity, cut, drawing style, simulation rate or render load.

Build via python -B tools/acg-character/perf380.py. Run node
tools/acg-character/test380.cjs. The real scheduling code with deterministic
timer and physics stubs reproduced the 377 skip and verified 101 consecutive
380 paints with full accumulated debt. It also exercises queued cancellation,
a regular timeout and a hidden interval. Serve via --serve on 19190.
measure380.py runs the native, separate replay and live gates. Log
perf380/status1798171638631075500.log.

compare380.py waits for measure380.py. A predecessor failure stops the
comparison. Its own supervisor log perf380/status1798171662572473600.log
covers the independent 18-state comparison and four live intervals in
380/326/326/380 order. Do not use the earlier invalid 377 sample for
a speed comparison.

All 24 native draw inputs, images and snapshots matched. Independent
snapshots matched but the 320 by 320 resampled images had differences.
live1798171772451575300 completed 61 consecutive one-paint, one-step
intervals at 3.0179 FPS and 0.1006 times real time. 2,745 parallel wall
proposals and five lining changes. Debt grew 18.185 seconds, failing
sustained playback. No adoption.

The completed 380/326/326/380 comparison (live IDs 1798171921586526900,
1798171985395958900, 1798172145903675000, 1798172293520267800) measured
3.0327 vs 0.7734 FPS on average, faster in both orders (+292.14%).
The candidate accumulated 18.235 and 18.076 s of debt. Other local
development tests overlapped this session. The result supports a large
improvement but cannot establish small differences between candidates.

profile380.py schedules an independent diagnostic after measure384.py.
See perf380/status1798172666514007700.log. Sampling overhead excludes
this interval from comparisons.

live1798173109914185200 recorded 66 marks, 430 calls and 766,544 triangles.
Main-thread join was 30.10% inclusive with sampling enabled. Sleeve lanes
3 and 4 were 51.23% and 51.55% idle. Panel lanes 1, 2 and 5 were 95.22%,
91.15% and 90.28% idle. Sampling changed scheduling. Use this only to
identify independent work, not as a measure of normal join time.
