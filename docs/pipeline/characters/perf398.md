# 398 | Concurrent sleeve folds and interior directors

Separate 392 derivative. Each sleeve sends the second face over the
existing ordered port to a panel worker. Reuse that worker's private
strip instance. Keep the two angle lookup tables and the second face's
immutable pattern and thickness per mounted sleeve. Each fold uses
current coordinates and directors. Each interior search uses current
walls, gauges and originals. Wait for both interior results before the
unchanged two-face seam passes. No change to the collision veto or pass
counts. Never reuse an outstanding transfer for another sleeve job.

A cold lane stays local. When the helper has not claimed a message by
the deadline, the sleeve worker finishes just the unclaimed face after
the local first face. A missed or stale ticket cannot publish. A claimed
job failure aborts the step. The real-time check rejects local fallbacks
and requires one helper per fold pair and per shell call.

Run node tools/acg-character/test398.cjs for cold, late, stale, successful,
overlapping and failed messages. The fixture passed, and both generated
worker wrappers parsed. measure398.py reserves the existing browser after
measure397.py. The supervised sequence builds perf398.py, runs test335.py
13 --398 and time342.py --398, verifies the temporary room on 19208 and
runs the mounted checks. It closes only its temporary server afterwards.
See checks398/status1798174880622424200.log. No adoption or speed claim.

24 native pairs had no changed pixels. live1798175722757626700
completed 66 steps at 3.25087 FPS, adding 18.093 s debt. Both fold
and interior counts reached 396 with no fallback. Wait totaled
295.21 ms. Join averaged 11.209 ms. The supervisor log lacks the
isolated timing totals, so no isolated speed claim. The temporary
server closed. No sustained pass.
