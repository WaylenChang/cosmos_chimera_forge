# Amemori 414 | Current-step garment concurrency

[412 control](perf412.md) · [Open 414](http://127.0.0.1:19224/) · [Timing receipts](../../../Art/_incoming/astraArt18/fitting/perf414/timing1798193913905014700.json) · [Focused verification and live status](../../../Art/_incoming/astraArt18/fitting/review414_1798193924747118700/status.html) · [Selected 326](release326.md)

The 1× climb rose from 3.4191 to 3.7383 viewer renders and current physics steps per second (+9.34%). All four runs failed the 30 Hz target. Keep 414 local. Release 326 and rollback 324F remain unchanged.

## Build and scope

The served 412 control and an unchanged sibling rebuilt through [stage412.py](../../../tools/acg-character/stage412.py) matched player 2d97f4ca9f098d72c2da17d985776263134ff5322fe826e733d806737e1971ee. The original Amemori GLB is 5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1. The two derivatives keep the original Wasm binaries, meshes, materials, physical constants, ordered passes, moving body, both fabric walls, 120 Hz subdivisions, 30 Hz fixed clock and final overlays.

From the project root run `python -B tools/acg-character/stage414.py --stage` to stage or check the sibling. Start `python -B tools/acg-character/stage414.py --serve` only on free port 19224. Run it without options to verify the live redirect, player, model and motion inputs. The 412 room on 19222 must match its own builder. Keep the existing isolated Chrome session on CDP 19383 and serialize room tests.

## Scheduling

[413 builder](../../../tools/acg-character/stage413.py) produced 764c33bea1d0dcd2e8d76eb2145ecfccef3bc7d3e82a33276ae43ec097684faa.

* [Sleeves](../../../tools/acg-character/sleeve413.js) use the mounted reference identities for the two panels and their linings. Per step the two lanes read 1,652 forward and inverse matrix pairs for 18,696 vertices. Each worker reconstructs the outer position and runs the original write391 on both walls in a private shared attribute. The main thread publishes completed positions, retains support for local recovery and runs the original normals and bindings. The previous per-vertex matrix upload and two vector readbacks are gone.
* [Waist](../../../tools/acg-character/waist413.js) retains both independent histories, a private cloth instance and a private contact instance. The current bone products, bind transforms, source positions, previous and current hip fields and the exact timestep travel together. The worker uses the 412 functions for all cuts, returns packed slip and writes the 31,225 final material frames separately in their own multiplication order. A synchronous step can resume from position, velocity, previous target and relative slip. The worker reads a new checkpoint after a local step or owner change. A new active set rebuilds the mounted solvers. Attribute edits that signal their versions invalidate the fast path.
* One outstanding ticket protects each buffer. Only an unclaimed waist job can be reclaimed after 80 ms. A failed or stalled claimed write throws. The skirt panel workers retain the ordered buffer list until a retry, new mount or reordered batch changes it.

[413 diagnostic](../../../Art/_incoming/astraArt18/fitting/perf413/live1798193457385345600/result.json) reached 3.2126 FPS over 65 steps. Waiting for both sleeves averaged 53.50 ms. Advancing the waist before dispatching sleeves delayed the long jobs. Preserve the trial and its [nine native checks](../../../Art/_incoming/astraArt18/fitting/perf413/match1798193391968015900/entry.json). The idle 413 server was stopped.

[414 builder](../../../tools/acg-character/stage414.py) produced 9cdc5176da8afecded00d9f3195470ecf3a72bac17757c92e1e9f90aa892cbb1. An initial load exposed a helper variable outside its scope. The failed source is archived as perf414/failed-scope.js. The corrected player exposes availability through the owning finish function.

414 launches both sleeves first. After joining the current body it snapshots the waist and overlaps it with the independent chest upload. An aliased chest input forces collection first. On machines reporting at least eight logical processors, two separate helpers own the sleeve interiors. The three ring workers can then run the first ordered projection with the already staged 412 fit while sleeve jobs finish. A previous pressure event suppresses this extra work on the next step. Webbing queries run at most once after the chest raster is ready. Tubes, wall fitting, contact response, trim and hardware stay late.

Every pose still evaluates the actual current sleeve pressure. Any positive push invalidates the entire preview, clears the red envelope and forces the real fit and projection again. No integrator advances twice. The first ring works on solver scratch vectors. The live position attributes remain unchanged until validation. Other machines retain the normal ring schedule.

## Full-load timing

The [mirrored comparison](../../../tools/acg-character/timing414.py) verified the live inputs and read the same 1160 × 820, DPR 1 viewer, 276 bones, 159 mounted clips, matched camera, original outfit and pack, 430 draw calls and 766,544 triangles. Begin at tick 96. Each unprofiled wall interval spans at least 20 seconds and has one consecutive current tick per viewer paint. No precomputation, synthetic time, skipped simulation steps, or forced catch-up. These observations measure viewer paints, separate from display scanout.

| Trial | Receipt | Steps | FPS and Hz | Median ms | P95 ms | Worst ms | Added debt s |
|---|---|---:|---:|---:|---:|---:|---:|
| 412 | live1798193532976123200 | 69 | 3.4288 | 292.91 | 310.49 | 332.79 | 17.82 |
| 414 | live1798193728350602100 | 75 | 3.7483 | 264.85 | 289.84 | 303.81 | 17.52 |
| 414 | live1798193796675439300 | 75 | 3.7283 | 268.26 | 295.25 | 304.59 | 17.67 |
| 412 | live1798193854958217100 | 69 | 3.4095 | 294.36 | 307.23 | 342.22 | 17.96 |

All 150 measured 414 steps used both sleeves, one remote waist evaluation, three resident panel lists and the provisional ring. No sleeve pressure, missed job, lane fallback or stall occurred in these windows. Each tick checked the moving 53,304-triangle thigh hierarchy and completed 45 wall jobs. Do not extrapolate the speed gain to loaded actions. Both versions still accumulate substantial debt. Two pairs give limited precision.

The mean interval remains about 267.5 ms versus 33.33 ms. Each concurrent sleeve now takes approximately 132 ms on average including its final output. The two waits together cost 7.53 and 11.01 ms per tick on the main thread. Panel wall work alone averages around 24 ms after pressure. Overlap improved throughput while increasing individual worker durations. Re-measure the fine sleeve work and the remaining ordered post-contact work before adding more parallel jobs. Phase boundaries changed between versions. The 414 lowerStart413 counter includes sleeve preparation and the 414 skirt timer includes part of the early ring. Avoid summing overlapping phases or inferring a faster kernel from the shortened waist timer.

Run `python -B tools/acg-character/timing414.py` for fresh intervals or append the four receipt names above in order for an offline timing audit with both servers live.

## Physical and visual evidence

The [deep entry check](../../../Art/_incoming/astraArt18/fitting/perf414/match1798193679492304700/entry.json) advanced eight ticks after the initial sample, measuring nine dressed pairs in about 48.6 seconds including mount and capture. All ordered draw records, pose and geometry snapshots, raw frame hashes and 560 × 650 images matched the instrumented reference in a single document. Inspect [entry](../../../Art/_incoming/astraArt18/fitting/perf414/match1798193679492304700/frame0.png), [pressure release](../../../Art/_incoming/astraArt18/fitting/perf414/match1798193679492304700/frame4.png) and [loaded bend](../../../Art/_incoming/astraArt18/fitting/perf414/match1798193679492304700/frame8.png). This isolates scheduling from load order. Keep the prior independent draw-order variation, thigh crossings and wall warnings open.

From tools/acg-character run `node test412.cjs`, `python -B test412.py`, `node test413.cjs` and `node test414.cjs`. They cover conditional publication, rejection, the watchdog failure path with mocked desktop notification, 37,392 sleeve writes, checkpoint shape and 12 synthetic waist poses against 412. The waist test exercises an unclaimed timeout, handoff to local integration and back, pause, reset, changed visibility, a skin edit and singular rejection. Five real worker completions and one forced unclaimed job were observed. These fixtures do not establish full player transport or wardrobe behavior.

[Background checks](../../../tools/acg-character/perf414.py) compare all 188 scheduled samples of deep flexion, get-up, climb, mining and axe dash with the matched deferred 412 receipts. Use each focus folder's versus412.json for the comparison. The older changes files use the direct 326 archive and have a known mining route difference. Report independent JPEG differences separately. The queue then checks 24 native pairs and a continuous 36-pose climb history across wrap with two local waist steps. Use the [job page](../../../Art/_incoming/astraArt18/fitting/review414_1798193924747118700/status.html) and [worker log](../../../Art/_incoming/astraArt18/fitting/review414_1798193924747118700/worker.log) for completion, timing and failures. The watchdog writes alarm.txt and requests a desktop alert on failure, incomplete exit or eight minutes without progress. Check remaining children before retrying `python -B tools/acg-character/watch407.py 414`.

No claim of complete visual approval, independent pixel equality, uninterrupted contact clearance, alternate outfits, pack remounts, full catalog coverage, game export or adoption.

## Completed 414 checks

The [61-step entry](../../../Art/_incoming/astraArt18/fitting/perf414/focus414_1798193938305703300/versus412.json) and [127 other steps](../../../Art/_incoming/astraArt18/fitting/perf414/focus414_1798194051171691200/versus412.json) took 111.4 and 178.1 seconds. All 188 waist jobs completed remotely. All recorded physical fields and pressure decisions matched the deferred 412 control. Of 117 provisional ring evaluations, 110 were accepted and seven discarded. Pressure required the actual fit on 71 steps. Independently mounted JPEG sheets differed by 0, 357, 213, 222 and 87 pixels in the scheduled action order.

The [native gate](../../../Art/_incoming/astraArt18/fitting/perf414/match1798194230873747800/native-deltas.json) stopped the job. All 24 same-document snapshots and ordered draw records matched. Walk step 1 differed at (266, 202), from RGBA (166, 74, 67, 255) to (204, 86, 73, 255). The archived 412 pair both had the latter value and 399 showed the same change. The cause is unresolved. Comparing the 24 candidate images across independent 412 and 414 mounts gave 132 changed pixels and identical pose snapshots. Walk step 1 had the same 441 submissions with 69 order differences.

The [first separate wrap check](../../../Art/_incoming/astraArt18/fitting/perf414/match1798194861244145500/wrap414.json) matched all 36 snapshots but reclaimed every waist job. Yielding only in 414 changed the bone inputs on steps 1–35. The [matched schedule](../../../Art/_incoming/astraArt18/fitting/perf414/match1798194910108441000/matched-yield-wrap414.json) allowed both rooms to service browser events before each controlled tick, with 300 ms on samples 0 and 1 and a zero-delay timer thereafter. Both advanced 35 ticks from the initial pose in 51.0 seconds combined. All 36 snapshots matched. The 414 waist ran locally on steps 28–29, restored the worker on 30 and wrapped on 31 with all 33 expected remote steps completed. This is a fixed-time diagnostic. The original failed job is preserved. Neither the zero-pixel gate nor 30 Hz passed.
