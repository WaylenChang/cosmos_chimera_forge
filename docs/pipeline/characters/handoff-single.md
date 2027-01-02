# Single-hand review and January 2 handoff

## Resume

**AF, revision 41, is a local mannequin comparison.** Its GLB parent is AD. Use AD for the requested ground pose and AE for the larger aerial limb excursions. The user rejected AE's flat cuts and excessive wobble. Keep AD and AE selectable. AF has no visual, fitted-character or game approval. Use [C153](release-C153.md) for Amemori fitting, [828C](release828.md) for combat and [G–L](handoff-melee.md#resume) for two-handed review.

From the project root with Python 3.11 or later, run the [read-only audit](../../../tools/acg-character/check_single_handoff.py). The [synthetic tests](../../../tools/acg-character/test_single_handoff.py) need no assets or running room.

```text
python -B tools/acg-character/test_single_handoff.py
python -B tools/acg-character/check_single_handoff.py
python -B tools/acg-character/check_single_handoff.py --live
python -B tools/acg-character/check_melee_handoff.py --inputs --live --poses
```

Use the last two commands when the existing 19831 service and earlier inputs are available. If absent, check the [room prerequisites](../../../tools/character-room/animation-lab/sparring/rebuild/README.md) before starting `python -B tools/character-room/animation-lab/sparring/rebuild/sibling.py`. Reuse the dedicated browser on 19383. Keep 19829 marks, trims and choices, 19830 archives, all comparison banks and saved preferences.

