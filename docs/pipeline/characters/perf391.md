# 391 | Sleeve blend and lining write

Separate 389 derivative on 19201. The sleeve uses the waist kernel's
premultiply order. Keep the complete skin influence key and an offset
into each current geometry. Copy the current outer world positions at
read time as before. Only the separate base is altered at the bridge.
At commit reuse the read positions, the existing gauge with loft and
the final director. Compute the lining's own world and inverse transform.
Keep the 326 path for paired controls.

Build with python -B tools/acg-character/perf391.py. node on test391.cjs
matched 93,480 position writes and the current outer coordinates across
ten poses and 46,790 unique blend evaluations. The test changes bones,
uses different inner and outer weights, crosses 4096 frames, mutates the
bridge base separately and includes zero directions.

measure391.py follows measure389.py. Log perf391/status1798173642029521200.log.
Require all four panels and both walls in each step. No adoption.

Rejected in match1798173889504676000. The snapshots and ordered draw
records matched. Run 4 at (266,202) differed by RGBA (0,0,0,-64).
The alert fired. No surviving Node child was found. Stopped the 391
server and retained the original pair and native delta. No live claim.
