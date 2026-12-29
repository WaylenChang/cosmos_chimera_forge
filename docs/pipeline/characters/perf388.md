# 388 | Pixel contribution diagnostic

control388.py traces 326 and 380 in one instrumented 380 tab after
measure387.py. The observer reads the raw pixel at (266,202) after each
submission on run 4 and walk 1. Record changes in resolved color with
the responsible mesh, material, depth state, model-view and bind matrices.
An occluded draw or an unchanged resolved color is not a color transition.
Per-draw readback changes GPU synchronization. Do not use these timings
or renders for adoption. See perf380/status1798173165845698400.log.

match1798173569372700000 showed identical color contributions. Run 4
changed at submission 67 (Silk_lock008, Mulberry) from transparent to
47,32,48,191. Walk 1 changed first at 114 (Bedroll002, Chestnut), then
at 131 (Lacquer_braid, Vermilion) to 204,86,73,255. The PNGs matched.
This narrows the material scope for further investigation but does not
explain or invalidate the preserved native failures.