| Review | Open |
|---|---|
| Original and draft | [828C transfer vs V](http://127.0.0.1:19831/compare?view=sourceV&weapon=dagger_wand_1h&role=atk_rise) · [draft D](http://127.0.0.1:19831/compare?view=draftQ&weapon=dual&role=attack) |
| Grip and shield | [Moving regrip](http://127.0.0.1:19831/compare?view=linkAF&weapon=dagger_wand_1h&role=atk_rise&queue=attack,atk_front,atk_rise&focus=hilt&rate=0.5&repeat=1) · [Axe charge](http://127.0.0.1:19831/compare?view=linkAF&weapon=axe_1h&role=atk_shield_charge_start&queue=atk_shield_charge_loop,atk_shield_charge_loop,atk_shield_charge_finish&rate=0.5&repeat=1) |
| Air | [AD vs AF synchronized](http://127.0.0.1:19831/compare?view=sourceAF&weapon=dual&role=atk_flurry_loop&repeat=1&rate=0.5&zoom=1.25) · [AE vs AF synchronized](http://127.0.0.1:19831/compare?view=sourceEAF&weapon=dual&role=atk_flurry_loop&repeat=1&rate=0.5&zoom=1.25) · [Full sequence](http://127.0.0.1:19831/compare?view=linkAF&weapon=dual&role=atk_flurry_start&queue=atk_flurry_loop,atk_flurry_loop,atk_flurry_finish&repeat=1&rate=1) |
| Stroke-only trails | [Dual](http://127.0.0.1:19831/compare?view=sourceAF&weapon=dual&role=atk_spin&rate=0.5&cut=1&trail=1&repeat=1) · [Dagger](http://127.0.0.1:19831/compare?view=sourceAF&weapon=dagger_wand_1h&role=atk_charged_spin&rate=0.5&cut=1&trail=1&repeat=1) · [Sword](http://127.0.0.1:19831/compare?view=sourceAF&weapon=sword_1h&role=atk_charged_spin&rate=0.5&cut=1&trail=1&repeat=1&zoom=1.25) · [Sword and shield](http://127.0.0.1:19831/compare?view=sourceAF&weapon=sword_shield_guard&role=atk_charged_spin&rate=0.5&cut=1&trail=1&repeat=1&zoom=1.25) · [Axe and shield](http://127.0.0.1:19831/compare?view=sourceAF&weapon=axe_1h&role=atk_charged_spin&rate=0.5&cut=1&trail=1&repeat=1&zoom=1.1) |
| Exchange | [QAF duel](http://127.0.0.1:19831/?version=QAF&weapon=dual&opponent=sword_shield_guard&policy=counter&at=contact) · Review timing and body response separately from controller behavior. |

## Inventory

Start at `.local/rebuild40/SingleAF/index.html`. Use `B/<stem>_sqAF.glb` under the same rebuild root. Resolve public slots and each contact from clip extras, then inspect the serialized edge graph. The [original capture](../../../tools/character-room/animation-lab/sparring/rebuild/SingleQ/README.md) and `SingleQ/catalog.csv` describe the earlier 189 takes. AF contains 199. Use `lanes.csv` for the current 16 forward and 31 reverse thrust beats and six sword downcuts. The 39 dagger beats in `strokes.csv` are a subset of the thrusts.

| Stem | Mount and scope | AF clips |
|---|---|---:|
| dual | Kit613 right and left. Inspect both accents and both hands. | 45 |
| dagger_wand_1h | Kit605 dagger. Exclude wand fire and thrown chains. | 39 |
| sword_1h | Kit548 sword. A hidden shield node is visible only in legacy variants. | 37 |
| sword_shield_guard | Kit560 sword and shield. | 38 |
| axe_1h | Kit542 axe and shield. Keep the edge forward during charge. | 40 |

No separate dagger-shield, hammer-shield or additional whirlwind slot was established. Resolve new variants before inheriting a move. The 30 Hz mounted 828C project performances supply underlying timing, traversal and poses. The mannequin is a transfer. The new grip, attacks and transitions are authored. KayKit CC0 clips in `SingleQ/inputs.json` are reference candidates. [Game timing](../../../tools/character-room/animation-lab/sparring/rebuild/SingleZ/README.md), [visible airborne poses](../../../tools/character-room/animation-lab/sparring/rebuild/SingleAA/README.md) and [jump, landing and skating intervals](../../../tools/character-room/animation-lab/sparring/rebuild/SingleAC/README.md) are visual studies. No external capture drives AF.

## What changed

Use the [formal procedure](../../../.agents/skills/equipped-motion-review/references/single-hand.md) for new work. Preserve the following controls and failed trials.

| Stage | Failure and decision |
|---|---|
| 0, D, Q, T, U, V | Preserve the transfer and playable draft. V selected T or U per action. Endpoint and prop tests missed finger gaps and hidden forearm turns. |
| W | Solve contact between keys, pin endpoints and measure shoe height alongside slip. Moving both endpoints broke run recovery. A repeated leg rotation pushed soles below the floor. Some hit markers were inside rolls. Keep `SingleW-incomplete.zip` separate from the verified package. |
| X, Y | The user rejected sweeping thrusts and lateral downcuts. Replace total arc as a direction test with axial feed, lateral drift, descent and withdrawal per beat. Let the free hand yield. Preserve the corrected path while sharing rotation across the arm. Independent phase solves caused a wrist discontinuity. |
| Z | Preserve forward and reverse grip through idle and ready. Isolate state per hand. Shared arrays overwrote opposite poses. Add rapid in-motion flips, three shield phases and airborne routing. Direct entry into a loop previously skipped takeoff. |
| AA, AB | Two fingers near the same side of the handle passed the old grip test. Check opposition as well as proximity. Denser pivots required replacing fixed 240 Hz offsets with the actual edge clock. Check axe depth beside the shield and recompute center and inertia including the weapons. |
| AC, AD | Early banking alone hid the jump. Restore the standing drive, continuous vertical roll and low landing. Protect the full ground arc from a hit-plus-14 exit. Avoid a backward center excursion and nearly fixed elbows. AD advances 28 cm farther on launch than AC. |
| AE, AF | Counting preparation hid incomplete turns. AE isolated the stroke but flattened all heights and exaggerated axis motion. AF restores AD and adds only missing yaw. Retain the active limb changes with quieter tilt. |

## Evidence and limits

- [AF method and script order](../../../tools/character-room/animation-lab/sparring/rebuild/SingleAF/README.md). The audit checks the archive digest, controls, 15 GLBs and selected receipts. It reads the AF graph, reconstructs signed ground travel from GLB keys and midpoints and compares heights with archived AD samples. It also checks the stored core posture, pitch, 94 active stroke ratios, grip, shield, airborne and playback results. It does not rerender or recompute all collisions.
- `level.csv`, `horizontal.csv` and `pose-control.csv` use contact minus 20 through plus 48 native keys at 120 Hz. The six tips cover 363.76–373.38 degrees. Hilt, blade and fixed-center checks also pass. AD height differences stay below 0.001 mm at keys and 0.28 mm including midpoints. Dual left increased from 256.1 to 364.7 degrees. At the main hit its speed rose about 55 percent in the same time.
- `balance-control.csv` shows peak chest-axis tilt of 5.2, 15.8 and 8.7 degrees for AD, AE and AF. AF retains knee excursions above 50 degrees and elbow excursions above 39 degrees. `atk_flurry_start` keys 68–132 plus two `atk_flurry_loop` cycles deliver 1,080 continuous degrees on each blade. `atk_flurry_finish` lands at key 50. Compare the assembled `atk_flurry` separately. Shield start, loop and finish use `atk_shield_charge_*`.
- The 2,668 edges include 2,186 early queues across 7,959 ordered pairs. Grip changes use 480 Hz plus midpoints. All 955 pivots passed the contact proxy. Small insets, local joint increases, foot travel and a left-hand braking impulse into left dash remain. Inspect `impulses.csv`, `bridge-support.csv` and `seams.csv`. Only a subset of the numerically checked paths ran in the player. Fitted skin, cloth, opponent contact, sustained performance, exact physics and Unity remain open.
- Start a free sibling. Never rerun a builder or packer into occupied paths. Freeze current controls and both historical checkers as in [the installer](../../../tools/character-room/animation-lab/sparring/rebuild/SingleAF/install.py). Verify the unchanged prior chain, current bytes, UI routes and archive separately. Inspect actual script responses on a cold failure before retrying in the same test profile. For long stages adapt [the supervisor](../../../tools/character-room/animation-lab/sparring/rebuild/SingleAF/job.py), including its output root, self-test, interruption monitor and progress log.

## Coverage

The [previous completion](handoff-melee.md#coverage) was 2027-01-02T06:17:40.145Z. Three project threads, three readable segments, 16 completed turns and this request. The parent delegated the single-hand redesign. Thread `01a2d51d-db6c-7580-b50b-2e269e8be1d2` contains eleven motion turns. Thread `01a2d64e-85f8-7b23-b8e1-9c428d6d60ca` contains four [fitting and publication turns](release-C153.md#repair-history). Preserve the cast pause. Reproduce the window with the [inventory](../../../tools/acg-character/handoff_threads.py).

```text
python -B tools/acg-character/handoff_threads.py --after-turn 01a2d1ed-48e6-7402-9a73-7e5b66ae594b 01a2d4f8-182c-7673-912b-ca63fd474c6f --through 2027-01-02T16:02:04.469Z --boundaries --starts
```

For the next review resolve this turn's completion after it finishes.

```text
python -B tools/acg-character/handoff_threads.py --after-turn 01a2d51d-db6c-7580-b50b-2e269e8be1d2 01a2d722-fc7a-70c1-b065-5f75fe56a39e --boundaries --starts
```
