# Amemori 822D · gait and transition review

[Open the study](http://127.0.0.1:19703/) · [821E control](motion821.md) · [All 1,653 actions](../../../Art/_incoming/motion822/822d/actions.csv) · [Paired measurements](../../../Art/_incoming/motion822/822d/pairs.json) · [Summary](../../../Art/_incoming/motion822/822d/summary.json)

This is an isolated fitting room. The 821E model starts with 0ad9fdb7 and its player with 713af921. The 822D model starts with 57aec02f and its player with b5b2aae1. The study changes 1,576 takes. It preserves 77 takes, the rig, all original key clocks, translations, authored events, finger curves, prop data, controls and live physics. Release 326, saves, Drive and Unity remain untouched.

## Evidence used before editing

- [AAPM&R gait review](https://now.aapmr.org/biomechanics-normal-gait/) distinguishes steps from strides and stance from recovery. The walking stance reference includes heel and toe contact. A flat shoe interval is shorter. [Running duty and flight](https://pubmed.ncbi.nlm.nih.gov/27501719/) depend on the task. Never manufacture double support in a running take.
- [Pelvic and thoracic coordination](https://pubmed.ncbi.nlm.nih.gov/17669652/) varies with walking speed. [Arm swing and pelvic motion](https://pubmed.ncbi.nlm.nih.gov/28958710/) and [head stabilization](https://pubmed.ncbi.nlm.nih.gov/15132026/) informed the counter-rotation and partial compensation. Keep target-directed head turns.
- [Proximal to distal timing](https://pubmed.ncbi.nlm.nih.gov/30279937/) depends on the action and measured event. The chosen time offsets are animation choices. The study uses 821E weapon intent and event timing. It has no new weapon-specific motion capture.
- [CDC joint measurements](https://archive.cdc.gov/www_cdc_gov/ncbddd/jointrom/index_1704899060.html) and the [goniometry tables](https://fadavispt.mhmedical.com/content.aspx?bookid=2124&sectionid=158980269) informed the review ranges. The local rig axes, bone proportions and angle conventions differ from clinical measurements. These are screening and optimization parameters.

## Method

1. Read [the original player and GLB](../../../tools/acg-character/motion822_stage.py) together. Verify the unchanged sibling before replacing its own file entries. Reconstruct 23 major joints including root translation and occasional upper-leg translations. Preserve all 30, 120 and 240 Hz source clocks.
2. Derive [per-take parameters](../../../Art/_incoming/motion822/822d/plans.json) from 821E. Estimate repeated steps from the dominant alternating foot cycle. Estimate a virtual ground speed from the median low-foot speed on the travel axis. Step length in metres is speed times 60 divided by steps per minute. Signed belt motion stays separate from authored root travel. Nonperiodic actions use zero cyclic cadence and length. Entry attacks inherit the parent gait only during the shared approach. Ranged attacks that keep running use the full treadmill interval. The pelvis-to-neck sagittal angle gives median and extreme lean in degrees. A roll can cross the signed angle discontinuity.
3. [Check angles](../../../tools/acg-character/motion822_body.py) from the posed segments and bind frames. Project forearm direction in the palm basis, reversing the radial sign on the right. Screen ulnar and radial deviation separately from flexion. An oblique wrist can still bend past 90°. Near a sideways palm the second angle is ill-conditioned. Bending magnitudes alone cannot determine a backward elbow.
4. [Solve the legs](../../../tools/acg-character/motion822_solve.py) at native keys with a two-link ankle target, preserved pole, bounded reach and blended release. Keep the original hip FK, add thigh drive with delayed lower-leg recovery on recurring strides and settle residual stance errors after filtering. Avoid moving an already planted shoe for an ankle correction. Stance windows come from 821E for both runs. Use heel and forefoot proxies at −45 and +105 mm from the ankle. Both points must be within 18 mm of the floor with under 26 mm of height difference. Use a tighter 6 mm window on the flat procedural strides to exclude early swing. The mask requires roughly 60 ms of sustained contact. Missing support is unscored. Sliding, rolling and moving into a lunge can trip this screen.
5. Twist the pelvis around its spine attachment and counter-rotate the spine and chest around their child axes. Restore the upper chest frame before fitting held arms. Attenuate head oscillation by up to 36% on gaits. Preserve intentional looks and target motion on other actions.
6. For free arms, use partial delays of 25 and 50 ms rounded to the native grid. For held arms, lag the elbow plane and forearm roll by approximately 24 and 45 ms, keep both hand frames fixed and compensate through the clavicle for overfolded elbows. Revert unsafe corrections. Carry swivel and limb velocity out of shared entries. The offsets are filter inputs. They do not assert a specific ordering of peak speeds on every throw.
7. [Reopen and compare](../../../tools/acg-character/motion822_check.py) the same 406,466 time samples. Radial limits are −35° to +22°, flexion −80° to +90°, elbow 0° to 150° and knee 0° to 155°. Other ranges live in the same module as the angle calculations. The ROM arrays record minimum, maximum, out-of-range sample count and worst tick. Grip, support, joint limits and trajectory continuity can conflict. Preserve those conflicts for review.

## Automated screens

The CSV lists every stable clip ID. Drift is peak horizontal displacement in mm from the first sample of each flat interval. The joint step uses the shortest relative rotation. Angular delta compares consecutive rotation vectors in the parent frame. A wrap compares terminal and initial orientation and both neighboring velocities. The raw endpoint comparison runs on every clip. The loop column identifies the expected repeat set. Root travel is allowed. The hip screen checks changes of translation per tick.

| Screen | 821E | 822D |
| --- | ---: | ---: |
| Flat support drift over 20 mm, 1,616 scorable clips | 685 | 561 |
| Joint step over 45° or angular delta over 25° at 30 Hz, or native step over 20° on higher-rate curves | 274 | 174 |
| Expected loop gap over 3°, velocity change over 12° per tick or hip delta over 25 mm per tick, 306 loops | 14 | 9 |
| Same screen at 668 authored branches | 55 | 10 |
| Elbow over 150° | 19 | 3 |
| Wrist deviation outside range | 570 | 570 |
| Wrist flexion outside range | 147 | 144 |
| Ankle pitch outside range | 1,423 | 1,421 |

There were no new flagged takes in these aggregate motion screens. Drift worsened by more than 1 mm on 31 takes, by at most 2.9 mm. Three previously flagged takes worsened by over 2° in angular delta. The greatest remaining drift is 452.65 mm on chr_atk_dash_l. Review dual lunges and backward ranged rolls before tightening the support mask. Elbow exceptions remain on chr_run and the blowgun block and parry. Wrist deviation samples fell from 103,430 to 88,859 across both hands. A large fraction of the catalog still exceeds the ankle envelope, especially in deep flexion. Check the character's heel rocker and actual boot mesh before interpreting the proxy as a physical violation.

| Greatsword | Steps/min | Step m | Median lean ° | Drift mm, 821E → 822D |
| --- | ---: | ---: | ---: | ---: |
| Walk | 100 | 0.595 | 24.04 | 72.29 → 5.45 |
| Run | 163.64 | 0.847 | 40.05 | 63.21 → 15.04 |
| Sneak | 75 | 0.268 | 31.98 | 16.52 → 5.59 |

[Shared keys](../../../Art/_incoming/motion822/822d/keys.json) matched across 34,876 samples on all 668 routes. All [653 prop prefixes](../../../Art/_incoming/motion822/822d/props.json) and [430 strike direction checks](../../../Art/_incoming/motion822/822d/directions.json) passed their inherited screens. The maximum equipped hand difference was 0.000502 mm and 0.000111° rounded upward at native keys. Both elbow endpoint and shoulder-crossing reversal screens stayed clear. This does not verify every working edge, finger contact, or arbitrary interrupt.

## Room and recovery

[Picker inventory](../../../Art/_incoming/motion822/822d/check-1798427374229/menu.json) covers 1,530 action buttons, 1,535 combo buttons and 91 presets. [All 415 raw joins](../../../Art/_incoming/motion822/822d/raw-joins.json) include the last-to-first transition of each preset. A raw gap before a mixer blend or physical exchange is only a diagnostic. [Paired mounted checks](../../../Art/_incoming/motion822/822d/mounted.json) include 950 consecutive dressed samples per version, walking, running, a reversal during a blend, greatsword and paired blades. The startup phases differed. Compare from the first input at index 43. Of 23 aligned windows, 13 flagged in 821E and nine in 822D. Peak joint step rose from 52.29° to 54.34°. Worst angular delta fell from 39.93° to 33.61°. The [dash view](../../../Art/_incoming/motion822/822d/check-1798427374229/大劍拖地與起劍-b.jpg) crops the greatsword tip. The [paired view](../../../Art/_incoming/motion822/822d/check-1798427374229/雙持上撈與輪斬-b.jpg) partially obscures the face. No exhaustive visual, skin collision, export or adoption approval is implied.

Earlier 822 introduced shoulder reversals and hand drift when blending individual torso channels. 822B restored the upper chest and improved branch velocity but added running drift. 822C reduced landing drift and elbow errors but changed some already stationary shoes and extrapolated the short unarmed dash through its plant. 822D protects those anchors and uses the earlier handoff to world travel on that punch. Keep the recorded trials separate.

## Fixed-step playback

[Timing](../../../Art/_incoming/motion822/822d/live/review.json) and [launch order](../../../Art/_incoming/motion822/822d/live/launches.json) are separate from controlled stepping. Both sequences played in order. Neither passed continuous 1× playback. Across 1,452 intervals there were 13 gaps over 66.67 ms with sequential body, render and three worker counters. Do not attribute stalls to a particular solver without tracing.

| Preset | Cold / warm FPS | Cold median / P95 / maximum ms | Peak / final debt ms | Gaps |
| --- | ---: | ---: | ---: | ---: |
| 大劍拖地與起劍 | 30.023 / 29.995 | 33.09 / 40.56 / 111.29 | 183.98 / 0.07 | 3 |
| 雙持上撈與輪斬 | 29.133 / 28.986 | 32.95 / 43.28 / 298.91 | 468.44 / 468.44 | 10 |

Use the [live batch state](../../../Art/_incoming/motion822/822d/combos/status.json), [progress log](../../../Art/_incoming/motion822/822d/combos/progress.log) and [measured transitions](../../../Art/_incoming/motion822/822d/combos/results.json) for the 91-preset dressed replay. Only completed rows count. Verify the terminal state, 91 presets and 415 handoffs before claiming coverage. Repeated IDs are resolved by queue position. Each record includes the return from last to first. Screen the last two ticks before entry, exchange and first 16 ticks. Keep the separate hip relocation and within-clip sole-step flags for manual review. Exclude arbitrary saved combos and other loadouts. Never infer continuity from a successful job exit.

## Reproduce

From tools/acg-character use Python with -B -X utf8. Run motion822_stage.py --verify on the running pair, or --serve if stopped. The default builder requires an unused destination. Use a new stage and port for edits. Keep controls, comparison trials and receipts. Run motion822_check.py on a fresh build, then motion822_direction.py and python -B -m unittest test_motion822. The first two write results in the study folder. The tests read existing results.

Use the dedicated Chrome on 19383. Run node motion822_views.cjs 822d for a new paired diagnostic folder. Use motion822_mounted.py with the 821e and 822d folder names, then motion822_joins.py with the 822d folder name. Run motion822_review.py with the two quoted preset names and a fresh BATCH822 for live timing. Run the submission audit with --expected 2. Keep capture, timing and batch jobs sequential.

Use motion822_batch.py for a fresh monitored run. On failure inspect the log and surviving processes, then set FIRST822 to the first incomplete zero-based index and END822 to the exclusive limit for a separate recovery directory. The monitor checks worker exit and 440 seconds without progress and requests a Windows warning on failure. Never restart a live capture or overwrite prior receipts.
