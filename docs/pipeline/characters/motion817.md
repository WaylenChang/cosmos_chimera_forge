# Amemori 817E · armed movement and recovery

[817E room](http://127.0.0.1:19681/) · [816C control](motion816.md#816c-handoff) · [Evidence](../../../Art/_incoming/motion817/817e/) · [Equipped review](../../../.agents/skills/equipped-motion-review/SKILL.md)

This is an isolated local study. Preserve the original 816C room on 19675, fitting Release 326, shared room, game, saves and adoption pointers. The [builder](../../../tools/acg-character/motion817_stage.py) verifies 816C before copying its inputs. Check the live player and model using `python -B -X utf8 tools/acg-character/motion817_stage.py --verify`. 817E has player prefix `24882c9a` and model prefix `1c600a69`. The stage includes private combo presets and a wider attack camera for the hammer and axe.

## Movement

Keep chest yaw and a forward lean along the travel axis. Use a straight pelvis-to-neck line, relax the upper arms in the chest plane, and let the forearms and wrists turn at the grip. Keep both elbows lower than their shoulders during normal two-hand carry. Preserve natural inversion and folded poses during rolls, and allow attack and defense poses to leave the carry stance.

The [carry solver](../../../tools/acg-character/motion817_carry.py) fits the actual pair of palms for each loadout. [Reopened poses](../../../Art/_incoming/motion817/817e/posture.json) cover 420 armed takes and 118,500 native keys across idle, watch, walk, run, sneak, crouch and directional jumps. Maximum sideways neck offset fell from 195.71 mm to under 0.001 mm. The largest angle of a spine segment to the pelvis-to-neck line fell from 25.60° to under 0.001°. Ankle differences were below 0.000063 mm.

| Two-hand carry across 220 takes and 61,692 keys | 816C | 817E |
| --- | ---: | ---: |
| Takes with either elbow above its shoulder | 78 | 0 |
| Highest elbow relative to its shoulder | +66.56 mm | −87.15 mm |
| Largest elbow offset from the shoulder plane | 179.93 mm | 2.99 mm |
| Largest forearm-to-hand angle | 67.29° | 38.29° |

## Weapon checks

- [Banner](../../../tools/acg-character/motion817_banner.py) uses paired right-roll and counter poses. Keep the saved local controls in `Art/_incoming/motion817/banner/high.npy`. The [skin check](../../../Art/_incoming/motion817/817e/contact.json) found 69 → 0 flagged poses on ticks 6–37 of the free roll and 36 → 0 on ticks 21.25–37 of the counter. These 189 samples exclude intentional hand contact. The separate jump turn in 817D added two weapon hits at 24.25 and 24.5. Canting the pole out during the turn cleared all 41 native samples from 19 to 29 in [817E](../../../Art/_incoming/motion817/817e/entry-check.json).
- [Sword and shield](../../../Art/_incoming/motion817/guards/817e.json) tested 12 right-roll combinations, including short alternatives, across 3,756 model and key pairs. Intersections fell from 482 to 0, including 45 → 0 on each long-sword take. The [95 skinned samples](../../../Art/_incoming/motion817/guards/skin-817e.json) found 24 → 0 shield contacts and no additional flagged poses.
- Across 120 defenses, the mean of the 240 hand-specific mean angles fell from 63.53° to 24.39°. The peak fell from 151.28° to 85.68° on the current bow parry. Single-sword right parry went from 105.12° to 49.99°. Some changes are faster, especially paired pistols near recovery. Keep both wrists under visual review. [Pistol pairs](../../../Art/_incoming/motion817/817e/pistols.json) had no mutual intersections over 3,762 keys in 18 takes.
- [Hammer and axe](../../../tools/acg-character/motion817_heavy.py) use a right lead hand. Estimated axial mass centers of +560 and +546 mm lie inside the heads. The closest usable shaft stations with 55 mm glove clearance are +415 and +410 mm. The rear hand stays 294 mm behind in carry. Smoothed squared angular speed controls the timing of the slide toward −144 and −280 mm during the swing. This is authored timing with estimated mass distribution. Hand forces and finger pressure remain unverified.
- [Recovery](../../../Art/_incoming/motion817/817e/recovery.json) keeps the attack event transforms and returns to the load before lifting. Of 42 attack takes, 38 end at carry and the two whirlwind starts and two continuing loops retain the rear grip. The two loop takes are unchanged. On eight downward recoveries the lowest weapon point rose by at most 1.5 mm during the seven-tick regrip. Check the [axe at 43](../../../Art/_incoming/motion817/817e/check-1798392810249/atk_axe_2h_front-43.jpg), [50](../../../Art/_incoming/motion817/817e/check-1798392810249/atk_axe_2h_front-50.jpg) and [56](../../../Art/_incoming/motion817/817e/check-1798392810249/atk_axe_2h_front-56.jpg) after impact at 35. The knees flex farther to keep support low.

## Verification and limits

[Reopened study](../../../Art/_incoming/motion817/817e/integrity.json) covers 1,055 edited and 598 untouched takes. All 668 routes share their entry through 34,876 pose samples. The weapon check covered 653 prefixes. There were no direction or floor flags in 293 travel and 430 strike checks. Preserve the intermediate 817B–D files for evidence. [817C](../../../tools/acg-character/motion817_repeat.py), [817D](../../../tools/acg-character/motion817_final.py) and [817E](../../../tools/acg-character/motion817_entry.py) reuse earlier skin observations only for unchanged pose data. The only revised take between 817D and E was the banner jump. The isolated weapon trials predate integration.

The 63-take skin set dropped from 109 flagged samples to one in 462, with no newly flagged samples. The axe still intersects on the free forward roll at 28. A separate staff cast check at 4–10.75 found 45 → 18 flagged poses across three casts, with arm overlap at 5.25–7.5. The cone cast still has a 56.11° forearm step at 4.5. Check the bow parry, staff hand exchange and axe forward roll next. The sampled checks do not certify all cloth, accessory or hand contacts, visual approval, gameplay, Unity or deployment.

[Room checks](../../../Art/_incoming/motion817/817e/live/review.log) used original controls at 1× in the reused browser. The dressed room showed 1,529 action buttons with no missing entries. Diagnostic stepping covered 1,702 ticks and early, exact, low and late input boundaries. Keep timing separate from pose checks.

[All four 817E launches](../../../Art/_incoming/motion817/817e/live/launches.json) followed their presets with ordered simulation ticks. The continuous 30 Hz requirement failed on all four. Across 2,904 intervals there were seven gaps over 66.67 ms. The hammer and gait also stalled after startup. No repeat was substituted. The earlier [817D captures](../../../Art/_incoming/motion817/817d/live/review.json) cover the paired pistols and axe on the preceding player.

| 817E sequence | Cold FPS | Warm FPS | Gaps | Longest interval |
| --- | ---: | ---: | ---: | ---: |
| Banner roll and jump | 30.018 | 30.005 | 1 | 83.86 ms |
| Sword and shield | 30.009 | 30.003 | 1 | 71.38 ms |
| Hammer slide and recovery | 30.012 | 30.001 | 2 | 121.50 ms |
| Two-hand movement | 30.022 | 30.008 | 3 | 131.27 ms |

The [recorder](../../../tools/acg-character/motion817_review.py) completed its diagnostic and four checks in 201 seconds, with the worker exiting normally. Keep the 35 [room captures](../../../Art/_incoming/motion817/817e/check-1798392810249/) and raw timing receipts. Frame submission does not certify display parity. Live playback, visual acceptance and adoption remain open.
