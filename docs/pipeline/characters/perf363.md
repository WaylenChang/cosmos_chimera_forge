# Combined sleeve and waist evaluation

363 combines the clean same-pose probes in [361](perf361.md) with
[362](perf362.md). The per-waist pose map also holds one set of skinned
bone matrix products for each Skeleton. This map expires before the next
evaluation. The mesh outer transform, four weights, multiplication order
and matrix inverse still follow the original JavaScript loop.

Build with python -B tools/acg-character/perf363.py. From the repository
root run node on the following files under tools/acg-character, with
--363 on each command.

* test357.cjs compared the extracted waist frame loop with 326 on 140,400
  matrices and inverses. Singular support was rejected in both paths.
* test361.cjs verified repeated clean queries, moved lining, repeated hits,
  arm invalidation, corrections and both walls.
* test362.cjs compared all intermediate support records and end-of-step
  node states for 576 material substeps and 3,456 sweeps.

All isolated checks passed. Serve on 19173 and run measure363.py after
measure362.py. The original supervisor writes
perf363/status1798168194327805900.log. Separate native, independent and
full-load live checks are required. No release files change.

Native parity failed on run tick 4 at (266,202), alpha -64. The pose
records matched, but the one changed pixel remains a failed gate.
The supervisor stopped before independent replay or live timing. The
queued 364 worker exited before opening a tab. Both alerts fired.
