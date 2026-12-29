# Amemori 407 | Current-pose comparison

[Six live intervals](../../../Art/_incoming/astraArt18/fitting/review407_1798188046932347800/status.html) · [Receipts](../../../Art/_incoming/astraArt18/fitting/review407_1798188046932347800/progress.json) · [Harness](../../../tools/acg-character/perf407.py) · [Next study](perf411.md)

Keep [326](release326.md) selected. 405 is the working performance control. The same Chrome session on CDP 19383 loaded the original outfit and pack, 159 actions, 276 bones, 430 calls and 766,544 triangles. The viewport was 1160 × 820 at DPR 1. Each trial ran the climb at 1×, starting the interval after 96 fixed steps. The harness checks the camera at common simulation ticks, paired model, player and motion inputs, job counts, fallback, every elapsed step and every render. No cached poses or forced catch-up.

| Order | Player | Steps | FPS = physics Hz | P95 ms | Worst ms | Added debt s |
|---:|---:|---:|---:|---:|---:|---:|
|1|392|64|3.1824|336.80|349.98|18.036|
|2|405|68|3.3698|314.72|336.07|17.838|
|3|406|66|3.2592|327.15|335.84|18.060|
|4|406|66|3.2844|327.29|337.86|17.820|
|5|405|68|3.3645|332.79|343.27|17.960|
|6|392|64|3.1803|331.04|344.09|18.053|

405 averaged 3.3672 FPS versus 3.1814 for 392 and 3.2718 for 406. It led in each direction. Two runs per player on a shared machine give limited precision. All six failed the sustained target. Even with the fine sleeve and skirt passes removed from the cost model, the waist alone averaged over 48 ms per step on 405. The main-thread render stage took 7.32 and 7.17 ms. These intervals do not isolate GPU time.

The earlier native 24-pair receipts for all three players matched 326 in captured draw inputs, state and images. This comparison reused those records for context. It does not certify the complete motion catalog or screen visibility of known contacts.

For another run, verify the private players on 19202, 19215, 19216 and Release on 19136. Use python -B tools/acg-character/watch407.py 407 in a hidden process with exclusive use of the dedicated Chrome session. The printed folder contains status.html, progress.json, worker.log and pids.json. Do not restart until the previous worker and Node probe have exited.
