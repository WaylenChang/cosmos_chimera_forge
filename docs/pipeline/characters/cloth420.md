# Amemori 420 · Sleeve tips and pleated hems

[Live get-up](http://127.0.0.1:19232/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=getup) · [Live axe dash](http://127.0.0.1:19232/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_axe_1h_dash) · [Matched views](../../../Art/_incoming/astraArt18/fitting/cloth420/compare420.html) · [419 control](cloth419.md) · [414 reference](perf414.md) · [Selected Release 326](release326.md)

Local study only. The free edges turn and travel more than in 419. Excess sleeve fold distortion, incomplete get-up drape and uneven frame intervals keep visual and pacing acceptance open. The model, motion keys, outfit, original backpack, equipment choices, saves and Release pointers are unchanged. No export or Drive changes.

## What changed

[Builder](../../../tools/acg-character/stage420.py) · [Cloth kernel](../../../tools/acg-character/soft420.h) · [419 receipt](../../../Art/_incoming/astraArt18/fitting/cloth420/control.json) · [420 manifest](../../../Art/_incoming/astraArt18/fitting/cloth420/420.json)

* In 419 a common sweep fitted both sleeve walls from the last row. The new pass samples the integrated lower walls, filters tangents across each strip, rotates the wall offsets together and limits shear using the original cut. A damped corner direction turns the binding and both faces around the same diagonal. When both arm segments hang at an upright flank, the moving supports reduce the free bend. The contact passes, full mesh and original lining remain active.
* Clearance to both tapered thigh axes and the lift of each panel control how strongly the support redirects the pleat. Unloaded cloth can slide tangentially and keep more of its integrated motion. A support reset establishes the pressure fit before sliding resumes. Zero-time redraws retain the last fitting state. The waist pins, both layers and the two 419 insets use the final moving meshes. The existing stretch inserts remain outside the contact survey.
* A continuous clock crossing a natural loop can move a support far enough to trigger a remount reset. On that discontinuity the solver translates the prior free positions with their moving targets and retains velocity. Normal clip changes and remounts retain their reset path. No lookup by action, cached playback, dropped physics steps or motion edits.

| Input | SHA-256 |
|---|---|
| GLB | 5867ebc7e16596991ba967f8510413f2dd4940fb8a4c0e0f379be0fa6a5cefe1 |
| 414 player | 9cdc5176da8afecded00d9f3195470ecf3a72bac17757c92e1e9f90aa892cbb1 |
| 419 player | 7ca53f380c773bb0f77da75f5defadaf00e2e4ef5001f5e540921692ad63436a |
| 420 player | 819795d0af9522038fa1a58105bb5f3027beede65e66b45a3f0111830b790e66 |
| 420 Wasm | 3e543ff7f6766d14145fa08a9ce4c217151f9554c5763a6616bed9c47dcb67aa |

## Dressed motion

The [414](../../../Art/_incoming/astraArt18/fitting/perf414/match1798219779164349300), [419](../../../Art/_incoming/astraArt18/fitting/cloth419/match1798219763655950600) and [420](../../../Art/_incoming/astraArt18/fitting/cloth420/match1798221778911625300) traces match on 65 samples from entry through both wraps and three further steps per clip. The 420 capture took 13.73 s for 63 advances and two initial poses. Pose hashes, clocks, phase, mount and mesh identities match apart from the two 419 inserts absent in 414. Both inserts matched their moving edges within 0.001 mm. Use the local comparison file for 22 selected poses across three versions. These stills have no role in the live player.

The table shows medians through the first return to entry. [Sampling](../../../tools/acg-character/trace420.py) removes translation and best-fit rotation from each of four 5 × 6 tip patches between steps. Drop is vertical travel down the outer column from the crown. Bend measures the angle between successive sampled chords. Hem travel uses the change in the waist-to-hem vector of each of 42 cuts in the hip frame. More travel alone cannot distinguish drape from distortion.

| Clip and version | Tip deformation mm/step | Tip drop mm | Tip bend ° | Hem travel mm/step | Skirt bend ° |
|---|---:|---:|---:|---:|---:|
| Get-up 419 | 0.818 | 109.1 | 3.63 | 15.939 | 0.00 |
| Get-up 420 | 3.348 | 243.5 | 10.92 | 18.811 | 1.26 |
| Get-up 414 | 7.128 | 278.5 | 24.06 | 24.167 | 23.35 |
| Axe dash 419 | 0.402 | 316.9 | 2.02 | 1.543 | 0.00 |
| Axe dash 420 | 1.069 | 384.2 | 7.07 | 8.068 | 3.28 |
| Axe dash 414 | 3.595 | 393.5 | 17.74 | 12.637 | 5.04 |

At get-up step 8 the outer tip bends down but still extends away from the hand. Compare [419](../../../Art/_incoming/astraArt18/fitting/cloth419/match1798219763655950600/chr_getup-8.png), [420](../../../Art/_incoming/astraArt18/fitting/cloth420/match1798221778911625300/chr_getup-8.png) and [414](../../../Art/_incoming/astraArt18/fitting/perf414/match1798219779164349300/chr_getup-8.png). The outermost six-row lip points upward in six sampled 419 get-up walls and zero in 420. The broad 414 fold and closer fall along the hand remain missing. On [dash step 12](../../../Art/_incoming/astraArt18/fitting/cloth420/match1798221778911625300/chr_atk_axe_1h_dash-12.png) the tips still form narrower points than in 414. The rising skirt can still project a straight edge above the thigh.

The new pressure fit changes only the two entry samples in the 65-pose trace with no change to the sampled bone and sleeve arrays. The first step has more hem motion, with a 29.1 mm median on get-up and 14.9 mm on dash, compared with 17.5 and 2.1 mm in 414. Removing entry and wrap from all three builds still shows more motion than 419. The get-up medians are 15.9 / 17.8 / 23.7 mm for 419 / 420 / 414, and dash medians are 1.7 / 8.2 / 12.6 mm. The most mobile cut on get-up moves 388.5 mm at wrap versus 420.2 mm in 419 and 195.2 mm in 414. Entry and loop continuity need further work.

In the [hold](../../../Art/_incoming/astraArt18/fitting/cloth420/match1798221798295232300) the dash ran to step 39, then cloth advanced 60 more steps on fixed bones with unchanged waist pins. Mean tip travel fell from 13.155 to 0.005 mm/step and hem travel from 6.453 to 0.014 between the first and last ten steps. The test took 13.16 s for 100 samples. [Remount](../../../Art/_incoming/astraArt18/fitting/cloth420/match1798221890158712800) toggled pack, bottoms and top over 14 draws. Original visibility and 432 calls returned after each change, both inserts disappeared with the skirt, and visible positions stayed finite.

## Live timing

The same single CDP browser ran each action at 1× with a 1160 × 820 viewport, DPR 1, original outfit and pack. Each measured interval advanced the body and all three garment workers exactly once per draw at a fixed 1/30 s. Every live draw had 431 calls and 767,308 triangles. The existing rate gate requires at least 20 s, 30 current steps and renders per second, both boundary debts below one step and at most 1 ms net debt growth.

| Clip | Seconds | Renders and steps | FPS and Hz | Median / p95 / worst ms | Debt in / peak / out ms |
|---|---:|---:|---:|---:|---:|
| [Get-up](../../../Art/_incoming/astraArt18/fitting/cloth420/live1798221813604431400/timing415.json) | 20.008 | 601 | 30.037 | 33.26 / 39.48 / 48.65 | 28.75 / 28.75 / 0.37 |
| [Axe dash](../../../Art/_incoming/astraArt18/fitting/cloth420/live1798221851828126500/timing415.json) | 20.015 | 601 | 30.028 | 33.26 / 39.66 / 49.35 | 18.56 / 45.15 / 0.58 |
| [Axe dash repeat](../../../Art/_incoming/astraArt18/fitting/cloth420/live1798222109384660300/timing415.json) | 40.017 | 1,201 | 30.013 | 30.05 / 48.08 / 277.85 | 25.97 / 2,566.66 / 4.64 |

Both 20 s runs pass the rate gate after startup. At the warm-up check they carried 1.09 and 1.21 s of debt. The harness allowed 382 and 392 total warm steps respectively before recording. Neither 20 s interval contained a gap over 50 ms. The archived [419 get-up](../../../Art/_incoming/astraArt18/fitting/cloth419/live1798218717966421700/timing415.json) and [419 dash](../../../Art/_incoming/astraArt18/fitting/cloth419/live1798218764426830100/timing415.json) each had 20 gaps over 66.67 ms and maxima of 460.27 and 483.26 ms.

**Sustained smooth playback remains unresolved.** The 40 s repeat passed the average rate and boundary checks after 801 warm steps and 1.58 s of initial debt. It contained 29 gaps above 66.67 ms. Peak debt reached 2.567 s and took another 11.53 s to return below one step. Counting completions in adjacent one-second intervals from the first timestamp, each short test recorded exactly 30 in every full second. The repeat ranged from 7 in second 10 to 43 during recovery. The longest frame had no single measured phase over 9 ms. Three other long intervals spent 196, 179 and 159 ms in the sleeve phase, including worker waits. Timing alone does not identify the underlying cause. Preserve the complete [timestamp trace](../../../Art/_incoming/astraArt18/fitting/cloth420/live1798222109384660300/result.json) when investigating scheduling and stalls.

The preceding 420 build, before the initial pressure correction, had [159 ms](../../../Art/_incoming/astraArt18/fitting/cloth420/live1798221374270304900/timing415.json) and [165 ms](../../../Art/_incoming/astraArt18/fitting/cloth420/live1798221561444142500/timing415.json) dash hitches on separate runs. Most of those intervals fell in the sleeve phase at different clip times. The timing difference cannot be attributed to a change in initial skirt fit. These measurements cannot guarantee uniform pacing from cold start, on other hardware or across the entire catalog.

## Post-skin survey

[Priority clips](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221904610982400/summary420.json) advanced and measured 59 poses including entry and return in 54.1 s. [Walking](../../../Art/_incoming/astraArt18/fitting/cloth420/control416_1798221958927956700/summary420.json) advanced and measured 34 poses in 34.0 s. The [additional controls](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221994428232200/summary420.json) advanced and measured 129 poses in 111.8 s, including 32 climbing, 36 mining and 61 crouched petting. Each survey starts at entry and retains every step. The surveys took 199.9 s in total. All 222 samples have zero sleeve-arm and skirt-thigh records in both 419 and 420, including hidden skin. These surveys cover 6 of 159 actions. The counts exclude hands, weapons, other garments and swept contact between ticks. Reversed and opposing flags can overlap on the same triangle. The 419 and 420 values below are ordered from control to study.

| Clip | Max sleeve length error mm | Worst sleeve area loss % | Sleeve orientation flags | Peak skirt flags |
|---|---:|---:|---:|---:|
| [Get-up](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221904610982400/87.jpg) | 7.86 → 16.22 | 14.89 → 24.98 | 695 → 5,862 | 45 → 70 |
| [Dash](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221904610982400/0.jpg) | 16.02 → 22.57 | 22.09 → 19.87 | 2,896 → 9,495 | 0 → 0 |
| [Walk](../../../Art/_incoming/astraArt18/fitting/cloth420/control416_1798221958927956700/137.jpg) | 9.86 → 9.98 | 10.63 → 10.69 | 169 → 171 | 11 → 4 |
| [Climb](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221994428232200/65.jpg) | 11.09 → 48.54 | 16.38 → 12.51 | 1,138 → 9,697 | 0 → 0 |
| [Mining](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221994428232200/103.jpg) | 19.21 → 31.15 | 21.11 → 17.44 | 758 → 4,420 | 0 → 1 |
| [Crouched petting](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221994428232200/111.jpg) | 19.99 → 42.54 | 22.19 → 21.64 | 3,988 → 14,644 | 45 → 65 |

* [Wall changes](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221904610982400/wall-deltas420.json) show more flags on 109 get-up and 108 dash wall/pose pairs, including 54 and 58 previously clear pairs. The largest increases are 118 at get-up step 13 on wall 3 and 118 at dash step 27 on wall 0. [Walking](../../../Art/_incoming/astraArt18/fitting/cloth420/control416_1798221958927956700/wall-deltas420.json) has two increases, neither on a previously clear pair.
* [Get-up](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221904610982400/vs419-87.json) adds 28 inversions on Knife_pleat022 at step 16 and 13 opposing flags on Knife_pleat021 at step 12. [Dash](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221904610982400/vs419-0.json) adds 16.40 mm of width error on Knife_pleat at step 8. [Walk](../../../Art/_incoming/astraArt18/fitting/cloth420/control416_1798221958927956700/vs419-137.json) adds two inversions on Knife_pleat009 at step 24.
* For [climb, mining and crouched petting](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221994428232200/wall-deltas420.json), 128 / 137 / 201 wall and pose pairs gained flags. Of those, 40 / 91 / 120 had zero flags in 419. The largest increases were 181 on wall 1 at climb step 16, 103 on wall 0 at mining step 21 and 158 on wall 2 at crouch step 24. The maximum length error is 48.54 mm during climbing. [Mining](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221994428232200/vs419-103.json) gains an inversion on Knife_pleat001 at step 17. [Crouching](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221994428232200/vs419-111.json) gains 27 on Knife_pleat at step 7.

[Trials by player hash](../../../Art/_incoming/astraArt18/fitting/cloth420/trials) retain each source and binary. Direct vertex blending introduced sleeve contact. An [earlier free pleat](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798220504176039500) added 51 right thigh records on get-up steps 1, 2, 3, 18 and 24. Clearance-dependent support removed those records. Unconditional sleeve release produced 7,344 walking wall flags. Arm direction alone also suppressed the hanging fold on get-up. Torso inclination restored some of it. The [additional controls on the preceding build](../../../Art/_incoming/astraArt18/fitting/cloth420/focus415_1798221448799393700/vs419-111.json) exposed five new left upper thigh records on Knife_pleat001 at the crouched entry of chr_pet_s. Neither an increased lift threshold nor a guard limited to initial mesh setup cleared these. A solver reset can occur after mesh setup. Tracking the actual support reset cleared those five records in the [entry check](../../../Art/_incoming/astraArt18/fitting/cloth420/diag1798221759643159000). Further release trades local deformation against cut area, support and face orientation. Keep this branch separate while those conflicts remain.

## Reproduction

Run from `tools/acg-character`. Use `python -B stage420.py` to verify both the local and served inputs. If stopped, use `python -B stage420.py --serve` on free port 19232. Only a fresh sibling needs `--rebuild` from a live, verified 419 and then `--stage` using the local Zig environment, 415 headers and 419 grid. Keep all original rooms and receipts.

Run `node test420.cjs` for grid, pin, contact, release, lining, redraw and reset checks. It also compares a fitted pleat against 419 after sliding on the same mesh, checks that a fully supported pleat stays fixed and that the unloaded one can slide again. Serialize browser work in the existing profile. Use `python -B audit420.py pair`, `python -B settle420.py` and `python -B audit420.py priority walk remount live-getup live-atk_axe_1h_dash`. Build the comparison with `python -B compare420.py match1798221778911625300`. `node review420.cjs` verified all 66 images, stepping, zoom, reset and horizontal fit at 1280 and 390 px.

The [final review](../../../Art/_incoming/astraArt18/fitting/review420_1798221812038861400/status.html) uses `python -B perf420.py --watch live-getup live-atk_axe_1h_dash remount priority walk control`. The watchdog writes progress and reports early exit or eight minutes without progress by file, sound and desktop alert. Check surviving processes before restarting. The remaining catalog, swept clearance, every camera and transition, alternative styles, equipment interactions, Unity and wider adoption remain untested.
