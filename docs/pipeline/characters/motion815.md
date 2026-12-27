# Amemori 815F · connected weapon attacks

[Open 815F](http://127.0.0.1:19672/) · [814D control](http://127.0.0.1:19663/) · [Live review](../../../Art/_incoming/motion815/815f/timing/review.log) · [Selected fitting Release 326](release326.md)

Open the presets in the third tab. Try the greatsword low strikes, hammer roll, paired lateral rolls, sword and shield jumps, greatsword dash, rifle retreat and spear sweeps. For a manual branch, open the weapon in the first tab and choose the matching attack during the start of the movement.

This is a local room study built from [814D](motion814.md). The source player starts with 98b97dc0 and the GLB starts with 4651bef7. The original rig, scene, skins, materials and images remain intact. The room has 1,653 GLB takes including 742 additions, 264 revisions and 647 unchanged original takes. The room adds a separate sleeve calibration. No player save, shared room file, adoption pointer, Drive asset, export or Unity gameplay logic was updated.

## Joins

The [authored motion set](../../../Art/_incoming/motion815/815f/sources.json) contains 129 original inputs. The [two-handed](../../../Art/_incoming/motion815/heavy/README.md), [paired, single and empty-hand](../../../Art/_incoming/motion815/blades/README.md) and [ranged and special](../../../Art/_incoming/motion815/mobile/README.md) studies cover 40 choices plus three short grip variants. The low rising cut loads through the bent legs and unwinds through the trunk. Ranged equipment uses the carried item at close range for the new cuts. The existing shots keep their release cues. No game animation or footage was imported.

[The route table](../../../Art/_incoming/motion815/815f/routes.json) names the actual source of each attack. Time below is given in 30 Hz ticks. The [reopened model](../../../Art/_incoming/motion815/815f/blades-verify.json) checks the entire shared interval, including native samples between ticks.

| Entry | Routes | Common motion |
| --- | ---: | --- |
| Equipped or empty-hand idle | 184 | First 2 ticks on 98 routes or 4 ticks on 86 routes, then preparation |
| Crouch | 43 | Ticks 32 through 36, then the upward strike |
| Sneak | 43 | Ticks 16 through 20, during the low step |
| Roll | 172 | First 21 of 78 ticks, 26.9% |
| Jump | 180 | First 18 of 68 ticks, 26.5% |
| Run | 46 | First 18 of 66 ticks, 27.3%. The short fist dash uses 6 of 21 ticks, 28.6% |

Left and right follow the actor. Each side jump or roll branches into the corresponding lateral cut. Front branches retain the weapon's forward attack. The extra backward attacks use the rising cut. In a sequence the mixer switches at the last common tick. Early manual input continues at the next matching local tick. A late airborne input waits for landing before transitioning. Complete standing attacks use the same weapon's idle. Loop and finish segments stay connected to the previous strike. Catch and flight phases remain inside their parent action.

The [mixer](../../../tools/acg-character/motion815_mix.py) keeps the same physical owner during matching steps and sheathe/draw changes. The left blade on the dual flurry has the same grip point and shaft as idle, with the edge turned by 180 degrees during the attack. The blade now turns through the preparation and rotates back during the recovery. Long and short heads share this rule.

## Checks on the staged room

- [Direction and travel](../../../Art/_incoming/motion815/815f/directions.json) checks 293 movement paths and 430 new strike events. At contact the diagnostic measures the signed velocity relative to the hips, using a weapon point for the seven long-weapon choices and the working wrist elsewhere. A positive value measures direction only.
- [Grip comparison](../../../Art/_incoming/motion815/815f/props.json) uses the primary held pose, the bow's native 30 Hz poses, or the hand mount matrices. It omits deployed projectiles, cord dynamics and individual finger pressure.
- The 815C right rolls exposed ground crossings. The [long-weapon adjustments](../../../tools/acg-character/motion815_heavy_roll.py) solve both palms and shaft together. The [short-weapon adjustments](../../../tools/acg-character/motion815_blades_roll.py) rotate the two upper arms independently. The [ranged adjustments](../../../tools/acg-character/motion815_mobile_roll.py) use a common upper-body curve for both takes and a separate shoulder turn for the blowgun. All use the same original hip path and inversion. New input curves come from the uncorrected traversal so each correction runs once.
- The ground checks cover [28 two-handed clips](../../../Art/_incoming/motion815/815f/heavy_roll.log), [32 close-combat clips with 212 hand and head cases](../../../Art/_incoming/motion815/815f/blades_roll.log) and [108 mobile clips](../../../Art/_incoming/motion815/mobile/roll-packed-815f.json). The regular samples cover both side rolls and their attacks. The clearance refers to the checked weapon geometry. It does not measure body contact, cloth penetration, fingers, stowed items or every point between the samples.
- The source studies contain separate self-contact screens. The ranged revision rechecked 72 of 567 poses and reduced 15 marked poses to zero within that subset. The remaining 495 poses and the newly mixed takes have no complete surface clearance result. Keep the 814D long-shaft crossings and defensive wrist and center offsets open. Inspect the right banner roll around tick 15 for a rapid arm turn and the hammer rising cut for wrist bend.

## Live playback

The [player](../../../tools/acg-character/motion815_perf.py) keeps the fixed step, full mesh and collision data, original solver iterations and live remount. The [sleeve kernel](../../../tools/acg-character/motion815_kernel.py) traverses contiguous rows while preserving the accumulation order within each column. Inactive rigid trajectories use lossless Float64 storage. Hair and skin interpolation retain the weight and dot product order. Initial work uses disposable actors. The live actor starts at time zero with its own history. Each fresh render still requires a completed body step and three matching garment worker tickets.

The [parity probe](../../../Art/_incoming/motion815/815f/timing/parity.json) compares against the 814D walking control. The probe uses named meshes because the traversal order differs. The unsorted position digest differs at all 37 samples. The named positions, bones and step counters agree at all 37 samples with 439 visible meshes per sample. This limited comparison does not establish pixel parity or full-action contact safety.

The [review monitor](../../../tools/acg-character/motion815_review.py) reuses the 812 verification rules at 1×. Every window contains 726 intervals starting at the first submitted pose. The warm window starts after 96 steps. Both windows must meet the existing rate and debt limits. A render gap above two ticks (66.67 ms) prevents a continuous pass even if the average reaches 30. The receipts measure WebGL submissions. Display scanout timing is unverified.

Experimental variants are retained locally. The 815P and initial 815 async waits had poor cold throughput. 815B restored synchronous waits in the physics workers and changed the sleeve traversal. 815C added scalar hair interpolation and picker indexing. 815D added staged prop preparation, side-roll clearance and camera tracking. Its eight timed runs had 31 gaps above two ticks and zero continuous passes. 815E added scalar skin projection and an extra renderer compilation. Its first few runs showed excess startup debt and rates above the upper limit. 815F keeps skin projection, removes that extra compilation, shortens the busy wake window and changes tab layout isolation. Host contention and start order varied. No single timing comparison establishes causation.

## Room results

The [served model and player](../../../Art/_incoming/motion815/815f/blades-verify.json) begin with 446e8e3e and b6ed39f0. All 34,876 common pose samples matched on the checked hip and quaternion channels. All 653 weapon-bearing routes passed the mount and rigid-pose comparison. The maximum absolute difference was 3.58e-08. No direction flags remained. The lowest sampled side-roll weapon points were 0.547 mm for the two-handed group, 17.42 mm for close combat and 21.02 mm for ranged tools. The narrow axe clearance deserves another ground check if the surface changes.

The [button check](../../../Art/_incoming/motion815/815f/check-1798387089838/menu.json) found 24 required controls on each of 40 loadouts. The [manual sequence](../../../Art/_incoming/motion815/815f/check-1798387089838/steps.json) ran 944 diagnostic ticks on the same actor with 8 matched inputs. The left blade's [measured turn](../../../Art/_incoming/motion815/815f/check-1798387089838/edge.json) goes from 0 degrees at tick 2 to 180 degrees at tick 18 and 3.46 degrees at tick 69. The largest measured step is 22.43 degrees. These manual steps are separate from the timed runs.

Inspect the [hammer strike](../../../Art/_incoming/motion815/815f/check-1798387089838/atk_axe_hammer_2h_roll-46.jpg), [rising cut](../../../Art/_incoming/motion815/815f/check-1798387089838/atk_sword_2h_sneak_rise-35.jpg), [right roll](../../../Art/_incoming/motion815/815f/check-1798387089838/adv_dual_roll_right-18.jpg), [left jump attack](../../../Art/_incoming/motion815/815f/check-1798387089838/atk_sword_shield_guard_jump_left-36.jpg) and [banner inversion](../../../Art/_incoming/motion815/815f/check-1798387089838/adv_banner_2h_roll_right-15.jpg). The camera follows fore and aft roll travel. The hammer head now fits inside the tested front view.

[All seven live presets and the walk control](../../../Art/_incoming/motion815/815f/timing/launches.json) played the requested takes in order. The [timing evidence](../../../Art/_incoming/motion815/815f/timing/evidence.json) covers 5,808 intervals, 25 gaps above two ticks and one continuous pass in eight runs. Low-priority asset checks overlapped the walk and the beginning of the greatsword test. They ended before the remaining six runs. The results reflect this host and this run.

| Sequence | Cold FPS | Warm FPS | Cold P95 ms | Max ms | Gaps | End debt ms | Continuous |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| walk | 30.03134 | 30.00371 | 40.21 | 54.27 | 0 | 0.57 | Pass |
| Greatsword low strikes | 28.41657 | 29.17101 | 47.20 | 242.18 | 11 | 1359.93 | Open |
| Hammer front roll | 30.03037 | 30.62425 | 41.93 | 175.81 | 5 | 1.31 | Open |
| Paired side rolls | 30.02505 | 30.03743 | 41.62 | 101.02 | 1 | 0.04 | Open |
| Sword and shield side jumps | 30.02750 | 29.99689 | 41.60 | 237.34 | 3 | 1.35 | Open |
| Greatsword dash | 30.01609 | 29.99724 | 41.63 | 71.83 | 1 | 0.60 | Open |
| Rifle back jump and roll | 30.01338 | 29.99582 | 39.25 | 64.59 | 0 | 1.91 | Open |
| Spear sweeps | 30.03054 | 29.99775 | 43.69 | 178.62 | 4 | 0.58 | Open |

The first greatsword run ended 1,359.93 ms behind. In the [isolated repeat](../../../Art/_incoming/motion815/815f/isolated/evidence.json) the offline checkers had exited. Walking reached 30.02163 cold and 30.01715 warm with four gaps and a 170.125 ms peak. The two rising strikes reached 30.01735 cold and 30.00319 warm with two gaps and a 327.100 ms peak. End debt was 0.25 and 1.67 ms respectively. Neither repeat passed continuously.

In [18 of the 25 gaps](../../../Art/_incoming/motion815/815f/timing/gaps.json) the longest interval ran from the end of sampling to the last garment worker completion. Five were longest during delivery and two before stepping. In the [isolated repeat](../../../Art/_incoming/motion815/815f/isolated/gaps.json) the longest gap occurred in the sneaking step at tick 644. That frame spent 296.14 ms between sampling and the last completion, with 5.02 ms in render. The timings include scheduling delays. An incident-time CPU and worker trace would distinguish preemption from expensive solver work. The original gate remains open.

## Reopen

Run from the repository root. The local server uses only the isolated stage. Start the serve command in a separate terminal if the room is offline. A rebuild requires a fresh stage, the pinned 814D source, the authored inputs, and the 815 kernel. Preserve all previous folders.

```powershell
$env:ROOM815 = '815f'
python -B -X utf8 tools/acg-character/motion815_stage.py --serve
```

```powershell
$env:ROOM815 = '815f'
python -B -X utf8 tools/acg-character/motion815_stage.py --verify
python -B -X utf8 tools/acg-character/motion815_blades_verify.py 815f
python -B -X utf8 tools/acg-character/motion815_verify.py
python -B -X utf8 tools/acg-character/motion815_props.py
python -B -X utf8 tools/acg-character/motion815_heavy_roll.py 815f
python -B -X utf8 tools/acg-character/motion815_blades_roll.py
python -B -X utf8 tools/acg-character/motion815_mobile_roll.py 815f
```

For a separate focused run, reuse the existing debugging browser on port 19383. Each batch creates a new evidence directory. Keep other captures out of the same room until the worker exits.

```powershell
$env:ROOM815 = '815f'
$env:BATCH815 = 'review-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
$runs = Get-Content -Raw -Encoding utf8 Art/_incoming/motion815/815f/timing/review.json | ConvertFrom-Json
$tasks = @($runs.task)
if ($tasks.Count -ne 10) { throw 'Incomplete source task list' }
python -B -X utf8 tools/acg-character/motion815_review.py @tasks
if ($LASTEXITCODE) { throw 'Review failed' }
python -B -X utf8 tools/acg-character/motion815_launches.py
```

The shared paint Release verifier had already reported shared room or rollback drift before this study. The separate Astra check passed. Preserve that discrepancy for the release owner. Stage verification checks 814D and this local sibling independently. Visual approval, full dressed contact checks, in-game attacks and broader adoption remain separate.
