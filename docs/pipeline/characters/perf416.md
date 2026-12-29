# Amemori 416 | Live cloth from 415

[Open 416](http://127.0.0.1:19226/) · [Compare 414, 415 and 416](../../../Art/_incoming/astraArt18/fitting/perf416/review416_1798206018117127700.html) · [Verification](../../../Art/_incoming/astraArt18/fitting/review416_1798206018117127700/status.html) · [415](perf415.md) · [414](perf414.md) · [Local Release](release326.md)

This is a local fitting study. The selected Release and both controls are unchanged. Use the same dedicated Chrome profile on CDP 19383. Serialize browser measurements. Keep the room player and model together.

## Reproduce

Run from `tools/acg-character`. The room uses an independent, byte-checked rebuild of 415. The [receipt](../../../Art/_incoming/astraArt18/fitting/perf416/rebuild415.json) records the matched files before transformation. The model SHA-256 is `5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1`. The 416 player is `886a7b90aec707599fdd2b13977876f9a5ec607c70f950e61728f3c15f310563`. The surface kernel is `9a22ad7ff588a91918355a0fefd6f65bdd6c5137581a25a981e4273cf1c24ac5`.

* `python -B stage416.py` checks the live room, redirect, player, model and dependencies. Use `--stage` to build or verify and `--serve` to serve on free loopback port 19226. The 415 kernels and Zig environment must be present. The experimental `--update` command is for the private sibling only. Keep the matched player in its trial archive.
* `node test416.cjs` exercises the current Wasm with fixed pins, gauge, unloaded recovery, raised thigh, both sleeve seams, bent supports, invalid layouts and material cache invalidation. `python -B test412.py` checks the shared watchdog failure route with a mocked alert.
* `python -B audit416.py` replays the full flexion window. Append `more` for the other four actions, `pair` for matched captures and remounts or `live climb_move run idle pet_s` for timing. `python -B probe416.py --control` compares walking on 415 and 416. The default short probe samples selected positions only, with no valid consecutive motion statistics.
* `python -B perf416.py --watch` runs the primary queue. Its watchdog produces a progress page and a failure alarm on interruption or a silent worker. Completed jobs retain the individual timing verdicts. Build this comparison with `python -B review416.py review416_1798206018117127700 live1798206342769121000`. The second argument includes the separate one-minute timing receipt. Keep the generated HTML beside its relative references. The room uses inherited receipt names such as `focus415_*` and `timing415.json`. Verify `served.json` for every input.

## Mechanism

The [builder](../../../tools/acg-character/stage416.py) starts from the pinned 415 player and replaces only the surface calculation, skin lookups, material interpolation and repeated shader classification. One synchronous consumer still waits for the current body and the independent left sleeve, right sleeve and waist jobs. The [kernel](../../../tools/acg-character/grid416.c) uses the same 30 Hz integration, underlying contacts, fine grid, live gravity, drape and movement of 415. No motion name selects a correction. This keeps the temporal and sampled-support limitations of 415. It does not reproduce the four 120 Hz subdivisions or full triangle solver of 414.

* The sleeve uses the integrated hem load to fit two continuous paths around the upper arm and forearm, following the circular arc and tangent construction of 414. It unrolls the angle through the elbow and shares the crown and tip across the two faces. Full-width tension is distributed about a supported upper-arm station. Lining and edge binding follow the adjusted surface.
* Each skirt panel evaluates an upper tangent to both tapered thighs from the actual moving waist pins. Signed distance in a radial plane catches a compressed path whose endpoint is already high. A common limiting elevation across each cut keeps neighboring folds together during load. The last pass transports local warp length without changing the sewn row. This can over-lift the entire cut and reduce swing. Residual sleeve pressure and the normal offset of the lining can still affect clearance.
* The tested schedule keeps one current pose per paint at 1×. It includes the default hair, pack, clothing, textures, geometry, camera, lights and 159 mounted clips on the 276-bone rig. The paired test compares 25 clocks, bone hashes and visible lists. The material cache is keyed by ownership, names, subject and material version. No reduced LOD, skipped steps, prerecorded poses or time resets are used for the live test.

## Rejected directions

The first JS wrap (`0d34567c`) cleared sampled sleeve hits on flexion, but retained 4,077 thigh records and a 757 wall peak. Directly rebuilding the warp from the crown (`03cb292b`) reintroduced arm hits on return and thigh hits at steps 4 and 56. Bounding the shift row by row (`1fdfe5ba`) raised get-up sleeve hits at step 5 to 38. The centered recovery (`2d238572`) cleared the flexion contacts, but the maximum lengthwise sleeve error reached 193.66 mm. Their generated players and sources remain in `perf416/trials`. Results from those players do not count toward this build.

### Longitudinal constraint experiments after live verification

Three temporary sibling players used the same 416 inputs on port 19227. Each replayed all preceding steps and observed 19 selected poses. Flexion used steps 4, 8, 19, 56 and 59. Get-up used 5, 6, 8, 15, 22 and 26. Axe dash used 0, 3, 11, 12 and 26. Walking used 9, 19 and 28. The table gives counts on these samples only. No player below replaced the verified room.

| Method | Elapsed s | Get-up arm | Dash arm | Peak path error mm | Worst area loss | Sleeve wall flags |
|---|---:|---:|---:|---:|---:|---:|
| 416 matched subset | — | 16 | 45 | 143.75 | 38.42% | 9,658 |
| [Coupled longitudinal edges](../../../Art/_incoming/astraArt18/fitting/perf416/trials/warpProjection/diag1798206591019450400/result.json) | 28.5 | 2 | 99 | 103.01 | 22.21% | 20,914 |
| [Shared correction and elbow clearance](../../../Art/_incoming/astraArt18/fitting/perf416/trials/warpFiltered/diag1798206641070958900/result.json) | 28.3 | 0 | 18 | 104.17 | 26.25% | 19,627 |
| [Additional curvature smoothing](../../../Art/_incoming/astraArt18/fitting/perf416/trials/warpBend/diag1798206689806906000/result.json) | 26.0 | 3 | 53 | 160.94 | 40.29% | 10,149 |

The tridiagonal projection restored length quickly but increased local folding. Sharing the correction reduced contacts, while the dash sleeve width excess increased from 8.25 to 19.79 mm and walking wall flags rose from 1,426 to 4,212. Smoothing increased get-up length error and dash contacts. Retain these as rejection evidence. They lack full-motion, live timing and visual acceptance. Further work should constrain orientation on both faces during the length solve and check the inside elbow and moving cuff before increasing pressure.

## Dressed results

The [61 flexion poses](../../../Art/_incoming/astraArt18/fitting/perf416/focus415_1798205476501201200/summary416.json) and [127 additional poses](../../../Art/_incoming/astraArt18/fitting/perf416/focus415_1798205893237698600/summary416.json) include every scheduled fixed step and final clamped sample. Both tests begin at clip entry. The diagnostic flags include hidden skin and both walls. Arm counts use the legacy first-hit panel station records, including multiplicity. The per-action `vs415-*.json` files compare unique pose, piece, limb and station or triangle identities, so totals can differ from raw counts. These samples cannot establish continuous swept clearance, exact coplanar contact or a seam-free image from every camera.

| Motion | Poses | Arm peak 415 → 416 | Thigh peak 415 → 416 | Sleeve width excess mm 415 → 416 | Sleeve path error mm 416 | Skirt wall peak 414 / 415 / 416 |
|---|---:|---:|---:|---:|---:|---:|
| Flexion | 61 | 45 → 0 | 629 → 0 | 269.34 → 7.76 | 134.83 | 356 / 367 / 54 |
| Get-up | 31 | 62 → 9 | 610 → 0 | 293.40 → 102.80 | 143.75 | 251 / 948 / 889 |
| Climb | 32 | 30 → 0 | 430 → 0 | 93.92 → 1.37 | 34.49 | 7 / 6 / 0 |
| Mining | 36 | 26 → 0 | 114 → 0 | 234.67 → 7.10 | 85.33 | 3 / 0 / 0 |
| Axe dash | 28 | 55 → 12 | 302 → 0 | 193.77 → 8.25 | 97.46 | 0 / 4 / 0 |

Across 188 poses, peak sleeve width excess was 39.66 mm in 414, 293.40 mm in 415 and 102.80 mm in 416. Peak longitudinal error was 0.08, 473.34 and 143.75 mm respectively. Worst sleeve area loss reached 33.39% on 416 during get-up. The 416 player clears sampled thighs in all five clips. The sleeves retain 16 records in get-up and 104 in axe dash. Both clips had zero arm records in 414. New contacts relative to 415 include the left lower arm at get-up 6, the right lower arm at 26 and the right upper arm at dash 3. The worst get-up panel orientation change relative to 414 occurs at step 8 on Knife_pleat028. The jump in hem acceleration at get-up remains visible in the measurement. The exposed cut can reverse under extreme load.

In paired dressed views, the 416 sleeve corners fall straighter and closer to the body on climb. The front skirt panels open more independently on flexion. The near-side hem can flare outward during the rise. On flexion the worst sleeve area loss remains 27.56% against 3.84% in 414. The corresponding lengthwise errors are 134.83 and 0.08 mm. Low transverse extension alone is insufficient for visual approval. Check the shoulder return under arm reversal and tangential motion of individual pleats before considering adoption.

[Pose comparison](../../../Art/_incoming/astraArt18/fitting/perf416/match1798205529498488600/pair415.json) · [Pack, skirt and top remounts](../../../Art/_incoming/astraArt18/fitting/perf416/match1798205549093855000/result.json)

The first queue's `pet_s` timing stopped at the launch assertion because the URL startup hook accepts a limited list of clips. The [failed run](../../../Art/_incoming/astraArt18/fitting/review416_1798205465670321200/worker.log) raised an alert. The worker stopped and its notification was dismissed during recovery. The timing harness now selects other clips through the actual room motion handler before warm-up. The recovery queue retains the original intervals and validates every reused player hash.

The five full clips took 52.2 s and 114.2 s in two serial surveys. Raw sleeve records fell from 3,076 to 120 and thigh records from 28,578 to zero. Ten pose, piece and limb groups were newly affected. Get-up hits occur on sleeve row 22 at columns 50–54, with both the shell and the lining involved. Axe dash hits occur on lining rows 1–2 at columns 34–38 during steps 0–4, 10–16 and 26–27. Newly affected arm station groups appear on get-up steps 6 and 26, plus dash steps 0–3, 11–12 and 26–27. These locations warrant an inspection of the folded span between neighboring material samples before further capsule inflation.

Sleeve orientation flags total 569 on 414, 126,198 on 415 and 72,025 on 416. Relative to 415 the largest new outer width error was 14.80 mm on Knife_pleat011 at get-up 22. The largest added vertical extension was 20.43 mm on Knife_pleat022 at get-up 27. The 416 get-up jump proxy peaks at 488.39 mm versus 438.67 on 415. It is a second difference of relative travel in millimetres. Increases per piece survive in the comparison files even where group maxima improved.


## Walking control

The separate 34-pose walk took 32.8 s on [415](../../../Art/_incoming/astraArt18/fitting/perf415/control416_1798206249170975400/summary416.json) and 32.7 s on [416](../../../Art/_incoming/astraArt18/fitting/perf416/control416_1798206283946371800/summary416.json). Skirt and thigh intersections stayed at zero. Arm records fell from 17 to zero. Sleeve width excess fell from 132.35 to 9.55 mm, peak path error from 272.87 to 137.73 mm and sleeve orientation flags from 37,955 to 16,885. Worst sleeve area loss increased from 28.42% to 38.42%. Skirt wall flags peaked at 14 on step 13, up from a peak of 5. These regressions remain open. This control is reported separately from the five-way survey.

## Live performance

At 1160 × 820 and device pixel ratio 1, the probe measures current viewer paints and completed physics steps after 96 warm-up steps and up to 45 seconds of natural debt recovery. The inherited 415 gate requires at least 20 seconds, 30 FPS or better within 0.3% of 30, one fresh step per paint, both endpoint debts under one step and growth at most 1 ms. The intervals include worker waits and stalls. Display scanout was not measured. A rate above 30 while catching up fails the gate.

| Room and clip | Real time s | Frames and steps | FPS and Hz | P95 ms | Slowest ms | Debt ms at start → end | Peak debt ms | Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| [416 climb_move](../../../Art/_incoming/astraArt18/fitting/perf416/live1798205572941458100/timing415.json) | 20.001 | 424 | 21.199 | 66.18 | 120.74 | 21112.59 → 27039.28 | 27039.28 | Fail |
| [416 run](../../../Art/_incoming/astraArt18/fitting/perf416/live1798205657766516800/timing415.json) | 20.012 | 359 | 17.939 | 84.61 | 217.52 | 20566.46 → 28612.14 | 28612.14 | Fail |
| [416 idle](../../../Art/_incoming/astraArt18/fitting/perf416/live1798205740993787500/timing415.json) | 20.016 | 743 | 37.120 | 31.55 | 85.80 | 10266.71 → 5536.13 | 10343.95 | Fail |
| [416 pet_s](../../../Art/_incoming/astraArt18/fitting/perf416/live1798206020001518800/timing415.json) | 20.014 | 601 | 30.029 | 39.41 | 117.06 | 20.88 → 4.37 | 226.13 | Pass |
| [415 climb_move](../../../Art/_incoming/astraArt18/fitting/perf415/live1798206051957624900/timing415.json) | 20.010 | 601 | 30.034 | 39.90 | 166.00 | 27.12 → 4.57 | 227.06 | Pass |
| [416 climb_move](../../../Art/_incoming/astraArt18/fitting/perf416/live1798206094554999800/timing415.json) | 20.022 | 601 | 30.018 | 39.68 | 46.50 | 15.51 → 0.35 | 15.51 | Pass |
| [416 run](../../../Art/_incoming/astraArt18/fitting/perf416/live1798206132507068900/timing415.json) | 20.013 | 601 | 30.031 | 38.49 | 44.42 | 21.48 → 4.60 | 21.48 | Pass |
| [415 run](../../../Art/_incoming/astraArt18/fitting/perf415/live1798206164138535300/timing415.json) | 20.006 | 601 | 30.042 | 38.64 | 45.97 | 26.81 → 1.20 | 26.81 | Pass |
| [416 idle](../../../Art/_incoming/astraArt18/fitting/perf416/live1798206199918997000/timing415.json) | 20.009 | 601 | 30.037 | 39.41 | 165.35 | 23.19 → 0.56 | 216.72 | Pass |
| [416 climb_move](../../../Art/_incoming/astraArt18/fitting/perf416/live1798206342769121000/timing415.json) | 60.019 | 1801 | 30.007 | 40.19 | 139.75 | 18.29 → 0.54 | 426.84 | Pass |

The first three 416 intervals began after the full recovery allowance with more than ten seconds already owed. Climb and run fell further behind. Idle caught up only partly. The subsequent four 416 windows and two interleaved 415 controls passed. On those 416 runs it took 191–384 warm-up steps to recover, with 0.67–1.78 s still owed at the minimum warm-up. Even in passing windows, individual intervals exceeded the 33.33 ms budget and debt sometimes spiked. No specific cause was isolated for the earlier slowdown. Do not extrapolate the successful windows to every load or to startup.

The comparison viewer loaded all 27 pose choices and three source images for each. Linked zoom, reset and 390 px horizontal fit were checked on the same browser. Only clips recognized by the room startup handler are deep-linked. Use the in-room motion selector for the rest.

The last row is an independent 60 s climb on the same build. Run it with `python -B -c "import stage416 as s, time415 as t; s.check(live=True); t.measure(s.ROOM,'climb_move',60000,96)"`. After 345 warm-up steps it maintained 1,801 matching steps and paints. All three garment workers reported zero errors. Peak debt reached 426.84 ms and recovered to 0.54 ms. Keep this build separate while startup, pacing, sleeve area and wall direction are unresolved.

## Transport and limits

The 14 paired loadout checks returned to 430 draws after removing the pack (352), bottoms (319) and middle layer (398). The numerical tests do not certify all controls, pause or seek continuity, hidden tabs, continuous transition quality, alternative wardrobes, equipment clearance, contact outside the measured pairs, Unity export or full-catalog behavior. No other role, Release pointer, save or Drive asset changed.
