# Amemori 818C · trailing sword, loaded travel and shieldless defense

[Greatsword run](http://127.0.0.1:19684/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=adv_sword_2h_run) · [817E control](motion817.md) · [Local receipts](../../../Art/_incoming/motion818/818c/) · [Weapon rules](../../../.agents/skills/equipped-motion-review/references/weapon-actions.md)

Work only in the sibling room. The [builder](../../../tools/acg-character/motion818_stage.py) verifies the 817E inputs and leaves the game, Release 326, shared controls, equipment and adoption pointers alone. The player starts with `37c1715d` and the GLB with `4d92f1d7`. Check the local service with `$env:ROOM818='818c'` followed by `python -B -X utf8 tools/acg-character/motion818_stage.py --verify`. Use the same selection with `--serve` if the room is offline. The private presets are in Combos.

## Greatsword ground contact

The later direction to drag the greatsword governs walk, run and sneak. Leave the blade free to lift during attacks, jumps and rolls. The [sword pass](../../../tools/acg-character/motion818_sword.py) uses the most distant point on the mounted blade. It adjusts pitch through each change in hip height, keeps both hand stations on the handle and rolls the guard away from the driving knee. Maintain 0.4 mm of nominal floor clearance on the flat room plane. The dash and low rising attack leave the ground after their shared cuts at 18 and 4. The low attack starts at offset 16 of the sneak.

| Side view | Weapon samples | Minimum distance behind the hips | Vertical clearance |
| --- | ---: | ---: | ---: |
| [Walk](../../../Art/_incoming/motion818/818c/check-1798395585216/adv_sword_2h_walk-15.jpg) | 289 | 643 mm | 0.400 mm |
| [Run](../../../Art/_incoming/motion818/818c/check-1798395585216/adv_sword_2h_run-17.jpg) | 529 | 740 mm | 0.397–0.400 mm |
| [Sneak](../../../Art/_incoming/motion818/818c/check-1798395585216/adv_sword_2h_sneak-15.jpg) | 385 | 835 mm | 0.400 mm |

The [reopened trail check](../../../Art/_incoming/motion818/818c/trail.json) found the point lowest on all 1,203 weapon samples. The initial solve hit the body during run and sneak. Turning the guard by 72° kept the point fixed. A short forward clearance adjustment around dash tick 25 corrected two further hits at 24.75 and 25. The [skin samples](../../../tools/acg-character/motion818_trail.py) include the two releases. They exclude faces weighted to the gripping hands. Uneven terrain, physical friction and cloth contact remain untested. The elevated camera projects the tip above the nearer boot even on the same floor.

## Carry and grip

Keep the spine inclined straight forward through shoulder yaw. The [carry pass](../../../tools/acg-character/motion818_carry.py) opens the elbow hinge while keeping the upper arm in the chest plane. All seven heavy runs average 40° forward pitch. The four short melee run variants average 43° and retain the unarmed 54-tick period and 3.06 m/s authored stride speed. Ordinary ranged variants retain their own cadence.

- [Arm reach](../../../Art/_incoming/motion818/818c/posture.json) increased from 227.4 to 325.6 mm on average across both wrists and 22 two-hand runs. In 61,692 native keys across 220 two-hand carry takes, every elbow remained at least 85.8 mm below its shoulder. Maximum offset from the shoulder plane was 3.22 mm or less. Peak carry wrist bend increased from 38.3° to 65.4°. Check the loaded rear wrist visually.
- [Hammer and axe](../../../tools/acg-character/motion818_heavy.py) retain the reachable +415 and +410 mm front stations. The [mass estimate](../../../Art/_incoming/motion817/heavy/clearance-mass.json) puts the actual balance points inside the heads at +560 and +546 mm. More travel into the head would consume the [glove clearance](../../../Art/_incoming/motion818/heavy/gloves.json). The rear hand now stays at −280 mm throughout. The lead hand slides to −144 mm during acceleration and returns before lifting after a standing downward hit. Continuous spin phases retain the rear grip. Timing uses the 817E angular speed cue. It does not simulate hand forces.
- [All 80 takes](../../../Art/_incoming/motion818/818c/stations.json) cover 21,328 keys. Rear station error stayed under 0.001 mm, lead travel changed by less than 0.0001 mm and attack marker positions were unchanged. The wider hold initially hit the folded knee. Steer the butt outside the knee on forward and right rolls. Preserve the [combined comparison](../../../Art/_incoming/motion818/heavy/rolls-merged.json).

## Defense and limits

Keep the active defense on the sternum, with the weapon axis parallel to the chest plane. Preserve the two axial grips and allow rotation around the shaft. Use the same walking socket frames for supported guns. The [non-heavy pass](../../../tools/acg-character/motion818_guards.py) must read walking palms and mounted parts before the carry pass updates world tracks. Reversing this order caused a harpoon wrist flip in 818. The [heavy pass](../../../tools/acg-character/motion818_brace.py) uses the new carry and precedes the greatsword ground pass. Shield and unarmed defenses retain their 817E poses.

- [Non-heavy audit](../../../Art/_incoming/motion818/guards/818c-audit.json) covers 102 shieldless clips including the paired melee overrides. Of 81 single-object cases, 75 centered within 0.1 mm. The one-hand hammer and axe retained up to 58.2 and 1.6 mm offset. Of 165 pairings, 126 centered within 0.1 mm, with up to 39.5 mm residual. Maximum axis error was below 0.000006° during the held window and grip differences were below 0.00017 mm. The cannon guard reached 95.6° wrist bend.
- The 255 mm stock pose brought the right arm into the head. Increasing the depth to 315 mm cleared the sampled arm and head issue. A separate [stock and skin check](../../../Art/_incoming/motion818/guards/stock-skin-315.json) still found seven contacts in 40 poses during entry and release, down from 34 in 817E. Inspect tick 26 and sniper ticks 5 and 35.
- [Reach bounds](../../../Art/_incoming/motion818/brace/reach.json) explain why exact centering conflicts with the fixed grip for head-heavy weapons. The rear hand alone puts the estimated hammer and axe centers beyond the available reach. Preserve the specified grip and put the shaft across the defensive point. The center offset increased relative to 817E. The balance estimate for the other weapons assumes a uniform surface density and includes the banner fabric.

## Evidence

[Integrity](../../../Art/_incoming/motion818/818c/integrity.json) covers 493 edited and 1,160 unchanged takes, 668 routes and 34,876 shared pose samples. The first trial and 818B are retained separately. Intermediate failures include upward-pointing heavy heads, knee contact, the harpoon wrist flip, the stock touching the head and the greatsword guard hitting the forearm. Keep the [offline checks](../../../Art/_incoming/motion818/818c/checks/review.log) separate from the [live recorder](../../../Art/_incoming/motion818/818c/live/review.log).

[Heavy defense](../../../Art/_incoming/motion818/brace/motion818c-skin.json) covered 21 clips and 120 selected poses. No sampled body or weapon intersections were detected. At the guard sample the projected center error rounded to 357 mm for the hammer, 343 mm for the axe, 268 mm for the greatsword, 97 mm for the banner, 30 mm for both the staff and scythe, and under 1 mm for the spear. The previous hammer and axe errors were 252 and 243 mm. With the rear grip on the tail, even the lower bounds are now 325 and 311 mm. The greatsword crosses the chest at about 58°. Check [the sword](../../../Art/_incoming/motion818/818c/check-1798395585216/def_sword_2h_block-14.jpg) and [hammer](../../../Art/_incoming/motion818/818c/check-1798395585216/def_axe_hammer_2h_block-14.jpg) under the original controls.

The [additional skin check](../../../Art/_incoming/motion818/818c/contact.json) covered 129 samples across 39 takes. The [sword trail check](../../../Art/_incoming/motion818/818c/trail.json) covered 73 selected poses including the cut into each attack. Both sets were clear at their sampled times. Coverage overlaps and excludes grip faces. The previous staff cast hand exchange falls outside this check.

### Playback

The original room recorded [31 dressed views](../../../Art/_incoming/motion818/818c/check-1798395585216/) and 2,103 diagnostic ticks. [All three 818C presets](../../../Art/_incoming/motion818/818c/live/launches.json) launched and kept ordered ticks at 1×. The offline skin worker was active during the timing batch. None of the three sequences passed continuous playback. Twelve of 2,178 intervals exceeded 66.67 ms. Preserve the complete captures and report the separate isolated sword run independently.

| 818C sequence | Cold FPS | Warm FPS | Gaps | Longest interval | Final debt |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greatsword trail and release | 27.951 | 28.335 | 7 | 325.75 ms | 1,795.15 ms |
| Heavy guard sequence | 29.872 | 30.328 | 4 | 257.49 ms | 120.42 ms |
| Single-hand and ranged defenses | 30.021 | 30.002 | 1 | 103.35 ms | 0.85 ms |

The [818B timing batch](../../../Art/_incoming/motion818/818b/live/review.json) also exercised hammer recovery and the unarmed versus short-blade sprint. Keep its results separate from the 818C submission traces. Full cloth contact, visual acceptance, display parity, gameplay and release adoption remain open.


The [isolated 818C sword replay](../../../Art/_incoming/motion818/818c/isolated/review.json) ran after both prior workers exited. Cold and warm playback averaged 30.024 and 30.020 FPS. One of 726 intervals took 78.41 ms at tick 1. End debt was 0.17 ms. This still failed the continuous requirement. The difference between the batches alone cannot establish the cause. The first 818 room build started at approximately 02:08 local time. Integrated checks and the extra replay finished at 02:24 on December 28.
