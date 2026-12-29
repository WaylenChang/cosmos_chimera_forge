# Amemori 816 · combat regressions

[815F source](motion815.md) · [816B control](http://127.0.0.1:19674/) · [Weapon requirements](../../../.agents/skills/equipped-motion-review/references/weapon-actions.md) · [Local evidence](../../../Art/_incoming/motion816/)

The starting point was the local 815F gameplay study on 19672. Its player starts with b6ed39f0 and its model with 446e8e3e. The source room, 814D, fitting Release 326, 324F rollback, shared UI, player saves, Drive and Unity assets retain their separate ownership. The revisions use the same authored rig and equipment, with no new captured or imported footage.

## Keep compatible corrections together

| Requirement | Scope that changed later | Evidence |
| --- | --- | --- |
| A heavy downward stroke goes through the forward target and finishes at the floor. | The new common start applies through takeoff. It leaves post-impact travel intact. | [Greatsword](../../../Art/_incoming/motion816/heavy/finish.json) |
| A hammer or axe travels with the lead hand near balance and slides toward the butt during a swing. | An attack can change the grip after the common interval. Non-attacking movement retains its travel stations. | [Heavy grip and wrist study](../../../Art/_incoming/motion816/heavy/README.md) |
| Sweeps use a low forward lunge. Jump and roll entries carry their momentum into the cut. | Left and right branches now sweep on the matching side. Front cuts retain their downward motion. Backward branches rise. | [Foot support](../../../tools/acg-character/motion816_support.py) |
| Armed dashes plant the opposing foot. Paired blades retain a separate X attack. | The dash uses a sweep, with the spear thrust exception. Paired dash X and forward-only roll restrictions are superseded for those routes. | [Melee controls](../../../Art/_incoming/motion816/blades/README.md) |
| Keep the stance, gear and both hands through entry, including short variants. | A low attack starts at the crouch or sneak offset. Standing attacks start at matching idle. Spin loops and finishes retain their predecessors. | [Route checks](../../../tools/acg-character/motion816_audit.py) |
| Shooting cues, support and projectile release have separate owners. | A physical strike with a carried weapon has no shot. Restrict support fixes to the occupied intervals. | [Mobile study](../../../Art/_incoming/motion816/mobile/README.md) |

The [sibling builder](../../../tools/acg-character/motion816_stage.py) reads the original 815F data separately from pending edits. It replaces each changed file through a new directory entry. The arm pass runs before the leg pass. Move the hips, world-space weapons and attached parts by the same amount. Leave hand-relative sockets alone. Keep all contact markers and clip durations. The unarmed dash has no game event. Its authored extension now peaks near tick 13.

## Regression evidence

- **Heavy.** The sword's standing, front jump and front roll strikes used to stop 165.74, 85.72 and 164.19 mm above the floor. All three pass the original target and continue downward for seven ticks. Their measured gaps are 0.756, 0.745 and 0.758 mm. The three finishes have 21 paired skin samples. The front roll's peak wrist bend increased from 89.46° to 91.01°. The new hammer and axe attacks had kept both hands at their carry stations. Twenty revised strikes reach the -280 and -144 mm stations at the event and return to carry.
- **Support.** 815F had transferred lateral strikes only above the pelvis. The side rolls and jumps now enter a lunge through the landing. The first 816 trial brought the left arm and thigh together in the paired roll at tick 35. Delaying the lead leg until the tuck finishes cleared this sampled regression. The later standing pass covers the 68 heavy and mobile sweeps that still had stationary feet. The [reopened checks](../../../tools/acg-character/motion816_regressions.py) measure all 258 lateral attack stances, including short grips. A jump's airborne event and grounded stance use distinct sample times.
- **Melee.** On the 65 edited takes, sampled side-roll fore-aft spacing went from 182 to 474 mm and toe bone height at the affected standing contacts fell from 166 to 60 mm. The four paired jump cuts lower the rear knee from 220 to 100 mm. Knee contact is unverified. The dash fist's largest left ankle displacement after the shared run dropped from 657 to 281 mm per 30 Hz interval. The common run still has a fast forearm turn. The shield and sword cross at right-roll tick 32.75 in both versions. The [paired screen](../../../Art/_incoming/motion816/blades/skin-816b.json) covered 120 times in nine actions.
- **Mobile.** In 108 forward and backward roll takes, 64 had primary weapon points below the ground. The corrected minimum is +8.30 mm. The worst of 45 off-hand offsets dropped from 10.162 mm to below 0.001 mm. Forward shot and throw events remain separate. The physical working point moved in the intended direction in 270 close attacks with ranged gear. The mobile screen excludes bowstring, finger pressure and projectile flight. The separate 42-pose skin sample covers seven loadouts.
- **Manual input.** The [815F replay](../../../Art/_incoming/motion816/815f/check-1798389437444/boundary.json) restarted the left jump after a 30-tick wait when pressed at the final shared pose. With the revised decision boundary a click at tick 18 plays attack tick 19 immediately. An early crouch input at tick 13 keeps descending to the offset at tick 32. An early right roll at 16 continues at 17. A late one at 26 waits for landing. Direct consecutive attacks can now share the physical actor. The [816B sample](../../../Art/_incoming/motion816/816b/check-1798389964153/boundary.json) keeps one actor and three worker sequences across 995 diagnostic ticks. These steps do not measure real-time speed.

## Playback control

[816B timing](../../../Art/_incoming/motion816/816b/live/review.json) and [actual sequences](../../../Art/_incoming/motion816/816b/live/launches.json) cover 726 intervals per run at 1×. The first warm sample is at 96. All requested sequences played. All five missed the continuous gate, with 16 intervals over 66.67 ms in 3,630. The solver, steps, wardrobe, geometry and collision settings were retained. The capture measures render submissions. Display scanout and a root cause for the stalls remain open. Some local offline checks overlapped this batch.

| 816B sequence | Cold FPS | Warm FPS | Median ms | P95 ms | Max ms | Peak / end debt ms | Long gaps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Walk | 30.0045 | 29.9907 | 33.10 | 38.48 | 151.02 | 225.84 / 7.15 | 2 |
| Banner | 30.0226 | 30.0013 | 33.02 | 39.27 | 202.53 | 295.05 / 0.00 | 4 |
| Hammer | 30.0120 | 30.0048 | 33.05 | 41.98 | 161.51 | 277.10 / 0.07 | 3 |
| Paired rolls | 30.0032 | 29.9797 | 32.91 | 40.10 | 219.37 | 326.44 / 15.67 | 4 |
| Sniper | 30.0213 | 29.9994 | 32.82 | 39.13 | 254.51 | 420.46 / 0.99 | 3 |


## 816C handoff

[Open 816C](http://127.0.0.1:19675/) · [Player and model](../../../Art/_incoming/astraArt18/fitting/motion816c/816.json) · [Changes by clip](../../../Art/_incoming/motion816/816c/changes.json) · [Diagnostic and timing log](../../../Art/_incoming/motion816/816c/live/review.log)

Use the third tab for the banner, hammer, paired rolls and sniper presets. Inspect the standing, jump and forward roll greatsword finishes at ticks 42, 50 and 53. Player b11173aa and model 19d39281 were served together. This is a separate motion study with no Release change.

- The [reopened inventory](../../../Art/_incoming/motion816/816c/integrity.json) contains 1,653 takes. It accounts for 402 changes against 815F including 90 heavy, 20 paired, 36 single or shield, 9 unarmed and 247 mobile takes. All 1,251 other sampler payloads and the model resources compare equal. All 402 edited clips kept their native 120 Hz clocks. The number of edited takes with a joint step above 60° fell from 11 to zero. This is a discontinuity screen, with no claim of perfect motion. The largest remaining local step is 25.46° on the unarmed run-in at tick 3. The forward banner inversion fell from 179.14° to 7.26°.
- All 668 routes across 40 loadouts retained their entry source and offset. The 34,876 common samples had zero hip error and a maximum quaternion component difference of 1.20e-7 or less after sign alignment. All [653 weapon prefixes](../../../Art/_incoming/motion816/816c/props.json) matched within 3.58e-8. The [direction screen](../../../Art/_incoming/motion816/816c/directions.json) passed 293 travel and 430 strike samples. It uses a wrist proxy outside the long-weapon group. The [mobile check](../../../Art/_incoming/motion816/mobile/816b.json) additionally tests a physical weapon vertex. The [physical regressions](../../../Art/_incoming/motion816/816c/contracts.json) check 86 standing, 86 roll and 86 jump sweeps and 23 finishing or sliding-grip strikes. Sampled fore-aft ankle splits range from 510 to 674 mm for standing sweeps, with 474 mm for rolls and 480 mm at jump landing.
- [Five takes changed after B](../../../Art/_incoming/motion816/816c/increment.json). Both banner fore and aft rolls and their attacks guide the lower shaft past the pelvis. The free hammer roll clears the knee by turning the handle after the common interval. The arm pass preserves the relative grip on all five takes. The other 1,648 sampler payloads and their mounted motion tracks match B. This comparison allows reuse of the unchanged close-combat and mobile samples. The default camera also pulls back on greatsword cuts because B cropped the extended blade at 1160 × 820.
- [38 paired contact poses](../../../Art/_incoming/motion816/816c/contacts.json) cover six heavy takes. The 815F control flagged 12 poses. The [B arm pass](../../../Art/_incoming/motion816/heavy/final.json) flagged 16. C flagged eight on the reopened model. The hammer forward roll and right jump removed four 815F flags. The backward banner counter cleared three but retains a crossing at 14.75. The forward banner still crosses at 33 and 33.25, with more intersecting pairs at 33.25. The right banner roll retains right arm and torso contact at 14.75 and weapon contact at 18. It adds arm contact at 15 and weapon contact at 24 and 27. The [rejected right-roll adjustments](../../../Art/_incoming/motion816/heavy/clearance1.json) drove the shaft into the floor and increased wrist bend. Preserve the natural roll while addressing the shaft and leg relationship. These are sampled intersections, with no depth or visibility conclusion. A small sample cannot rule out crossings elsewhere.
- Sword guard center offsets, mixed parry wrists, long shafts, readiness of every hand and thumb, continuous clothing and equipment contact, uninterrupted 30 FPS, source-by-source visual approval and Unity gameplay remain open. Keep the selected fitting Release unchanged. Verify on the actual actor and controller before adoption.

## Reproduce

From the repo root use the local dependencies and the existing browser on 19383. Set the tag explicitly. Verify the existing room before any change. The serve command is only for an offline room after checking port ownership. A clean checkout lacks the pinned local studies, underlying inputs and some historical helpers. The build path without a flag requires a fresh sibling. Keep existing evidence.

```powershell
$env:ROOM816 = '816c'
python -B -X utf8 tools/acg-character/motion816_stage.py --verify
python -B -X utf8 tools/acg-character/motion816_audit.py
python -B -X utf8 tools/acg-character/motion816_regressions.py --contacts
python -B -X utf8 tools/acg-character/motion816_compare.py
```

The checks produce the same named local receipts. Preserve them before another study. For a separate timed replay choose a fresh batch and keep capture out of the timed runs.

```powershell
$env:BATCH816 = 'review-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
python -B -X utf8 tools/acg-character/motion816_review.py shots walk '軍旗右翻與反擊' '重錘前翻接擊'
```


## 816C room evidence

The [manual check](../../../Art/_incoming/motion816/816c/check-1798390464584/steps.json) ran 1,093 ordered physical ticks on one dressed actor with nine matched entries. A forward banner roll interrupted at tick 33 reached its support window before the right roll. The [menu comparison](../../../Art/_incoming/motion816/816c/check-1798390464584/menu.json) covered 1,529 enabled Actions and 1,535 Combo choices. The extra six are basic locomotion, recovery and idle entries. No armed Action was missing from Combos. This check did not edit saved queues.

See the [forward strike](../../../Art/_incoming/motion816/816c/check-1798390624632/atk_sword_2h_front-35.jpg), [low point](../../../Art/_incoming/motion816/816c/check-1798390624632/atk_sword_2h_front-42.jpg), [banner inversion](../../../Art/_incoming/motion816/816c/check-1798390464584/adv_banner_2h_roll_right-15.jpg), [hammer tuck](../../../Art/_incoming/motion816/816c/check-1798390464584/adv_axe_hammer_2h_roll_forward-33.jpg) and [paired lunge](../../../Art/_incoming/motion816/816c/check-1798390464584/atk_dual_roll_left-52.jpg). At 1160 × 820 the sword point reaches the edge during extension. The 1560 × 820 diagnostic retains the full blade through tick 42. The front view occludes parts of the hammer grip and the banner roll. These images support inspection only.

[All three sequences](../../../Art/_incoming/motion816/816c/live/launches.json) ran in order. The [1× timing](../../../Art/_incoming/motion816/816c/live/review.json) retained 2,178 ordered intervals, with no body or garment ticket gaps and no solver errors. No run passed the complete cold, warm and pacing gate. The two long intervals occurred at ticks 5 and 4 during the initial walking take before the respective equipment sequences. The walk control fell just below the warm rate floor. The two presets exceeded the 1 ms debt growth budget in the cold window. Do not infer a performance improvement from comparison with B under different loads and sequences.

| 816C sequence | Cold FPS | Warm FPS | Median ms | P95 ms | Max ms | Peak / end debt ms | Long gaps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Walk | 30.0273 | 29.9979 | 33.15 | 38.97 | 47.92 | 35.91 / 0.81 | 0 |
| Banner | 30.0186 | 30.0079 | 32.91 | 40.43 | 87.09 | 92.67 / 1.13 | 1 |
| Hammer | 30.0309 | 30.0008 | 33.18 | 39.18 | 85.58 | 95.12 / 1.23 | 1 |
