# Amemori 813B · weapon contacts and stopping

[Original viewer](http://127.0.0.1:19655/) · [812F control](motion812.md) · [Selected fitting release](release326.md) · [Local progress](../../../Art/_incoming/motion813/813b/timing/review.log)

Open the third tab for 大劍架勢與撥擋, 軍旗衝刺, 雙持輪斬落地, 重錘側翻 and 持武煞停. Direct motion choices and existing combinations remain available. The room starts on the equipped greatsword walk with the original hair, clothing, equipment and pack. This is a local motion and performance candidate. No selection, save, shared design sheet, gameplay hit rule, Unity asset or Release changed.

## Scope and control

The [builder](../../../tools/acg-character/motion813_stage.py) reads the 812F manifest and verifies the player with prefix b5fd3cab and the model with prefix 773f7cc1. The 813B player starts with 4d2c6929 and its model with 509e232e. [Assembly](../../../tools/acg-character/motion813_pack.py) consumes four disjoint [sets of native keys](../../../Art/_incoming/motion813/813b/trial.json). [Verification](../../../Art/_incoming/motion813/813b/verified.json) reopens 857 clips. Ten revisions cover 2,046 native keys and retain their authored times and events. The other 847 retain their channel values. A separate sleeve calibration is available in the room.

## Weapon revisions

- [Greatsword](../../../Art/_incoming/motion813/sword/README.md) turns the broad face toward the threat. The rear leg takes the load and both wrists keep the walk grip, including palm orientation. The four defense contacts retain an axis parallel to the animated chest plane. The midpoint remains about 298 mm above the sternum in the forward view. That is a projected height. The chest-frame offsets are measured separately. See [front and side](../../../Art/_incoming/motion813/sword/compare.jpg) and [coordinates](../../../Art/_incoming/motion813/sword/audit.json). The offset in the upper chest frame remains 220–346 mm lateral and 462–537 mm in height, depending on the pose. At guard entry, the peak adjacent left wrist change rises from 5.62° to 7.74°. A rear wrist about 725 mm from the midpoint would need at least 588 mm of arm reach in these poses. Available reach is about 372 mm. No bone, handle or blade was lengthened or shortened. The earlier forward-pointing trial centers only in projection and stays excluded. Check the initial left wrist turn and the face silhouette in the dressed view.
- [Banner](../../../Art/_incoming/motion813/banner/trial.json) delays the torso drive into contact. The final four one-frame speeds are 17.005, 23.637, 29.454 and 31.230 m/s, followed by 24.402 m/s. The fastest interval is 31–32. The hit pose, supporting leg and opposite lead foot remain intact. [Skin checks](../../../Art/_incoming/motion813/banner/skin.json) cover 65 paired samples from 24 to 40 at 120 Hz.
- [Left wheel landing](../../../Art/_incoming/motion813/wheel/metrics.json) changes the left upper arm in the long and short full takes and their finish segments. The start and loop segments remain unchanged. The final four left-hand approach speeds rise from 17.91 to 20.69 m/s on the long take and 12.31 to 15.44 on the short take. The last 1/120 second and contact at tick 45 stay intact. [Paired checks](../../../Art/_incoming/motion813/wheel/skin.json) cover 58 samples across both versions.
- [Hammer roll](../../../Art/_incoming/motion813/hammer/skin.json) checks ticks 17–43 at every 120 Hz key. The original integer screen missed shaft contact with the left leg at 26.25 and 26.50. The 105 paired samples show no remaining crossing. The peak single-key arm angle drops from 18.24° to 5.13° and the head's peak speed decreases from 11.77 to 7.00 m/s. The leg, trunk, time axis and grip stay unchanged.

These body and weapon samples exclude continuous collision between keys. They do not establish cloth, finger, prop, alternate gear or pack clearance. The numerical improvements do not certify visual approval.

## Stopping

The [mixer](../../../tools/acg-character/motion813_stop.py) handles a matching equipped walk or run into ready or crouch. It selects a support foot from current height and travel, brings the free leg in first and solves the knees against the moving hips. It retains the original gait clock, does not insert a clip and removes temporary corrections before the next pose. The transition lasts 0.340–0.573 seconds depending on step length. The extra time can delay the next selection during a blend.

[Offline comparison](../../../Art/_incoming/motion813/stop/README.md) spans 1,236 motion interruptions. The first four ticks of support have less than 0.001 mm measured drift. No tested interval shows both near-ground ankles travelling more than 5 mm at once. Total near-ground ankle travel per stop decreases from about 455 to 38 mm. Some single-foot slip remains. Peak ankle third differences rise in 952 cases, peak ankle displacement in 416 and peak knee displacement in 386. Review the braking foot through lift and recovery. An ankle is a proxy for the loaded sole.

In the [dressed 813B replay](../../../Art/_incoming/motion813/813b/braking.json) the same actor carries the same weapon at every live interruption. The simulation clock advances through every step under diagnostic control. These four comparisons use a near-ground ankle threshold below 155 mm on both ends. The offline replay uses 154 mm. The support side in 812F is the side selected in the trial. The vertical movement is excluded from the distances below. In the first case the [incoming swing](../../../Art/_incoming/motion813/813b/check-1798380678440/adv_sword_2h_idle-4-3.jpg) and [support release](../../../Art/_incoming/motion813/813b/check-1798380678440/adv_sword_2h_idle-12-4.jpg) precede the [resting pose](../../../Art/_incoming/motion813/813b/check-1798380678440/adv_sword_2h_idle-22-5.jpg). The feet overlap in projection on entry. The minimum 3D ankle separation in this particular transition is 288 mm. The boot surfaces have not been measured.

| Greatsword interruption | First four ticks of support in 812F → 813B, mm | Total near-ground travel, mm | Simultaneous slips above 5 mm |
|---|---:|---:|---:|
| Run 27 to idle | 173.83 → <0.001 | 596.04 → 52.60 | 3 → 0 |
| Walk 18 to crouch | 73.80 → <0.001 | 233.87 → 36.74 | 2 → 0 |
| Run 19 to crouch | 208.56 → <0.001 | 261.47 → 34.67 | 0 → 0 |
| Walk 25 to idle | 115.32 → <0.001 | 750.21 → 39.55 | 7 → 0 |

## Physics and playback

The [grid build](../../../tools/acg-character/motion813_kernel.py) uses the 801 source used by 812F. It computes invariant lengths, cut dimensions and blend weights on initialization. The waist checks four indices and four weights before using the same frame and inverse for matching paired vertices within the same tick. Each point still uses its own position. The warm-up actor never supplies playback state. The frame clock, support order, collision checks, integrator, number of iterations, material topology and detail remain in place. [Playback changes](../../../tools/acg-character/motion813_perf.py) load the holder material and bind a reach interpolant during startup. The first 813 scheduling trial woke ahead of the deadline. [813B](../../../tools/acg-character/motion813_pulse.py) replaces it with a sleeping worker that receives the exact requested wall deadline, uses an atomic wait, and posts a generation number. The original fixed clock rechecks every signal. Invalidated requests cannot consume steps. The worker holds no garment, mesh, animation or future pose. A missing sleeper falls back to the existing timer. Late frames never skip a solve.

[Paused walk comparison](../../../Art/_incoming/motion813/813b/parity.json) matches 812F on all 37 bone and named position hashes, 439 visible meshes per tick and matching body and worker counters. All 37 raw order hashes differ. Hair traversal order can differ between remounts. This is geometry evidence on the control. Pixel and whole-catalog parity remain untested.

[First integrated comparison](../../../Art/_incoming/motion813/813/timing/review.json) uses new uncached pages in the same dedicated Chrome process, 1160 × 820 at scale 1 and actual dressed 1× playback. Each full cold window starts at the zero pose submission and measures 726 subsequent intervals. Warm windows cover ticks 96–726. Load time is separate. Every interval needs an increment in paint, body and all three workers. Keep the original 20 second minimum, 30 to below 30.09 FPS, less than one tick of debt at both endpoints, at most 1 ms of growth and zero worker errors. Report gaps above two ticks (66.67 ms) separately. A zero count would still allow visibly uneven delivery. The viewer measures render submissions. Monitor scanout is unmeasured.

[First grid probe](../../../Art/_incoming/motion813/813p/check-1798379687833/summary.json) and [first scheduling probe](../../../Art/_incoming/motion813/813q/check-1798379870672/summary.json) measured 24.66 and 21.48 FPS respectively during other processing. They include diagnostic worker counters and remain failed trials. A host snapshot near the first probe measured 98 percent CPU utilization. No unrelated process was stopped or reprioritized. Per-run host samples cannot identify the cause of an individual late frame.

The original 813 player measured 24 gaps over two ticks across 5,082 live intervals. Only the equipped stop passed both rate and endpoint tests. The same-browser comparison ran the paired course on 812F before 813 and the continuous walk in reverse order. With paired weapons, 812F reached 30.0112 FPS with a worst gap of 109.835 ms against 813's 29.9991 FPS and 132.470 ms. In walking, 813 reached 30.0054 FPS with a worst gap of 101.740 ms against 812F's 29.8928 FPS and 258.885 ms. These mixed results and differences in host load do not support a general performance claim.

### 813B measurements

[Timing receipts](../../../Art/_incoming/motion813/813b/timing/review.json) and [independent checks](../../../Art/_incoming/motion813/813b/evidence.json) show 5,082 ordered intervals, 4,784 alarm deliveries, zero timer fallbacks and zero solver errors. Four of seven tests pass both rate and endpoint checks. Every first interval exceeds two ticks. Fifteen gaps exceed two ticks overall, including six after tick 96. No test passes all checks. Host load differs between runs.

| Sequence | Load s | Cold FPS | Warm FPS | First ms | P95 ms | Worst ms | Gaps above two ticks | Peak / end debt ms | Median host CPU % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Greatsword walk | 6.98 | 29.99919 | 30.00066 | 99.65 | 40.42 | 99.65 | 1 | 144.65 / 0.720 | 50.9 |
| 雙持閃避與衝刺 | 6.99 | 30.00375 | 30.00143 | 87.06 | 38.40 | 87.06 | 2 | 136.89 / 0.975 | 47.9 |
| 重錘側翻 | 6.56 | 30.00221 | 30.00734 | 84.93 | 39.61 | 84.93 | 1 | 147.30 / 0.490 | 48.5 |
| 軍旗衝刺 | 6.92 | 29.75006 | 29.71819 | 85.19 | 40.87 | 169.30 | 4 | 129.40 / 128.110 | 54.4 |
| 大劍架勢與撥擋 | 6.61 | 30.00157 | 30.01832 | 86.15 | 41.40 | 154.89 | 3 | 201.17 / 0.845 | 51.4 |
| 雙持輪斬落地 | 6.88 | 30.01281 | 30.01032 | 134.01 | 39.73 | 134.01 | 1 | 168.87 / 0.380 | 50.8 |
| 持武煞停 | 6.67 | 30.00402 | 29.99905 | 108.40 | 38.92 | 151.24 | 3 | 163.94 / 0.760 | 48.4 |

On the first tick of all seven runs the work from tick dispatch to sample completion occupies 39.7 to 46.2 ms. The banner at tick 725 spends 140.9 ms from the end of the sample to entering the renderer. The same interval on the sword at tick 455 is 140.2 ms. These times include scheduling and completion notification. They cannot isolate the cost of a single worker. The [short profiling run](../../../Art/_incoming/motion813/813b/check-1798380766285/summary.json) is excluded from the timing screen.

### 813C follow-up

[Binding change](../../../tools/acg-character/motion813_bind.py) exercises a second set of fresh garment bindings on the existing disposable actor after 13 samples. All 32 preparation samples remain. The disposable lanes close through the original ownership checks. The live actor starts from its own new geometry and solver memory at tick zero. The load overlay releases the layout lock before the first render in the same callback. The timer, animations and numerical kernels match 813B. The player starts with 87976231 and the model with 1ec5df69. See [channel verification](../../../Art/_incoming/motion813/813c/verified.json). The [158-tick pilot](../../../Art/_incoming/motion813/813c/check-1798380860311/summary.json) had a first interval of 65.895 ms. Its duration is insufficient for a rate pass.

| Sequence | Load s | Cold FPS | Warm FPS | First ms | P95 ms | Worst ms | Gaps above two ticks | Peak / end debt ms | Median host CPU % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Greatsword walk | 7.17 | 30.00623 | 30.01311 | 70.98 | 38.04 | 70.98 | 1 | 43.35 / 0.405 | 50.0 |
| 雙持閃避與衝刺 | 7.33 | 29.99789 | 30.01335 | 86.14 | 38.53 | 86.14 | 2 | 145.42 / 1.510 | 53.0 |
| 重錘側翻 | 6.99 | 29.56425 | 29.49290 | 48.16 | 40.77 | 988.06 | 4 | 1007.64 / 364.925 | 49.1 |
| 軍旗衝刺 | 8.14 | 29.99471 | 30.00401 | 81.65 | 43.61 | 82.15 | 2 | 137.56 / 1.830 | 45.1 |
| 大劍架勢與撥擋 | 8.10 | 29.99870 | 29.99894 | 84.80 | 42.79 | 84.80 | 1 | 94.06 / 0.945 | 41.3 |
| 雙持輪斬落地 | 7.69 | 29.99230 | 29.99898 | 78.82 | 43.31 | 88.80 | 2 | 96.48 / 1.760 | 45.3 |
| 持武煞停 | 7.66 | 30.00017 | 30.00193 | 77.52 | 43.14 | 77.52 | 2 | 99.35 / 0.345 | 41.2 |

[813C timing](../../../Art/_incoming/motion813/813c/timing/review.json) and [interval breakdown](../../../Art/_incoming/motion813/813c/evidence.json) show 14 gaps above two ticks. Only two tests pass both rate windows. The 988.055 ms hammer gap occurred at tick 546 on a return to idle. About 952.63 ms elapsed between sample completion and render entry. Another delay came at tick 713 during the roll. Peak debt exceeded a second. Four [matched interruptions](../../../Art/_incoming/motion813/813c/braking.json) retain the 813B support results to the displayed precision. This variant remains a failed performance study.

### 813D completion handling

The [player](../../../Art/_incoming/motion813/813d/verified.json) starts with 07d9e4e1 and the model with f6cdf2c0. It keeps 813C's load path. The [change](../../../tools/acg-character/motion813_deliver.py) lets the completion of a new simulation tick request its own render if the prior submission occurred after the latest browser animation callback. A completion must still own the current actor and current pending task. Hidden pages and stale requests are excluded. The physics clock never advances on a completion alone. A delayed browser can composite fewer frames than the player submits.

[Ownership test](../../../tools/acg-character/motion813_signals.cjs) runs the installed completion handler with controlled promises. When two distinct tasks finish between animation callbacks, 813C submits only the first immediately. 813D submits both, once each. The test also checks an old completion delivered after a synchronous commit, an invisible tab and a replaced actor. This establishes a scheduling dependency. It does not establish why the browser stalled during the 813C hammer run.

The [813D control](../../../Art/_incoming/motion813/813d/parity.json) again matches 37 of 37 named vertex and bone hashes against 812F. Raw traversal order still differs. At all ten [diagnostic endpoints](../../../Art/_incoming/motion813/813d/check-1798381224496/poses.json), eight tracked joint positions agree with [813B](../../../Art/_incoming/motion813/813b/check-1798380408106/poses.json) to within 0.001 mm per component. This comparison concerns the skeleton only.

| Sequence | Load s | Cold FPS | Warm FPS | First ms | P95 ms | Worst ms | Gaps above two ticks | Peak / end debt ms | Median host CPU % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Greatsword walk | 7.26 | 29.99751 | 29.99466 | 75.15 | 43.25 | 75.15 | 1 | 42.71 / 5.020 | 38.3 |
| 雙持閃避與衝刺 | 7.64 | 29.99095 | 29.99204 | 71.19 | 41.52 | 75.94 | 2 | 107.37 / 1.950 | 43.2 |
| 重錘側翻 | 7.53 | 29.99479 | 29.98982 | 75.94 | 43.62 | 83.78 | 2 | 109.50 / 1.900 | 39.1 |
| 軍旗衝刺 | 7.75 | 29.08476 | 28.87234 | 34.68 | 63.92 | 206.33 | 35 | 3151.76 / 827.165 | 61.9 |
| 大劍架勢與撥擋 | 11.67 | 30.00378 | 30.00172 | 71.06 | 41.82 | 71.06 | 1 | 394.03 / 1.245 | 54.8 |
| 雙持輪斬落地 | 10.96 | 30.00430 | 31.37368 | 73.58 | 45.50 | 100.46 | 3 | 1019.56 / 0.305 | 69.2 |
| 持武煞停 | 7.37 | 29.99950 | 30.00089 | 87.35 | 40.02 | 87.35 | 2 | 114.04 / 0.445 | 58.3 |

[Timing receipts](../../../Art/_incoming/motion813/813d/timing/review.json) · [Rechecked intervals](../../../Art/_incoming/motion813/813d/evidence.json) · [Dressed interruptions](../../../Art/_incoming/motion813/813d/braking.json)

All 5,082 measured intervals are ordered with zero solver errors. Four dressed stops retain the B results to the displayed precision. No rate pair passes. Of 46 gaps longer than two ticks, 35 come from the banner run. Its longest gap occurs at tick 101 in banner idle. The render stage alone takes 177.095 ms. The banner run reports eight new deliveries before a display callback. The other six runs report none. The added path does not account for all of the late intervals. The 31.37 FPS warm wheel value reflects catch-up. It exceeds the upper bound. This version stays excluded.

### Local decision

Keep 813B for checking motion in the viewer. It has the most rate pairs passing in these seven scenarios and a smaller worst gap than C or D. It still fails continuous playback. [Historical 812F](../../../Art/_incoming/motion812/812f/review.json) used a different five-run mix. On its common walk and paired courses, the first intervals were 60.51 and 53.24 ms against 99.65 and 87.06 ms in B. The count of intervals over two ticks fell from six to three combined. Hardware load and capture time differ. Cold onset is still slower in those samples. Keep the original control available. Future profiling should separate the workers' finish timestamps from the delivery of completion events and the graphics submission. The cold main-thread cost, concentrated worker waits and render spikes remain open. These focused runs do not establish full catalog performance or gameplay acceptance.

### Dressed review

The [first integration](../../../Art/_incoming/motion813/813/check-1798380296885/atk_banner_2h_dash-32-5.jpg) let the advancing banner leave the frame. In 813B the default camera tracks the moving origin on the banner and wheel. Manual views remain available. Review the [entry](../../../Art/_incoming/motion813/813b/check-1798380408106/def_sword_2h_guard-3-1.jpg), [greatsword guard](../../../Art/_incoming/motion813/813b/check-1798380408106/def_sword_2h_guard-24-2.jpg), [block](../../../Art/_incoming/motion813/813b/check-1798380408106/def_sword_2h_block-12-3.jpg), [parry](../../../Art/_incoming/motion813/813b/check-1798380408106/def_sword_2h_parry-12-4.jpg), [banner](../../../Art/_incoming/motion813/813b/check-1798380408106/atk_banner_2h_dash-32-5.jpg), [wheel](../../../Art/_incoming/motion813/813b/check-1798380408106/atk_dual_flurry-45-7.jpg) and [hammer](../../../Art/_incoming/motion813/813b/check-1798380408106/adv_axe_hammer_2h_roll-27-9.jpg). The default paired setup selects the short wheel. The opening grip transition can place the greatsword tip outside the left edge. Some cross-weapon selections remount the actor. These diagnostic captures are excluded from rate measurements.


## Recheck locally

Use the repository root and the existing dedicated Chrome debugging session on 19383. Keep the same profile. Leave the selected Release and 812F control in place. Set `ROOM813` to `813b`, `813c` or `813d`. If a saved room is offline, start `python -X utf8 -B tools/acg-character/motion813_stage.py --serve` for its own tag. A bare stage command creates an immutable room and refuses to overwrite an existing one.

```powershell
$env:ROOM813 = '813b'
node tools/acg-character/motion813_signals.cjs
python -X utf8 -B tools/acg-character/motion813_verify.py
python -X utf8 -B tools/acg-character/motion813_summary.py
```

The [summary](../../../tools/acg-character/motion813_summary.py) reopens the completed receipts, checks the actual clip sequence coverage, verifies every render and worker increment, and splits the first and late intervals into stages. To repeat after the prior worker exits, use a fresh batch directory. The [watchdog](../../../tools/acg-character/motion813_review.py) reports progress to review.log and raises a local Windows alert on worker failure. Rate failures stay in the receipts even when the worker completes.

```powershell
$env:BATCH813 = 'rerun-' + (Get-Date -Format yyyyMMdd-HHmmss)
python -X utf8 -B tools/acg-character/motion813_review.py walk 雙持閃避與衝刺 重錘側翻 軍旗衝刺 大劍架勢與撥擋 雙持輪斬落地 持武煞停 audit:brake
python -X utf8 -B tools/acg-character/motion813_summary.py
```
