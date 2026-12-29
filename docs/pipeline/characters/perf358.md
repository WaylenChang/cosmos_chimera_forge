# Current chest projection and browser profiling

358 derives from [356](perf356.md). The main thread snapshots the chest at
the original point in the frame. A dedicated worker mounts the existing
chest module with its stack at 61 MiB. The worker projects, refits and
rasterizes in sequence. It publishes all results before the main thread
binds faces or reads the seat map. The field scratch above 64 MiB stays
separate. A delayed message may lose ownership to the local solver only
while its ticket is unclaimed. Claimed work cannot be skipped. Baseline
replays retain the synchronous path. No physics state crosses ticks.

Build with python -B tools/acg-character/perf358.py and serve with
--serve on 19168. Run node tools/acg-character/test358.cjs to exercise
the embedded Wasm with a moving triangle and real worker. All 32 maps,
hit distances and sleeve exclusions matched 326. A deliberately late
message forced one local calculation. There were 31 remote jobs, no stalls
and repeated starts before consuming a result were rejected.

measure358.py follows the four-run 356 comparison on the same CDP
session. It checks remote projection once per measured frame with no
fallback. Log perf358/status1798167130393036100.log.

profile358.py separately profiles the 356 control after measure358.py.
It attaches only to workers of the test tab after 40 warmup steps, then
collects a 15-second diagnostic. lane0 is the main thread. Worker lanes
are identified by sampled functions. Inclusive counts deduplicate
recursive frames per sample. Profiling is excluded from live acceptance.
Log perf356/status1798167185859941300.log.

Native parity failed at (266,202) on run 4 (alpha +64) and walk 1
(RGB +38,+12,+6), both previously observed coordinates. Preserve the
failure. The original profiler queue aborted on predecessor failure.
No worker or Node process remained. The independent 356 profile restarted
with log perf356/status1798167595768981100.log.

The restart completed. Profile live1798167596917282600 has 51 marks,
430 calls, 766,544 triangles, main lane 0 and five workers. Sleeve lanes
3 and 5 spent about 7% of all samples each in visit including idle time
in the denominator. The main thread averaged 104.33 ms of sleeve wait
per step, with 304.20 ms between paints. The profiler shifts thread timing
and this sample cannot be used for acceptance. See [361](perf361.md).
