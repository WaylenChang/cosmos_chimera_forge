# 383 | Share existing workers for the second sleeve panel

Separate 326 derivative on 19193. Keep 380's scheduler and stencil.
Connect each sleeve to one panel worker via a dedicated channel. Each
has its own solver memory. Preserve panel and ring processing, remount
ownership and local fallback. Reject live samples with local fallback.

From the repository root run python -B tools/acg-character/perf383.py,
test335.py 13 --383 and time342.py --383 under the same interpreter.
Run node tools/acg-character/test374.cjs --383 with and without --folded,
and node tools/acg-character/test380.cjs.

26 sleeve fixtures matched. Both panel cases completed 196 comparisons
and 168 proposals without stalls or fallback. In 380/383/383/380 order
sleeve totals were 6432.75, 5894.20, 5878.57 and 6654.71 ms, warm totals
3375.31, 3084.82, 3108.69 and 3447.66 ms. Both candidate trials used
116 remote jobs each. Concurrent local load limits precision. This is
an isolated timing, not the full player.

measure383.py follows measure382.py. See perf383/status1798172367991526600.log.
No Release selection or visual approval.

Rejected in match1798172791080564300. The 24 snapshots and ordered draw
inputs matched, but walk 1 at (266,202) changed from (204,86,73,255)
to (166,74,67,255). No independent or live claim. The interruption
alert fired, no child survived and the candidate server was stopped.
