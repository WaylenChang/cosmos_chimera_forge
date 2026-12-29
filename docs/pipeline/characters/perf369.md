# Parallel independent sleeve panels

369 starts from [365](perf365.md). Each existing sleeve worker owns
one helper. The two panels first finish hem189 together. Only then are
the separate solve182 calls independent. The helper has its own Wasm
memory, the same mounted cut, current pressure planes, pose and pitch.
The owner solves panel zero and takes the completed positions of panel
one before any downstream code can read them. Reinitialization after
a remount sends the new pattern before any ticket. A cancelled unclaimed
job uses the intact local panel. A stalled claimed job fails the step.

Build via python -B tools/acg-character/perf369.py. From the root, run
test335.py 13 --369 and time342.py --369 under tools/acg-character. The
fixture adapts only nested worker startup to Node worker_threads. All
26 sleeves matched the 326 positions, directors, supports and eligibility.
The 365/369/369/365 timing sequence used 399 arm queries each. Total
worker times were 6785/5987/6082/6800 ms and warm totals were
3602/3181/3210/3666 ms, down 12.07% warm. Both trial runs completed
116 second panel jobs each, zero local, with 101.55 and 107.72 ms
total join time. Background browser work may affect these numbers.

Serve on 19179. measure369.py separately checks native parity, independent
history and sustained throughput. Each live step must use at least two
second-panel jobs with no fallback. Supervisor log
perf369/status1798169520694799900.log.

The first queue stopped on the 368 failure. A separate run in
status1798169567095764500.log failed native parity on pair 17. Identical
draw inputs still produced one RGBA change from (63,43,64,255) to
(47,32,48,191). No sustained rate claimed. Keep the rejection evidence.
