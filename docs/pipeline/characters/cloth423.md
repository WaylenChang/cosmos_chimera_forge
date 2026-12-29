# Amemori 423 shoulder attachment

[Local study](http://127.0.0.1:19235/) · [Watchdog](../../../Art/_incoming/astraArt18/fitting/review423_1798224659674480000/status.html) · [Evidence folders in run order](../../../Art/_incoming/astraArt18/fitting/review423_1798224659674480000/receipts.txt)

Build c4bfafe9 is a study from the verified 420 room. Release 326 is unchanged. Run python -B tools/acg-character/stage423.py to verify the served player and assets. Use --serve only if the room is stopped. The trials directory retains the other builds. The 30.035 FPS result belongs to bb3bbfba and does not qualify this build.

In 420 the solver described the moving attachment but the final sweep reconstructed the entire surface. The 423 worker binds the first 16 shoulder-edge samples on each wall to persistent triangle coordinates selected from the original cut. Each worker skins the cover before the step. The sleeve kernel receives those points in unused input space, spreads the root displacement and restores the seam after each contact pass. The shoulder rails orient the sweep with limited torque from the integrated cloth. The arm remains a geometric support. Friction is bounded by the normal correction and uses the relative substep travel. The free-tip material no longer switches on torso or arm inclination. The loose pleat response preserves the 420 accessory integrator.

Use seams423.json in each match folder for final skinned distance to the nearest shoulder triangle, relative motion against the entry triangle, front-to-back rail direction and adjacent cloth rotation four columns outward. Sampled outer vertices cannot certify continuous edge coverage, lining clearance or visual acceptance. The run entry in diag1798224527853265600 still had 65 sleeve-arm triangle hits. The four walking poses had none but material lengths are still distorted. Compare summary423.json and individual result.json records separately from timing415.json. The control is climb_move. No full catalog, Unity or adoption check.

## Completed review of c4bfafe9

[Recomputed records](../../../Art/_incoming/astraArt18/fitting/cloth423/recovery423.json) · [Recovery](../../../tools/acg-character/recover423.py) · [Last live interval](../../../Art/_incoming/astraArt18/fitting/cloth423/live1798225013162064600/timing415.json)

The original watchdog stopped after recording climb. The old 414 assertion expected 430 draws and 766,544 triangles. The two 419 inset rings add 22 and 20 strips of 18 quads, so the mounted climb has 432 draws and 768,056 triangles. Verified both rings, the matching player and GLB, original outfit and every live tick in the five original recordings. The climb check is opt-in for rooms with those rings. The original alarm and worker log remain intact.

| Motion | Poses | Sleeve / arm | Skirt / thigh | Wall flags | Max sleeve length error mm | FPS = Hz | p95 / worst ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Walk | 34 | 0 | 0 | 16,041 | 92.3 | 30.043 | 40.18 / 64.73 |
| Run | 24 | 324 | 0 | 30,221 | 260.5 | 30.023 | 39.84 / 44.73 |
| Get-up | 31 | 32 | 6 | 19,491 | 192.1 | 30.029 | 39.34 / 53.21 |
| Axe dash | 28 | 0 | 50 | 24,257 | 244.0 | 30.031 | 41.45 / 77.19 |
| Climb | 32 | 578 | 0 | 19,538 | 77.6 | 30.014 | 41.29 / 62.05 |

Each warm interval spans 601 consecutive current draws and steps over at least 20 s at 1×. The debt fell over each interval. Peak debt reached 335 ms during dash and initial debt reached 2.32 s during climb warm-up. The 149 sampled poses cover the five selected actions. Triangle intersections and wall orientation flags remain open. No full catalog or visual approval.
