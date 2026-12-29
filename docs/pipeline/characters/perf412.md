# Amemori 412 | Current-pose skirt fitting

[411 trial](perf411.md) · [412 status and receipts](../../../Art/_incoming/astraArt18/fitting/review412_1798191669908659900/status.html) · [Local experiment](http://127.0.0.1:19222/) · [Selected 326](release326.md)

The full-load climb reached **3.4441 FPS** against **3.3688 FPS** for 405. The 30 Hz target and independent pixel equality remain open. Keep 326 selected.

## Why 411 stopped

The [completed 411 queue](../../../Art/_incoming/astraArt18/fitting/review411_1798189105056239200/worker.log) used player 8d5f2a2fff358c64ebd33e07b60ecda7a17296b390c7017e7f39c6863f8356e2. Its warmed 1× climb completed 20 renders and 20 physics ticks in 20.81 s. It reached 0.9618 FPS and 0.0321× simulation speed. Debt rose 20.146 s. The median interval was 1045.36 ms and P95 was 1059.20 ms. Worker wait averaged 428.53 ms per tick and the lower solve reported 446.36 ms. These intervals can overlap and include scheduling.

| Action | Poses | Sleeve retries | Lower retries | Newly flagged pose and part combinations | Largest increase in wall warnings |
|---|---:|---:|---:|---:|---|
| chr_pet_s | 61 | 122 | 53 | 11 | Knife_pleat039 at 2, 4 to 8 |
| chr_getup | 31 | 62 | 20 | 23 | Knife_pleat040 at 7, 0 to 11 |
| chr_climb_move | 32 | 64 | 2 | 0 | None |
| chr_mine_pick | 36 | 72 | 0 | 1 | Prayer_slip at 32, 0 to 2 |
| chr_atk_axe_1h_dash | 28 | 56 | 0 | 0 | None |

All 376 sleeve jobs triggered the strain veto. The lower branch retried 75 of 188 poses. Arm and thigh hit identities stayed unchanged. Even the clean control increased peak red-skirt extension from 22.76 to 82.45 mm. Get-up increased from 78.41 to 222.49 mm. Keep the veto, preserve the GPU trial and exclude it from adoption. See [deep flexion](../../../Art/_incoming/astraArt18/fitting/perf411/focus411_1798189118030185000/review.json) and [other four actions](../../../Art/_incoming/astraArt18/fitting/perf411/focus411_1798189423324672000/review.json).

## Schedule and invariants

The 405 live control rebuilt from the pinned 326 source and existing kernels with hash 81abfe6cebb913d2a42fee322129ea6953ab8ae8a8d99cf48c510f42219271c3. The profile in perf405/live1798191234251608500 showed idle time at the sleeve join. The instrumented pressure probe in perf405/live1798191334059901800 recorded zero pushes for 48 climb observations. Neither run is timing evidence.

[412 builder](../../../tools/acg-character/stage412.py) produces player 2d97f4ca9f098d72c2da17d985776263134ff5322fe826e733d806737e1971ee. A simultaneously mounted pair of transport and visible cuts shares a single frame table for the same target. Each tick still recomputes the transforms and inverses. Both cuts keep independent dynamics. There is no packed inverse or approximation.

[Leg fit](../../../tools/acg-character/fit412.js) starts after early ornament work while sleeve jobs are active. The current red, outer and apron positions are fitted into private attributes in layer order. The actual sleeve pressure loop always runs after the join. One push anywhere discards all pending fits, clears the red lining envelope and repeats the ordinary fitting pass after applying pressure. No integrator runs twice. The original route remains available without a snapshot, on the reference path, or with trace318. Checks cover the original mount, geometry ownership, attribute version, dirty flag and one-time publication. The experiment keeps all mesh detail, both walls, every ordered constraint pass, 120 Hz cloth subdivisions, late hardware and the original presentation clock.

## Verification

[Deep flexion](../../../Art/_incoming/astraArt18/fitting/perf412/focus412_1798191539481237500/audit.json) advanced and measured 61 samples including the clamped endpoint in 113.31 s. Steps 0–3 and 55–60 exercised pressure rollback, with 38,127 positive pushes across 10 steps. The other 51 used the staged fit. All measured fields except elapsed timing matched the archived 326 rows. Existing peaks of 82 thigh hits and 356 wall warnings persist. The 288 px JPEG tiles in the [dressed sheet](../../../Art/_incoming/astraArt18/fitting/perf412/focus412_1798191539481237500/111.jpg) differ from the archive at 7,166 decoded pixels, maximum channel difference 35.

[Paired native capture](../../../Art/_incoming/astraArt18/fitting/perf412/match1798191672851025700/native-deltas.json) matched all 24 draw records, poses and 560 × 650 images in the instrumented same-document comparison. [Independent replay](../../../Art/_incoming/astraArt18/fitting/perf412/match1798191773222286700/delta-match1798160484936589300.json) matched 24 snapshots including bones, loads and visible geometry with the unmodified archived 326 replay. The eight resampled 320 × 320 images differed at 86 pixels, maximum channel difference 7. Keep these results separate.

## Full-step comparisons and control mismatch

The [remaining focused run](../../../Art/_incoming/astraArt18/fitting/perf412/focus412_1798192057349059100/review.json) advanced and measured 127 poses in 177.28 seconds. Together with deep flexion, the five complete actions covered 188 scheduled poses in 290.59 s. Every timing in this section includes diagnostic overhead. The full 159-action catalog was not run.

The first [archive audit](../../../Art/_incoming/astraArt18/fitting/verify412_1798191951519391200/worker.log) failed and its alert was acknowledged. Mining differed on 36 sleeve samples and 24 lower-panel samples. Three new pose and part warnings against the direct archive involved Prayer_slip at 30 and 35, and Front_banner at 33. Keep that failure and the original [differences](../../../Art/_incoming/astraArt18/fitting/perf412/focus412_1798192057349059100/changes103.json). The other four actions matched the archive across every recorded measurement except time spent running the probe.

The two routes already differ in 326. The archive calls fitFrame directly. The fixed player sets defer96. The direct bend code excludes shoulder easing for mining. The deferred body path can start without that exclusion. See [the historical removal](../../../tools/acg-character/cloth156.py) and the actual served player. No action-specific logic was added to 412. The comparison below reproduces the route dependence without attributing all downstream differences to a single line.

A fresh [405 deferred replay](../../../Art/_incoming/astraArt18/fitting/perf405/mine412_deferred_1798192284688221600/served.json) took 54.42 s. The [Release 326 deferred replay](../../../Art/_incoming/astraArt18/fitting/release-326/mine412_deferred_1798192339155730100/served.json) took 103.41 s. All 36 sets of bone matrices and non-timing measures matched between these two controls. All 36 sets of shared physical measurements matched 412. The [matched audit](../../../Art/_incoming/astraArt18/fitting/perf412/focus412_1798192057349059100/matched.json) checks the exact player and model hashes, catalog, mount and per-step fields. Comparing 411 mining with this deferred 326 reference still shows a new Prayer_slip flag at step 32. The same control also has three warnings at step 33, so the archived mining warning peak alone cannot determine quality.

| Action | Measured poses | Private fit used | Pressure recomputations | Differing recorded physics steps vs matched control | Differing decoded JPEG pixels |
|---|---:|---:|---:|---:|---:|
| chr_pet_s | 61 | 51 | 10 | 0 | 7,166 |
| chr_getup | 31 | 22 | 9 | 0 | 5,415 |
| chr_climb_move | 32 | 32 | 0 | 0 | 0 |
| chr_mine_pick | 36 | 12 | 24 | 0 | 191 |
| chr_atk_axe_1h_dash | 28 | 0 | 28 | 0 | 0 |

The loaded entry, recovery and axe actions expose wasted work on 71 of 188 samples. No speedup on these actions is inferred from the climb. A future scheduler could decline early fitting when the last pressure check required recomputation, while still applying full current pressure and exact fitting every tick. Keep the original motion and solver unchanged.

## Independent rendering and route controls

[412 on the direct mining path](../../../Art/_incoming/astraArt18/fitting/perf412/mine412_direct_1798192525986048600/served.json) reproduced all 36 archived physical records in 73.03 seconds. The bone matrices matched the deferred controls. This confirms that the observed mining difference follows the choice of playback path. Reproduce with python -B tools/acg-character/mine412.py 412-direct-36.

[Independent 326 and 412 deep-entry captures](../../../Art/_incoming/astraArt18/fitting/perf412/match1798192500933081800/deep.json) took 64.5 seconds. The nine 560 × 650 frames covered steps 0–8, including pressure rollback and normal publication. Pose, load and visible geometry hashes matched. The complete ordered draw check failed. Per frame all 441 submissions matched with multiplicity after resolving traversal indices, but [72 changed order](../../../Art/_incoming/astraArt18/fitting/perf412/match1798192500933081800/order.json), including 58 Silk_lock instances. There were 116 changed pixels in total, maximum channel difference 14. Preserve this failure independently of geometry and timing.

[Repeating 326 alone](../../../Art/_incoming/astraArt18/fitting/release-326/match1798192684437003100/repeat412.json) also changed the order of 73 submissions per frame and 18 pixels in total. This establishes variation across fresh mounts, without explaining every 412 pixel. In a [single-document deep-entry comparison](../../../Art/_incoming/astraArt18/fitting/perf412/match1798192625501674900/entry.json), all nine ordered submission lists, states and native images matched pairwise. Reproduce this diagnostic with python -B tools/acg-character/paired412.py. It isolates the solver schedule from loading order. Independent pixel equality remains open. No new version is selected.

## Sustained 1× playback

The original outfit and pack, 276 bones, 159 mounted clips, matched camera, 1160 × 820 viewport at DPR 1, 430 render calls and 766,544 triangles were checked in one existing Chrome session on CDP 19383. Begin after 96 completed ticks. Count only consecutive current poses and actual viewer paints. No profiler, stored poses, forced catch-up or rescaling of time was used. These are viewer render counts, independent of display scanout. [Raw timing summary](../../../Art/_incoming/astraArt18/fitting/review412_1798191669908659900/progress.json) and [per-stage diagnostics](../../../Art/_incoming/astraArt18/fitting/review412_1798191669908659900/worker.log) cover both orders.

| Trial | Player | Steps | FPS and Hz | Median ms | P95 ms | Worst ms | Debt s, start → end |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | 405 | 68 | 3.3769 | 295.07 | 336.05 | 359.63 | 28.886 → 46.739 |
| 2 | 412 | 69 | 3.4216 | 294.94 | 314.08 | 317.01 | 28.277 → 46.083 |
| 3 | 412 | 70 | 3.4666 | 289.45 | 305.64 | 310.38 | 28.271 → 46.113 |
| 4 | 405 | 68 | 3.3607 | 298.03 | 315.69 | 320.58 | 29.332 → 47.283 |

412 averaged 3.4441 FPS and 3.4441 current physics Hz against 3.3688 for 405. It led both orders by 2.23% on average. The two pairs provide limited precision on this shared machine. The 411 rate is from a separate session. All intervals failed the 30 Hz target. The 412 simulation ran at 0.1148× and added 17.81 and 17.84 seconds of debt. The 139 measured 412 steps all accepted their private fit after zero positive pushes. Each shared 26,670 frame rows, completed two sleeve solves, checked 53,304 thigh triangles in the moving body hierarchy and retained all 45 lower-panel jobs. No sleeve, skin or panel fallback was counted in the measured windows.

| Main-thread phase, mean ms per tick across the two intervals | 405 | 412 |
|---|---:|---:|
| Waist setup and dynamics | 48.68 | 45.85 |
| Early leg fit | 0 | 9.34 |
| Actual blocking wait on sleeves | 7.71 | 2.93 |
| Leg fit and normals after pressure | 11.04 | 1.89 |
| Remaining skirt phase including late fit, excluding concurrent ray timing | 66.41 | 58.59 |
| Main-thread render call | 7.50 | 7.24 |
| Complete interval | 296.84 | 290.37 |

These rows are diagnostic and overlap. The two concurrent sleeve jobs sum to 221.45 ms per tick on 412. Further hiding the remaining 2.93 ms of blocking wait cannot close a roughly 257 ms gap. Waist processing, sleeve preparation (38.96 ms), and the skirt phase each exceed the entire 33.33 ms budget. The next architectural test should measure current-pose material transforms, both independent sleeve solves and skirt fitting in contiguous solver memory through contact and final publication. Preserve the exact pass order, material paths, arm and thigh vetoes and native draw checks. Reintroduce a GPU branch only with end-to-end measurements that include synchronization, presentation and rejected proposals.

## Recovery

Use python -B tools/acg-character/stage412.py --stage to materialize or verify the sibling. Use --serve on a free port 19222, then run without arguments to verify the local redirect, player, models and motion resources. Use the original dedicated browser on CDP 19383. Run node tools/acg-character/test412.cjs and python -B tools/acg-character/test412.py for private fit, receipt and watchdog tests.

Run python -B tools/acg-character/focus412.py for the priority window. The supervised follow-up is python -B tools/acg-character/watch407.py 412 with verified 405 and 326 rooms. The watchdog records worker identity, refreshes status.html, and writes an alarm and requests a Windows alert on failure, incomplete exit or eight minutes of inactivity. Run only one browser job. Inspect surviving children before recovery. The [full field audit](../../../tools/acg-character/audit412.py) checks completed folders. Use python -B tools/acg-character/mine412.py 405-defer-36 326-defer-36 for a new mining comparison. Run python -B tools/acg-character/audit412.py --mining-control mine412_deferred_1798192339155730100 to reproduce the actual matched result. Without this option, the audit is expected to fail on the direct archive. The [chained audit](../../../tools/acg-character/finish412.py) takes the review412 folder as an argument and waits for a successful predecessor exit. The [first failure page](../../../Art/_incoming/astraArt18/fitting/verify412_1798191951519391200/status.html) preserves the original archive gate. The revised chain explicitly replays mining in 326 with the live schedule. The [independent native entry check](../../../tools/acg-character/deep412.py) requires both rooms.

No full catalog, uninterrupted contact certificate, alternate outfit, pack remount, transport controls, hidden-tab recovery, game export or adoption is claimed. Release 326 and rollback 324F remain unchanged.
