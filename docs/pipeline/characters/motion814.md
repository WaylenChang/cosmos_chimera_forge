# Amemori 814D · weight transfer, guard and carrying

[814D motion review](http://127.0.0.1:19663/) · [814B comparison](http://127.0.0.1:19661/) · [813B control](motion813.md) · [Selected fitting Release 326](release326.md) · [Live review log](../../../Art/_incoming/motion814/814d/timing/review.log)

Start in the third tab under 預設組合. The additional presets are 重錘負重起步, 大劍警戒與閃避, 單手劍架擋 and 雙持警戒與架擋. For a single take, open a weapon on the first tab and select 警戒待機. Keep the previous controls and the selected Release. No player save, design pointer, game state, Drive or Unity asset changed.

## Review candidate

[814D verification](../../../Art/_incoming/motion814/814d/verified.json) checks the new served player and model. It keeps the 814B scheduler, worker programs, physics and room controls. The camera change from [814C](../../../tools/acg-character/motion814_ready.py) adds space for the trailing greatsword during jump and crouch. 814C also retained laid-out tabs and staged additional weapon models and draw bindings. Its two worst sequences accrued over a second of outstanding work. The latter two changes stay out of 814D. System load and test order differed across these runs, so they cannot isolate a cause for the stalls.

[Reopened alert checks](../../../Art/_incoming/motion814/814d/stance.json) sample 15,162 keys across 42 takes. Ankle travel and the tested differences in wrist stations stay below 0.001 mm. Fixed hand-parented mounts use equality against the idle template. For heavy and mobile weapons, compare weapon-local wrist positions against walk. Bow mounts share 30 Hz knots with higher-frequency body channels. The test also checks matching endpoints and ankle orientation.

[Attack screen](../../../tools/acg-character/motion814_velocity.py) uses both wrist paths at the 30 Hz presentation times. It compares 256 attack clips and 15,408 intervals with 813B. A single interval below 30% of each neighboring speed, with both neighbors above 0.1 m/s and a positive dot product between them, triggers a review. This diagnostic separates reversals and does not guarantee smoothness between samples.

[814C results](../../../Art/_incoming/motion814/814c/wrist-speed.json) found a slow spot two ticks after the forward rolling strike on six heavy weapons. [814D recovery](../../../tools/acg-character/motion814_recovery.py) turns the torso, both palms and the tool as one through the recovery. The path through tick 46 stays identical to 814B. At tick 54 the original motion is fully restored. The wrists move at most 12.95 mm relative to 814B on this screen. [Weapon checks](../../../Art/_incoming/motion814/recovery/audit.json) retain ground clearance, lower peak and RMS endpoint jerk than 813B and unchanged event times. Use this report in place of the heavy folder's six forward-roll attack entries. The long-shaft side-roll contact question is separate.

[Final speed screen](../../../Art/_incoming/motion814/814d/wrist-speed.json) shows both peak and RMS wrist jerk decreased in 116 clips, with 140 unchanged at the reported tolerance and zero increases. The 813B greatsword front dip and all six new rolling dips are absent. Two flagged intervals are retained for inspection, the bow draw hand at tick 13 of fan fire and the free left hand at tick 10 of the pistol shot. Their release cues are at ticks 13 and 11. Neither the firing trajectory nor the contact animation has been retimed.

## Source and scope

[Build](../../../tools/acg-character/motion814_stage.py) starts with the mounted 813B player 4d2c6929 and model 509e232e. [Reopened 814B](../../../Art/_incoming/motion814/814b/verified.json) uses player 6be307b3 and model 9ce23ee9. The 911 clips comprise 208 replacements on 54,015 original keys, 649 unchanged takes and [54 additions](../../../Art/_incoming/motion814/814b/added.json). The extra sleeve calibration is separate. The reader checks channel targets, times, events, interpolation, unchanged output bytes and changed motion payloads. Pruning moves accessor indices. Resolve their metadata and actual buffers before comparing mesh, skin and image data.

The new [alert stance](../../../tools/acg-character/motion814_idle.py) leads with the gaze, moves the pelvis toward one supporting foot, turns both palms and their prop with the spine and releases through the knees. The feet stay planted. The loaded take limits the trunk turn to keep a trailing tip clear. There are 39 selections and three short variants. This is original animation. The [earlier hammer and practice observations](motion796.md) inform the load and counterbalance. No additional source footage or game asset was used.

## Weapon checks

- [Two-handed](../../../Art/_incoming/motion814/heavy/README.md) covers seven families, 133 revised and 23 retained tracks. The 14 walking and running takes now incline forward without chest yaw. All 85 nonattack takes register the two wrist positions and orientations to the walk grip. The 48 updated attacks retain the authored event times. Average endpoint RMS jerk falls 21.4% across those updated clips, including aliases and finish segments. The grounded axe and hammer cuts use the hip transfer with fixed feet. All eight dash tracks, including the alias, have the opposite foot forward.
- [Paired and unarmed](../../../Art/_incoming/motion814/dual/README.md) changes 29 clips. Preserve the eight wheel tracks and the native 446-channel fist clips. In the 22 paired attacks, both sides of 48 contacts were checked for rising then falling speed. The [814B hand variants](../../../Art/_incoming/motion814/dual/skinB.json) cover 49 pairs at each of three guard contacts. Flags drop from 25 to zero there. Palm sockets do not change on traversal. Both dash directions and lengths have opposite leads, as does the fist at full reach. The alternate parry experiment is excluded.
- [Single and shield](../../../Art/_incoming/motion814/shield/report.json) revises 42 attacks. Rear ankle motion on twelve standing cuts falls from 18.6–28.6 mm to below 0.001 mm. Six right-handed dashes lead with the left foot. Twelve guard variants address the midpoint offset after swapping to another weapon. [Four short-blade corrections](../../../Art/_incoming/motion814/shield/base-report.json) bring the guard to the local chest center. The focused body screens cover [304 poses](../../../Art/_incoming/motion814/shield/skin.json) and [52 more](../../../Art/_incoming/motion814/shield/base-skin.json).
- [Ranged and special weapons](../../../Art/_incoming/motion814/mobile.json) retain the prior takes. The 298 carry and defensive checks include 81 guard, block and parry clips. The measured axial midpoint error and wrist offset are below 0.001 mm at the sampled precision. The 27 dash releases lead with the opposite foot by at least 353 mm. The hand-speed screen covers 108 attacks. Near-zero speeds detected at direction changes were kept. An instantaneous reversal alone cannot diagnose a hitch.

### Remaining limits

The [greatsword](../../../Art/_incoming/motion814/heavy/bracing.jpg) has 725 mm from the rear wrist to the midpoint and about 372 mm of arm reach. Four defensive takes keep the blade parallel to the chest plane on the front centerline, 269 mm high and 538 mm forward. Additional forward pitching put the blade too far ahead. On the three basic one-handed sword defenses, the projected midpoint is centered and the chest-local offset remains about 125 mm. The closer variants crossed a forearm or the head during entry or exit. The legacy sword block still shows a shield. Mixed long-sword parry wrist angle reaches 90.23°. Keep these poses open.

Some long shafts still cross the body on the side roll, particularly near ticks 17–18. The scythe has additional windows near 28 and 32–34. See the [partial heavy surface screen](../../../Art/_incoming/motion814/heavy/sampled.json). These checks do not certify finger contact, clothing, gear, every phase between native keys or visual acceptance.

## Live transitions

The [mixer](../../../tools/acg-character/motion814_mix.py) keeps the outgoing ready cycle moving, derives the supporting wrist from the authored palm transform, and fits both arms before evaluating moving cloth. It restores the temporary arm rotations on the next sample. Authored attack releases stay outside this path. No gait clip is inserted. Landing, the 813 brake and the fixed tick history are retained.

At the [control on 814Q](../../../Art/_incoming/motion814/814q/check-1798382492595/poses.json), with 813B animation and mixer, the left wrist drifted up to 32.916 mm relative to the right on return from jumping. The [814B diagnostic](../../../Art/_incoming/motion814/814b/timing/joins.json) covers 351 successive ticks in 12 selections with the same actor, body and all three lanes. Relative wrist drift stays below 0.001 mm. This is a skeleton comparison. See [alert](../../../Art/_incoming/motion814/814b/check-1798382996731/adv_sword_2h_watch-31-10.jpg), [run](../../../Art/_incoming/motion814/814b/check-1798382996731/adv_sword_2h_run-23-11.jpg), [jump](../../../Art/_incoming/motion814/814b/check-1798382996731/adv_sword_2h_jump-27-4.jpg), [roll](../../../Art/_incoming/motion814/814b/check-1798382996731/adv_sword_2h_roll-21-6.jpg) and [crouch](../../../Art/_incoming/motion814/814b/check-1798382996731/adv_sword_2h_crouch-35-8.jpg). The wider carry framing recovers the trailing tip in alert and run. The tip still meets the left edge during jump and crouch.

## Physics and timing

[Kernel changes](../../../tools/acg-character/motion814_kernel.py) hoist cut-only values into each instance and inline edge operations. The same grid, precision, substeps, iterations, constraints, moving supports, collision order and material passes remain. [Preparation](../../../tools/acg-character/motion814_perf.py) warms separate bindings before fresh live state. Each lane timestamps completion before publishing the original ticket. The worker does not supply future poses. Clock code matches 813B. [Control parity](../../../Art/_incoming/motion814/814b/parity.json) matches 37 of 37 ordered bone and name-sorted position hashes, body and worker counts over 439 visible meshes per step. All raw traversal-order hashes differ. Pixel and full-catalog parity remain untested.

The [814Q pilot](../../../Art/_incoming/motion814/814q/timing/review.log) failed under concurrent processing. The [same-browser walk comparison](../../../Art/_incoming/motion814/814q/paired/review.log) measured 29.22 FPS on 813B and 24.86 on 814Q under roughly 99% host load. [814](../../../Art/_incoming/motion814/814/first-rate/review.log) disposed shared material resources before the live actor acquired them. Its first greatsword submission took about 167 ms. Its cold rate of 30.18 FPS includes catch-up and fails the upper limit. On the banner, 814 measured 28.38 and 813B measured 27.21 FPS with different host loads. These failures stay recorded. 814B keeps the last program references until the replacement has drawn and uses two preparatory views.

[Seven detailed tests](../../../Art/_incoming/motion814/814b/timing/evidence.json) · [Raw receipt index](../../../Art/_incoming/motion814/814b/timing/review.json). The original screen uses 1160 × 820, DPR 1, dressed defaults at 1×. The cold window starts with pose zero. The warm window starts after 96 ticks. Each needs at least 20 seconds, 30 to below 30.09 fresh submissions per second, both endpoint debts below one tick, growth at most 1 ms, and ordered body and three worker completions. A gap over 66.67 ms fails continuity. Monitor scanout remains unmeasured.

### 814B

| Sequence | Load s | Cold FPS | Warm FPS | First ms | P95 ms | Worst ms | Over 66.67 ms | Peak / end debt ms | Host CPU % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [walk](../../../Art/_incoming/motion814/814b/check-1798383017316/summary.json) | 8.60 | 30.00692 | 30.00311 | 39.51 | 41.33 | 243.57 | 3 | 294.34 / 3.99 | 72.4 |
| [軍旗衝刺](../../../Art/_incoming/motion814/814b/check-1798383050457/summary.json) | 8.58 | 30.01411 | 29.99550 | 39.45 | 41.26 | 86.39 | 2 | 106.54 / 0.15 | 63.6 |
| [大劍架勢與撥擋](../../../Art/_incoming/motion814/814b/check-1798383083611/summary.json) | 8.36 | 29.99720 | 30.02011 | 34.81 | 41.69 | 64.11 | 0 | 48.39 / 9.89 | 60.2 |
| [重錘側翻](../../../Art/_incoming/motion814/814b/check-1798383116464/summary.json) | 8.78 | 30.01047 | 30.00010 | 47.74 | 40.51 | 88.76 | 1 | 104.29 / 0.28 | 61.4 |
| [雙持閃避與衝刺](../../../Art/_incoming/motion814/814b/check-1798383149798/summary.json) | 8.33 | 29.97518 | 29.95462 | 37.95 | 39.52 | 105.75 | 1 | 100.89 / 29.80 | 56.4 |
| [雙持輪斬落地](../../../Art/_incoming/motion814/814b/check-1798383182822/summary.json) | 8.68 | 30.00782 | 29.99859 | 36.66 | 42.00 | 74.51 | 2 | 301.52 / 0.00 | 62.2 |
| [持武煞停](../../../Art/_incoming/motion814/814b/check-1798383216032/summary.json) | 8.27 | 30.00858 | 29.99738 | 68.50 | 39.97 | 136.80 | 3 | 209.79 / 0.00 | 56.4 |

All 5,082 intervals are ordered with zero worker errors. Both rate and debt windows pass in 1/7 cases. Continuity passes in 0/7. Of 12 intervals above two ticks, 5 are in the first three ticks.

The longest interval occurs at tick 274 of walk. After sampling, 190.90 ms elapsed until the last lane published and 0.10 ms until render entry. Wall times include scheduling. They do not establish CPU time per solver.

### 814C

| Sequence | Load s | Cold FPS | Warm FPS | First ms | P95 ms | Worst ms | Over 66.67 ms | Peak / end debt ms | Host CPU % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [雙持閃避與衝刺](../../../Art/_incoming/motion814/814c/check-1798383604611/summary.json) | 8.87 | 29.99803 | 29.99936 | 66.63 | 42.81 | 67.67 | 1 | 91.96 / 4.93 | 44.4 |
| [重錘側翻](../../../Art/_incoming/motion814/814c/check-1798383638044/summary.json) | 8.99 | 30.02017 | 30.00685 | 37.50 | 44.52 | 68.07 | 1 | 82.06 / 0.02 | 46.9 |
| [軍旗衝刺](../../../Art/_incoming/motion814/814c/check-1798383671622/summary.json) | 9.40 | 30.00944 | 30.00261 | 31.97 | 42.80 | 61.65 | 0 | 58.38 / 0.02 | 45.1 |
| [持武煞停](../../../Art/_incoming/motion814/814c/check-1798383705528/summary.json) | 8.82 | 27.41511 | 27.06730 | 35.90 | 53.38 | 387.51 | 20 | 2274.10 / 2274.10 | 49.2 |
| [walk](../../../Art/_incoming/motion814/814c/check-1798383741169/summary.json) | 8.98 | 29.99225 | 30.01841 | 43.09 | 39.98 | 72.82 | 1 | 56.38 / 9.25 | 68.7 |
| [大劍架勢與撥擋](../../../Art/_incoming/motion814/814c/check-1798383774832/summary.json) | 8.74 | 28.05624 | 27.97992 | 42.07 | 53.23 | 240.08 | 15 | 2015.98 / 1677.56 | 71.2 |
| [雙持輪斬落地](../../../Art/_incoming/motion814/814c/check-1798383809758/summary.json) | 9.21 | 30.01763 | 30.00041 | 49.56 | 40.34 | 289.54 | 6 | 315.08 / 0.15 | 77.8 |

All 5,082 intervals are ordered with zero worker errors. Both rate and debt windows pass in 3/7 cases. Continuity passes in 1/7. Of 44 intervals above two ticks, 5 are in the first three ticks.

The longest interval occurs at tick 517 of 持武煞停. After sampling, 3.27 ms elapsed until the last lane published and 350.25 ms until render entry. Wall times include scheduling. They do not establish CPU time per solver.

### 814D

| Sequence | Load s | Cold FPS | Warm FPS | First ms | P95 ms | Worst ms | Over 66.67 ms | Peak / end debt ms | Host CPU % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [walk](../../../Art/_incoming/motion814/814d/check-1798384205216/summary.json) | 8.41 | 30.01176 | 29.99994 | 38.76 | 38.35 | 236.28 | 1 | 229.39 / 0.17 | 59.7 |
| [軍旗衝刺](../../../Art/_incoming/motion814/814d/check-1798384238267/summary.json) | 8.75 | 30.01327 | 30.00121 | 87.50 | 41.92 | 87.50 | 1 | 115.56 / 0.00 | 64.1 |
| [大劍架勢與撥擋](../../../Art/_incoming/motion814/814d/check-1798384271509/summary.json) | 8.36 | 30.01585 | 29.99799 | 36.36 | 40.69 | 145.09 | 4 | 217.07 / 0.00 | 58.9 |
| [重錘側翻](../../../Art/_incoming/motion814/814d/check-1798384304393/summary.json) | 9.01 | 30.01213 | 30.01165 | 35.40 | 39.21 | 82.59 | 2 | 58.54 / 0.00 | 60.7 |
| [雙持閃避與衝刺](../../../Art/_incoming/motion814/814d/check-1798384337873/summary.json) | 8.45 | 30.00967 | 29.99637 | 40.33 | 40.74 | 189.42 | 2 | 207.42 / 0.94 | 55.8 |
| [雙持輪斬落地](../../../Art/_incoming/motion814/814d/check-1798384370923/summary.json) | 8.59 | 30.00936 | 30.00260 | 37.67 | 41.10 | 66.96 | 1 | 284.51 / 0.00 | 59.8 |
| [持武煞停](../../../Art/_incoming/motion814/814d/check-1798384404000/summary.json) | 8.22 | 30.01338 | 29.99970 | 33.30 | 38.52 | 72.94 | 1 | 64.56 / 0.07 | 61.3 |

All 5,082 intervals are ordered with zero worker errors. Both rate and debt windows pass in 3/7 cases. Continuity passes in 0/7. Of 12 intervals above two ticks, 4 are in the first three ticks.

The longest interval occurs at tick 256 of walk. After sampling, 208.68 ms elapsed until the last lane published and 0.08 ms until render entry. Wall times include scheduling. They do not establish CPU time per solver.


### 814D observations

The [seven live sequences](../../../Art/_incoming/motion814/814d/timing/evidence.json) finish with 0 to 0.94 ms of outstanding work. They still fail sustained 30 FPS. The same screen recorded 15 intervals above two ticks in 813B and 12 in 814D. Four of the 12 occur in the first three ticks. Across the 12, the largest measured segment was waiting for the last worker seven times, delivery after completion three times and the time to dispatch twice. The longest interval in the walking control includes 208.68 ms waiting for the last worker after the main-thread sample. The control alone rules out explaining all stalls by attack timing. The host loads differ. No browser scanout or hardware guarantee is inferred.

[Replayed control](../../../Art/_incoming/motion814/814d/parity.json) matches 37 of 37 bone and name-sorted position hashes, body and worker counts, across 439 visible meshes. Raw traversal-order position hashes differ at all 37 samples. [Dressed transitions](../../../Art/_incoming/motion814/814d/timing/joins.json) repeat the same-actor wrist check. See [jump](../../../Art/_incoming/motion814/814d/check-1798384436757/adv_sword_2h_jump-27-4.jpg), [crouch](../../../Art/_incoming/motion814/814d/check-1798384436757/adv_sword_2h_crouch-35-8.jpg) and [alert](../../../Art/_incoming/motion814/814d/check-1798384436757/adv_sword_2h_watch-31-10.jpg).

The six [forward rolling strikes](../../../Art/_incoming/motion814/814d/check-1798384456354/poses.json) reached the correct tools and sampled ticks 46, 48 and 51. The default front view crops the extended weapon at this resolution. Use the room wheel to widen the view. [Hammer](../../../Art/_incoming/motion814/814d/check-1798384540511/atk_axe_hammer_2h_roll-48-3.jpg) and [scythe](../../../Art/_incoming/motion814/814d/check-1798384540511/atk_scythe_roll-51-20.jpg) fit in the wider diagnostic. The [banner tip](../../../Art/_incoming/motion814/814d/check-1798384540511/atk_banner_2h_roll-46-22.jpg) still extends outside the right edge. These are inspection frames from sequential stepping. Timing comes only from the uninterrupted live tests.

### Reproduction

To regenerate the six changes on a fresh copy of the authoring inputs, run motion814_recovery.py after the three weapon studies. The recovery builder refuses to replace a completed receipt. Run motion814_velocity.py and motion814_stance_check.py on the verified room. Use motion814_compare.py for a compact comparison across all three preserved batches.

## Recheck

From the project root, use the same dedicated browser on 19383. Set `$env:ROOM814='814d'` in PowerShell. Use `python -B -X utf8 tools/acg-character/motion814_verify.py` to verify live inputs and all channel arrays. If the room is offline, use `python -B -X utf8 tools/acg-character/motion814_stage.py --serve`. The bare builder refuses to replace an existing room. For existing evidence use `python -B -X utf8 tools/acg-character/motion814_results.py`. For a new serial run after any prior workers exit, set a new `BATCH814` name and invoke `motion814_review.py` with the desired preset names. Keep test output under its own tag and preserve the comparison failures.
