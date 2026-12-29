# Amemori 821E · weapon motion and upward cuts

[Open 821E](http://127.0.0.1:19699/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=atk_sword_2h_rise) · [820D control](motion820.md) · [Verification](../../../Art/_incoming/motion821/821e/integrity.json) · [Frame timing](../../../Art/_incoming/motion821/821e/live/review.json)

This is a local study in the original fitting room. The served player starts with 713af921 and the GLB with 0ad9fdb7. Use Actions for individual clips or Combos for 大劍上撈劈砍, 斧盾上撈劈砍, 雙持上撈與輪斬, 弓身法與反擊 and 投石索移動與反擊. Keep 820D, Release 326, the game, shared controls, saved combos and adoption pointers intact.

## Authoring decisions

The user requested elbows at or below their own shoulder at movement, idle and attack boundaries, no abrupt folding above the shoulder, smooth transfers and flexible wrists past 90°. Reserve reverse grips for dagger actions and 舞空輪斬. Cut upwards through the target with the working edge. Watch the pace of loading, acceleration, resistance, follow-through and recovery alongside the projected skeleton.

Three weapon passes share the original rig. The [heavy](../../../Art/_incoming/motion821/heavy/README.md), [blade](../../../Art/_incoming/motion821/blades/README.md) and [ranged](../../../Art/_incoming/motion821/ranged/README.md) notes describe the actual observations and analogies. The source material was local. It includes [existing projected landmarks](../../../Art/_incoming/motion794/references/), [video frame sequences](motion810.md#reference-timing) for greatsword, hammer and sword with shield, and an internal bow rehearsal. The delayed weapon head as the hips move, short drive into contact and longer recovery guided the curves. Flashes hide contact and 2D depth is ambiguous. No new external skeleton capture, direct footage for every weapon, or new in-game impact logic is claimed.

- [Heavy](../../../tools/acg-character/motion821_heavy.py) owns 108 attacks. Carry both palm sockets through the stroke, align the edge with transverse travel and keep the hammer and axe guide hand sliding back after impact. Rebuild the three staff casts with a forward hand orientation. The open greatsword support palm in defense rests on the broad face.
- [Single, shield and paired](../../../tools/acg-character/motion821_blades.py) owns 32 rising takes. Respect the shield, change the axe working face, avoid the handle at the sternum and stagger paired edges. In [40 measured passes](../../../Art/_incoming/motion821/blades/motion821e/result.json) speed builds to contact and drops after it. The one-hand sword tip at offsets −4, −2, 0, +2 and +4 ticks measures 4.59, 10.87, 15.12, 11.26 and 5.57 m/s. The [sampled blade screen](../../../Art/_incoming/motion821/blades/motion821e/contact.json) covers eight branches, 127 poses, bare body excluding the gripping hand, and shield or second blade.
- [Ranged and thrown](../../../tools/acg-character/motion821_ranged.py) evaluates 378 attacks across 27 loadouts. Drive the close strike through the torso, with a separate lighter brace or recoil for release. [108 rising and 162 lateral attacks](../../../Art/_incoming/motion821/ranged/check-821e.json) retained the intended direction through contact. All 270 close actions keep the positive direction over the measured window. The median rising speed increases from 1.869 to 2.503 m/s. The [270,286 primary grip samples](../../../Art/_incoming/motion821/ranged/grip-821e.json) preserve knuckle direction relative to the corresponding 820D idle. This cannot certify the original idle, support fingers, cord or independent digits.
- [Arm reconstruction](../../../tools/acg-character/motion821_arms.py) distributes roll after transporting the forearm with the swing. It moves the elbow around the shoulder-to-wrist line, retaining palm position and orientation. Where that circle cannot go low enough, carry the held bow and both wrists together, or rotate the loaded sling with its cord, pouch and held stone. Preserve released flight. Transport the outgoing swivel through the first ticks after a shared branch. At rapid shoulder crossings choose a smooth correction on the same circle.
- Move the segmented wheel seam to tick 12 of its airborne cycle. Start and finish together retain a 71-tick single turn. An inserted loop adds one further turn of 16 ticks. The segmented start, loop and finish now last 33, 16 and 38 ticks. This changes the length of saved sequences containing these segments, including the short variant. The [six event maps](../../../Art/_incoming/motion821/821e/wheel.json) change with their phases. The standalone wheel still lasts 71 ticks.

## Checks and limits

[Paired arm measurements](../../../Art/_incoming/motion821/821e/arms.json) cover all 1,468 equipped takes on 39 loadouts, including the two legacy 240 Hz idle tracks. Use the lower-arm joint as elbow and the upper-arm joint as the shoulder pivot in rig space. The 5,872 observations count two arms at two ends. Keep the 33 unarmed combat entries separate.

| Diagnostic | 820D | 821E |
| --- | ---: | ---: |
| Elbow endpoints above the shoulder | 236 | 0 |
| Greatest elbow height relative to shoulder at a boundary | +183.25 mm | −9.00 mm |
| Rapid reversals at a shoulder crossing, 30 Hz | 22 | 0 |
| Takes with a local arm or wrist step above 60° at 30 Hz | 20 | 0 |
| Peak local arm or wrist step at 30 Hz | 78.33° | 58.10° |
| Peak native arm or wrist step | 50.76° | 16.50° |
| Hip-relative elbow direction flags | 544 | 511 |
| Hip-relative hand direction flags | 678 | 672 |

The [screen](../../../tools/acg-character/motion821_check.py) compares adjacent velocity vectors. A dot product below −0.04 m²/s² flags a quick reversal. The shoulder check additionally requires a shoulder-height crossing in the same three samples, using shoulder-relative movement. Deliberate repeated thrusts, braking and spinning also generate hip-relative flags. Counts increased on 36 takes for elbows and 11 for hands, including 29 and 3 previously clear takes respectively. This measurement does not establish freedom from jitter. The 60° diagnostic is a comparison aid, not a wrist limit or an acceptance rule.

The reopened GLB has 1,204 revised takes and 449 unchanged. All 668 movement routes and 34,876 shared keys matched exactly. The [653 held prop prefixes](../../../Art/_incoming/motion821/821e/props.json) matched within numerical precision. [430 direction samples](../../../Art/_incoming/motion821/821e/directions.json) passed the existing direction screen. Some probes use wrists. Only a working-edge check establishes the actual cut. The take-level screen excludes arbitrary input phases, every intermediate pose between keys, all possible collisions and final artistic acceptance.

Earlier trials remain separate. The first 821 had the old axe clearance and an extra 24 elbow reversal flags across the catalog. 821B retained a fast forearm turn in three bow guards. 821C corrected the bow but cut off the axe head at the top of the view. 821D widened the rising view and spread the sling's backward roll through its common prefix. The 17 remaining shoulder-crossing flags in 821D motivated the 821E swivel adjustment. No performance threshold or physics setting changed.

## Dressed playback

The [original controls](../../../Art/_incoming/motion821/821e/check-1798424722802/menu.json) exposed 1,530 action buttons and 1,535 combo buttons. No available action was missing from Combos. The [dressed contact sheet](../../../Art/_incoming/motion821/821e/check-1798424722802/check.jpg) shows greatsword, axe and shield, paired blades, bow and sling. Each row follows the crouch into the cut at offsets −9, −4, −2, 0, +2, +6 and +13 ticks. All 35 views contain the character. The axe head and sword remain in view through the sampled follow-through. The shield, sleeves and foreshortening hide some hand contact. These diagnostic steps retain successive body and three worker counters. Exclude them from timing.

The [heavy audit](../../../Art/_incoming/motion821/heavy/audit-821e.json) covers 276 actions. All 28 upward strokes move the working point upwards at the event. The crouched greatsword's working-face error fell from 34.79° to 2.32°. Tip speeds at −3, −1, 0 and +1 ticks are 8.18, 14.69, 12.92 and 9.96 m/s. Of 143,856 hand samples, negative knuckle alignment occurs only at the open support palm on the flat of the sword during guard, block and parry. Peak wrist bend is 112.28° on the banner jump. Check the load direction and forearm in motion. A large longitudinal palm angle alone cannot establish anatomy.

Both [live presets launched in order](../../../Art/_incoming/motion821/821e/live/launches.json). Neither cleared continuous 1× playback. All 1,452 intervals include complete sequential simulation and draw counters, with five gaps above 66.67 ms. Three occurred in startup walk. Two occurred on the short dual wheel finish at submissions 283 and 627, lasting 91.38 and 79.30 ms respectively. Their cause is unresolved. The [earlier 821C live batch](../../../Art/_incoming/motion821/821c/live/review.json) also failed. Retain the measured settings and compare the finish segment to its two surrounding phases with scheduling and worker timing before changing any solver.

| 821E sequence | Cold / warm FPS | Cold median / P95 / peak ms | Peak / final debt ms | Long intervals |
| --- | ---: | ---: | ---: | ---: |
| Greatsword | 30.018 / 30.057 | 32.77 / 45.38 / 73.72 | 143.46 / 1.16 | 1 |
| Paired blades | 30.010 / 29.996 | 32.98 / 42.85 / 92.60 | 117.99 / 1.02 | 4 |

## Reproduce

From the repository root run Python with -B -X utf8. The [builder](../../../tools/acg-character/motion821_stage.py) defaults to 821E. Use --verify to compare served files, --serve for a stopped room, and --audit to rerun the prefix and direction checks. Preserve existing receipts. Use [motion821_check.py](../../../tools/acg-character/motion821_check.py) for joint measurements and motion821_blades.py --mounted --skin for the blade screen. Run the heavy audit with tools/acg-character on PYTHONPATH and argument 821e. The ranged check.py and grip.py take the same argument.

Use one existing dedicated browser on 19383. Run node tools/acg-character/motion821_views.cjs 821e for a new diagnostic folder. For live work choose a fresh BATCH821 and pass the two quoted preset names to [motion821_review.py](../../../tools/acg-character/motion821_review.py). Its watchdog logs progress, checks worker exit and invokes the Windows alert on failure or interruption. Run the [submission audit](../../../.agents/skills/character-playback-audit/scripts/audit_submissions.py) on that batch with --expected 2. Preserve [the completed log](../../../Art/_incoming/motion821/821e/live/review.log). Do not infer collision, animation approval, Unity export or release adoption from these results.
