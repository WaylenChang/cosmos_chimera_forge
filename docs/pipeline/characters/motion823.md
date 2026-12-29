# Amemori 823F · wrist, support and transition review

[Open 823F](http://127.0.0.1:19709/) · [822D control](motion822.md) · [570 wrist comparisons](../../../Art/_incoming/motion823/823f/wrists.csv) · [All actions](../../../Art/_incoming/motion823/823f/actions.csv) · [Paired results](../../../Art/_incoming/motion823/823f/pairs.json) · [Live preset status](../../../Art/_incoming/motion823/823f/combos/status.json)

This isolated study uses the original fitting player. 822D remains on 19703. The model changed from 57aec02f to b6b51e60. No change to Release 326, saves, Drive, Unity, loadouts, clock, collision settings or pose interpolation. 823 through 823E are diagnostic trials. Use 823F for review. No visual adoption or export is implied.

## Recovery of the 822D batch

The [first run](../../../Art/_incoming/motion822/822d/combos/progress.log) stopped on zero-based slot 82. The first generic queue, 走跑交替, remounts the view on start. Replaying from 82 confirmed that the old probe held the previous instance. The [recovery probe](../../../tools/acg-character/motion823_presets.cjs) accepts a new supported view with the expected starting clip and skeleton only at preset launch. Any in-preset replacement, missing render, non-finite pose, skipped body or worker step, wrong slot or missing wrap still fails.

Rechecked the first 82 original records against the raw files, replayed [the last nine](../../../Art/_incoming/motion822/822d/check-1798428756273) using the same Chrome process and verified every sample in both sets. The interrupted log is retained. The [merged review](../../../Art/_incoming/motion822/822d/combos-recovered/verified.json) covers 91 presets, 34,368 controlled ticks and 415 transitions including wrap. There are 145 angular flags. Of these, 56 windows include an exchange. There are also 87 hip relocations over 95 mm and 1,953 within-clip sole steps over 20 mm. See [all 415 windows](../../../Art/_incoming/motion822/822d/combos-recovered/handoffs.csv). Negative peak offsets can occur during sheathing or drawing. The largest angular change of 190.20° per tick occurs during the bow and spear exchange. Review the runtime hand rollback separately from the authored GLB.

## Constraints and changes

- [Stage](../../../tools/acg-character/motion823_stage.py) verifies the 822D model and player, creates a sibling with separate replacements and preserves timestamps, prop tracks, translations, fingers, playback logic and event metadata. The [audit](../../../tools/acg-character/motion823_check.py) reopens both GLBs. It recomputes the same 821E support intervals and belt speeds used for 822D and checks the original [angle definitions](../../../tools/acg-character/motion822_body.py).
- The [arm fit](../../../tools/acg-character/motion823_arms.py) keeps the full palm transform as the target at each native key. Clavicle and elbow motion share the correction under three fixed lengths. Filter the correction in the moving torso frame. Preserve elbow side near extension. The [angular pass](../../../tools/acg-character/motion823_fair.py) removes common twist and moment from impulse corrections before length projection. It operates on local rotations while preserving the full hand trajectory. The method does not freeze a wrist component at a threshold.
- [Residuals](../../../tools/acg-character/motion823_polish.py) use local bends, swivel at the shared crouch offset and coordinated forearm motion on the right greatsword sweep. [Segment alignment](../../../tools/acg-character/motion823_segments.py) carries the solved loop pose into opening and recovery. [Support IK](../../../tools/acg-character/motion823_support.py) moves the shoe along the ground and solves the knee with its original pole. It keeps shoe orientation and height, protects shared knots and leaves long, low transfers partially mobile. The sprint closes the outgoing right leg separately.
- Early fits increased arm impulses. Independent segment corrections also opened a large whirlwind gap. Those fits were superseded. The final model changes 926 of 1,653 takes. All 406,466 native keys were scored. All 668 branches, 34,876 shared keys, 653 held prop prefixes and 430 direction checks passed their structural or direction screens. This does not certify visual grip, clearance, contact or arbitrary mixer poses.

## Paired screens

| Measure | 822D | 823F |
| --- | ---: | ---: |
| Wrist deviation outside −35° to +22°, takes | 570 | 404 |
| Deviation samples summed over both hands | 88,859 | 25,570 |
| Deviation excess summed in degree seconds | 8,855.88 | 3,363.55 |
| Wrist flexion outside −80° to +90°, takes | 144 | 92 |
| Elbow over 150°, takes | 3 | 0 |
| Equipped high boundary elbows and abrupt reversals across shoulder height | 0 | 0 |
| Flat contact drift over 20 mm, 1,616 scorable takes | 561 | 388 |
| Joint impulse flags | 174 | 84 |
| Repeat boundary flags, 306 loops | 9 | 4 |
| Authored branch flags, 668 routes | 10 | 9 |
| Ankle pitch flags | 1,421 | 1,420 |

[Wrist metrics](../../../Art/_incoming/motion823/823f/wrists.json) use the worst excess beyond either limit across both hands and the sum of positive excess divided by each clip's native rate. All 570 improve on both measures. 166 are clear, 568 have fewer offending samples. Both airborne dual loops retain all 130 offending samples each, even as peak excess drops from about 49.91° to 48.52°. On the straight wheel the total extra reach from clavicle to wrist is only about 0.33 mm at the measured extreme. Further correction may require reauthoring the grasp with the blade and fingers. Review the two full flurries and the medium sword guard first. The 570-row file is ordered by remaining degree seconds.

Across these takes, peak palm position, orientation and velocity differences are 0.000506 mm, 0.000113° and 0.000063 m/s at native keys. These checks protect reach and timing. Shoulder-relative elbow spans measured as the bounding-box diagonal changed by −65.7 to +72.5 mm, with median zero. Check forearm volume and shoulder travel in motion, especially under sleeves. No full skin or weapon collision pass was run. A passing angle screen alone does not establish natural movement.

Drift fell by more than 0.01 mm on 431 clips and increased by that amount on none. The left dash remains at 400.96 mm, down from 452.65 mm. Greatsword dash remains at 166.44 mm. Four whirlwind loops retain velocity flags. Backward rolls dominate the remaining branch flags. Some individual angular deltas rose, including about 15° on short one-hand fronts. Check the full entry and recovery even when a take stays under threshold.

## Room evidence

[Raw joins](../../../Art/_incoming/motion823/823f/raw-joins.json) retain all 415 slots. Before blending, one additional loadout change is flagged between sniper parry and cannon guard. Two mixer flags cleared. The [paired dressed replay](../../../Art/_incoming/motion823/823f/mounted.json) covers 950 ticks per version and 23 aligned windows after input 43. Flags fell from nine to seven with no newly flagged window. Peak step fell from 54.34° to 49.25°. Peak angular delta rose from 33.61° to 36.34° on the greatsword dash. [The dash](../../../Art/_incoming/motion823/823f/check-1798428960932/大劍拖地與起劍-b.jpg) crops the tip. [Paired blades](../../../Art/_incoming/motion823/823f/check-1798428960932/雙持上撈與輪斬-b.jpg) obscure part of the face.

The [1× submission audit](../../../Art/_incoming/motion823/823f/live/review.json) failed continuous playback on both sequences. Cold and warm greatsword rates measured 29.993 and 29.980 FPS, with four gaps over 66.67 ms and a 158.24 ms maximum. Paired blades measured 30.027 and 30.007 FPS, six gaps and a 126.23 ms maximum. Across 1,452 intervals there were ten long gaps. Controlled ticks do not measure playback speed.

The [823F background log](../../../Art/_incoming/motion823/823f/combos/progress.log) and [status](../../../Art/_incoming/motion823/823f/combos/status.json) are authoritative for the new 91-preset run. Only a complete state and a verified.json with all 415 comparisons establish coverage. The [worker](../../../tools/acg-character/motion823_batch.py) publishes results as they arrive. At completion it rechecks each frame, pairs each window by preset and slot with the recovered control and writes handoffs.csv. The watchdog reports worker failure or a 440 s stall in the log and requests a Windows desktop warning. Inspect surviving children before any restart.

## Reproduction

From tools/acg-character set ROOM823 to 823f. Run Python with -B -X utf8. Use motion823_stage.py --verify to check the served pair or --serve only for a stopped server. Use motion823_check.py, motion823_detail.py and -m unittest test_motion823 to check the reopened pair. Run motion823_room.py --raw for mixer inputs. For a separate mounted trial use --capture on the existing port 19383 Chrome session. Run motion823_review.py with the quoted names 大劍拖地與起劍 and 雙持上撈與輪斬 under a fresh BATCH823. Keep browser jobs sequential. The full run uses motion823_batch.py. Recovery ranges respect FIRST822 and END822, zero based and end exclusive. Preserve all prior evidence.
