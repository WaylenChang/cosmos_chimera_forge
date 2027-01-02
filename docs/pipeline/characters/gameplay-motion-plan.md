# Playable character motion plan

## Handoff

Use [19831 single-hand AF](handoff-single.md#resume) for the five close-combat loadouts, [19831 G–L](handoff-melee.md#resume) for seven two-handed weapons, the [C/F map](handoff-poles.md#resume) for the earlier six and the [greatsword handoff](handoff-0101.md#resume-the-right-room) for R10. Resolve performance, timing and viewer overlays separately. The mannequin and fitting rigs differ.

After the December 28 cleanup, consult the [retained playback controls](release828.md#storage) before using older URLs or reproduction steps. Unlisted experiments are historical and may have incomplete local files.

Use the [equipped motion workflow](../../../.agents/skills/equipped-motion-review/SKILL.md) and [regressions, controls and next checks](equipped-lessons.md). Preserve source evidence and unresolved issues when changing the active room.

For shared edits use [19857 tracks](shared-motion.md) → [19858 sole IK](shared-support.md) → [19859 horizontal support](stance-xz.md) → [19860 shape and 19861 recalibrated support](body-profile-1229.md). Apply [measured-body checks](../../../.agents/skills/blender-game-motion-extended/SKILL.md#measured-body-and-shoe-support) after each physical change. Both IK audits and the 19861 ground, contact and playback checks finished. All three roles missed sustained 30 FPS. Keep the [29-action unarmed baseline](duo1230.md#terminal-results) separate from combat and the [later art stages](../../../MEMORY.md#current-review).

**Amemori 828C** · [Combat repeats](motion828.md) · [Room](http://127.0.0.1:19747/) · [827B control](motion827.md). Use this local sibling for combat loops. Preserve the authored strike and shared entries. Inspect dash contact at ticks 18–19, travelling wraps and projectile resets. The user selected [local Release 828C](release828.md). Keep 326 as rollback. Sustained playback, dressed contact, visual approval and Unity remain open.

### December 28 controls

| Study | Room | Reproduce or compare |
|---|---|---|
| [827B](motion827.md) | [19736](http://127.0.0.1:19736/) | Foot-led turn, lunge, continuous crest, acceleration and loaded pickup. |
| [826C](motion826.md) | [19734](http://127.0.0.1:19734/) | Full right turn and working face through impact. |
| [825B](motion825.md) | [19726](http://127.0.0.1:19726/) | Falling arc, ground load and lift. Earlier partial turn superseded. |
| [824G](motion824.md) | [19721](http://127.0.0.1:19721/) | Elbow bend, grip and impact. Recheck blended transitions. |
| [823F](motion823.md) | [19709](http://127.0.0.1:19709/) | [Completed presets](../../../Art/_incoming/motion823/823f/combos/status.json) and [verified joins](../../../Art/_incoming/motion823/823f/combos/verified.json) against [recovered 822D](../../../Art/_incoming/motion822/822d/combos-recovered/verified.json). |
| [822D](motion822.md) | [19703](http://127.0.0.1:19703/) | Gait and support. Keep the [interrupted run](../../../Art/_incoming/motion822/822d/combos/status.json) for diagnosis. |
| [821E](motion821.md) | [19699](http://127.0.0.1:19699/) | Rising cuts and endpoint posture. Check interior reversals. |
| [820D](motion820.md) | [19694](http://127.0.0.1:19694/) | [Movement and defense](../../../Art/_incoming/motion820/820d/movement/movement.md), carry contacts and queued reversal latency. |
| [819D](motion819.md) | [19690](http://127.0.0.1:19690/) | Forward support exception in defense and open palm on the sword. |
| [818C](motion818.md) | [19684](http://127.0.0.1:19684/) | Trailing sword, fixed rear grip and unarmed sprint pace for short blades. |
| [817E](motion817.md) | [19681](http://127.0.0.1:19681/) | Banner roll, sword and shield clearance, axe roll, staff exchange and bow wrist. |
| [816C](motion816.md#816c-handoff) | [19675](http://127.0.0.1:19675/) | Pair [branch](../../../tools/acg-character/motion816_audit.py) and [strike regressions](../../../tools/acg-character/motion816_regressions.py). |
| [815F](motion815.md) | [19672](http://127.0.0.1:19672/) | Original 668 connections over 40 choices and live timing. |

### Earlier controls

Keep these December 27 rooms for comparison. Each builds on the following control unless noted. Adoption remains unchanged.

| Study | Room | Evidence and remaining checks |
|---|---|---|
| [814D](motion814.md) | [19663](http://127.0.0.1:19663/) | Six roll recoveries. Recheck sword offsets, mixed parry wrist and long shafts. |
| [813B](motion813.md) | [19655](http://127.0.0.1:19655/) | Braking and contacts. Check foot collection and late submissions. Keep 813C/D as failed trials. |
| [812F](motion812.md) | [19650](http://127.0.0.1:19650/) | Weight transfer, grip, four sword guards, hammer roll and equipped interruptions. |
| [811](motion811.md) | [19641](http://127.0.0.1:19641/) | Facial and social player extension. Review hand clearance, bow recovery and exchanges. |
| [810F](motion810.md) | [19640](http://127.0.0.1:19640/) | Separate startup and pacing from wrist motion, airborne wheel and travel. |
| [809C](motion809.md) | [19631](http://127.0.0.1:19631/) | Rescaled weapons, lunges, wheel and 115 guards. Two side rolls cleared sampled gear. Check hammer recovery and dressed contact. |
| [808B](motion808.md) | [19625](http://127.0.0.1:19625/) | 43 strikes. [808D](http://127.0.0.1:19627/) shares the model. Eight rate windows passed with gaps, backlog and sleeve deformation still open. |
| [807B](motion807.md) | [19621](http://127.0.0.1:19621/) | 341 revisions and 80 reactions across 40 loadouts. Check heavy grip, wheel loops, single-hand landings and transitions. |
| [806](motion806.md) | [19618](http://127.0.0.1:19618/) | Physical mounts and hand guidance. Check transfer clearance and timing. |
| [805](motion805.md) | [19617](http://127.0.0.1:19617/) | Automatic exchanges including bare hands. First mixed run lagged before three warm passes. Check long items and both hands. |
| [804](motion804.md) | [19616](http://127.0.0.1:19616/) | Shared groups and queue on 803 model. Check defense, whirlwind, prop switches and airborne repeats. |
| [803](motion803.md) | [19615](http://127.0.0.1:19615/) | 693 clips. Review greatsword carry, hammer recovery, banner clearance and paired lengths. |
| [802](motion802.md) | [19614](http://127.0.0.1:19614/) | 100 revisions. Seven warm passes. Check short twins, grip transitions and target response. |
| [800](motion800.md) | [19612](http://127.0.0.1:19612/) | Four 20 s warm passes and a 40 s wheel repeat. Check cold gaps, grip and release. |
| [796](motion796.md) | [19608](http://127.0.0.1:19608/) | Three weapon branches. [Two-camera reel](../../../Art/_incoming/motion794/room796/Amemori-796-final.mp4). Missed 30/30. Check target, turn release, cancel and recovery. |
| [793](motion793.md) | [19605](http://127.0.0.1:19605/) | Heavy strikes and whirlwind from 790. Check contact, events and interruptions. |

**2026-12-26 · Amemori 785 / 786.** [Player and skeleton library](gameplay-motion-428.md#user-review-handoff) cover 218 takes, including five further proposals after the 213-entry review. Retain the adapter checks separately.

**2026-12-26 · Amemori 428 through 707.** See the [source study](gameplay-motion-428.md) and [213-entry local register](../../../Art/_incoming/motion438/index.html). The [428 replay](../../../Art/_incoming/motion429/resume1798260625035456300a/status.html) now covers all 158 embedded actions. The [skeleton dashboard](../../../Art/_incoming/motion438/progress.html) covers 158 original IDs and all 55 added IDs with at least one reviewed trial. The additions include four alternate turns. The [445 bare replay](../../../Art/_incoming/motion445/README.md) covers 93 clips, the bare set now covers 94 including the cast and 119 equipped trials have been sampled in the room. The [707 combined room](http://127.0.0.1:19519/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=roll_dodge) inherits the 522 gloves. Keep 428 and the selected fitting Release unchanged.

**707 follow-up.** Review the equipped arm-plane outliers, starting with the guard slash. The field deployment feet were replanted in 705. Five rolls received synchronized recovery timing in 707. Check remaining sliding, pack clearance and movement ownership in the game. The [game adapter](../../../Art/_incoming/motion630/667/roll/game-adapter.json) matches 158 IDs and 370 branches at revision 9366c04. Keep the 667 control. The [55 local proposals](../../../Art/_incoming/motion703/README.md) include four alternate turns and need gameplay validation. Resolve remaining grip modes and controller mappings. Confirm the intended reload item. Test ordinary and guarded attacks independently because the serialized controller has a command-attack fallback. Minor garment issues are deferred. Unity playback, sustained live performance, final visual approval and adoption remain open.

At each handoff update this section with the completed scope, evidence location, unresolved issues, last good control and next specific test. Mark source inspection, viewer playback, Unity playback and adoption separately. Keep subject assets, full inventories and captures in the project storage locations defined by the [storage boundary](../../STORAGE_BOUNDARY.md).

## Evidence and recovery

- Resolve the requested role, version and task through [project memory](../../../MEMORY.md). The study used Roen and Yeh 63c and Amemori 326. Keep the restored 416 equipment control as a rollback. The 428 study has its own selected basis. Keep rejected 418 stopped. A matching GLB alone does not identify the player.
- The [Forge contract](../../../Data/character-anims/character-anims.json) contained 151 distinct action IDs across three grip modes. Compare [catalog.js](../../../catalog.js) and [skeleton conventions](skeleton_actions.md) before changing an ID. Preserve the distinction between contract IDs and exported names prefixed with `chr_`. The three fitting GLBs each had 158 animations including seven extra jump and roll directions. The viewer's 159th entry was a sleeve test.
- Each study GLB had 276 skin joints and seven sockets. Reconcile the legacy 75-bone limit with the target importer, core Humanoid mapping and accessory chains before changing the rig. The clips lacked morph-weight tracks. Check runtime facial controls separately.
- Local research and candidate paths live under `Art/_incoming/motion-study-20261226/` in `research.md` and `coverage.csv`. These ignored files may be absent in another checkout. The [Drive reference snapshot](drive-motion.md) grouped 1,942 entries into 561 IDs, including all 158. The other 403 IDs are a search pool. The 55 examples below passed basic buffer checks only. Recheck provenance, license, source rate, motion content and target fit.
- If the CSV is unavailable, use the exact IDs below with the [Drive motion library](https://drive.google.com/drive/folders/1WoPkKZ1P0O1HymawL4hO7QhAwhUE2Ir_) or the existing `Art/_incoming/astraArt18/fitting/drive83/motions.json`. Use the [viewer grouping rules](../../../tools/acg-character/drive_motion.js) to remove packaging suffixes. Keep each take and its hash distinct. A converted buffer digest only identifies that conversion.
- The game lives in [cosmos_chimera](https://github.com/changweilin/cosmos_chimera). The similarly named [Forge staging directory](../../../cosmos_chimera/README.md) is a migration area. Check the current game revision, actual scene, prefab, controller overrides and importer against the [reviewed builder](https://github.com/changweilin/cosmos_chimera/blob/8d371512ccb29d8a7a24a5e96db83fd7900443c5/Assets/_Project/Bootstrap/Demo/CharacterModelTableBuilder.cs#L368-L425) and [driver](https://github.com/changweilin/cosmos_chimera/blob/8d371512ccb29d8a7a24a5e96db83fd7900443c5/Assets/_Project/Bootstrap/Demo/CharacterAnimatorDriver.cs#L255-L280). The builder requested 36 names and 35 matched the study GLBs. This counts one code path only.

## Delivery phases

| Phase | Work | Evidence to advance |
|---|---|---|
| P0 | Trace and correct selection where reproduced. Start with the handoff case, then check crouch recovery, guard break, weapon groups and life skills. | Requested and resolved clips, fallback reason and tests for a valid selection and a missing asset. Explicitly flag untested runtime paths. |
| P1 | Evaluate the 21 first-round candidates by scenario. Compare four alternative turns separately. Use a sibling trial in the original viewer. | For each tested take record reuse, adaptation, rejection or pending decision with source and pose evidence. Count only accepted clips as additions. |
| P2 | Exercise the four playable scenarios below with real inputs and targets. | Completion, failed attempt, interruption before and after contact, repeated input, recovery and a clean control. Record actual Unity playback separately. |
| P3 | Evaluate the 30 second-round candidates for enabled features and remaining gaps. | Replay the affected scenario with the new behavior and compare against the last good control. |
| P4 | Author missing actions or role-specific variations when reuse and runtime correction fail. | Verify preserved IDs, event timing, source mapping, export and regressions. Record any adoption decision separately. |

### P0 diagnostics

- The reviewed builder requested `chr_block_attack`. If absent from both the model and its [FBX lookup](https://github.com/changweilin/cosmos_chimera/blob/8d371512ccb29d8a7a24a5e96db83fd7900443c5/Assets/_Project/Bootstrap/Demo/CharacterModelTableBuilder.cs#L669-L670), it could use the command attack clip. Check `chr_atk_sword_shield_guard_front`, `chr_atk_sword_shield_guard_sweep` and `chr_atk_sword_shield_guard_dash` against the selected move. Keep ordinary attacks distinct. Test unrelated weapon and missing-asset paths.
- Check whether StandUp still uses accelerated getup, GuardBroken uses hit_react and crouch movement uses sneak_move. Compare against crouch_exit, guard_break and crouch_move. Preserve knockdown recovery as a separate behavior.
- Follow WeaponAnimGroup, WeaponType and hand assignment through selection. Look for overrides beyond generic melee. Trace work actions on the controllable character independently of NPC lists. A parameter or file name cannot prove a reachable state.

## Candidate batches

The table preserves the proposed queue even without local research files. Add `chr_` once to each suffix. Batch labels are study filters only.

| Batch | Count | Action suffixes |
|---|---:|---|
| S1 | 3 | `emote_greet`, `emote_head_nod`, `emote_no` |
| L1 | 1 | `fish_catch` |
| M1 | 11 | `crouch_enter`, `crouch_idle`, `crouch_exit`, `jump_start`, `jump_loop`, `jump_land`, `land_heavy`, `turn90_l`, `turn90_r`, `turn180_l`, `turn180_r` |
| B1 | 6 | `strafe_left`, `strafe_right`, `walk_bwd`, `hit_shoulder_l`, `hit_shoulder_r`, `hit_knockback` |
| M1-alt | 4 | `turn_left_90`, `turn_right_90`, `turn_left_180`, `turn_right_180` |
| S2 | 6 | `coop_pass_drink_a`, `coop_pass_drink_b`, `sit_chair_enter`, `sit_chair_idle`, `sit_chair_talk`, `sit_chair_exit` |
| L2 | 9 | `pickup_kneeling`, `pickup_table`, `putdown`, `cook_chop_prep`, `gather_chop`, `gather_dig`, `craft_mix_alchemy`, `craft_water`, `farm_plant` |
| M2 | 9 | `climb_enter`, `climb_exit`, `ledge_hang`, `ledge_climb_up`, `vault_obstacle`, `fall_freefall`, `sprint_enter`, `sprint`, `sprint_exit` |
| B2 | 6 | `bow_notch`, `bow_2h_draw`, `bow_aim_idle`, `bow_2h_release`, `reload_2h`, `shield_break` |

## Scenario checks

Use the [motion workflow](../../../.agents/skills/blender-game-motion-extended/SKILL.md#gameplay-motion). Frame numbers below are study contract markers at 30 fps. Recheck them against current data, retiming, actual world contact and gameplay authority.

- **S · Social interaction.** Approach, face, greet, alternate speaking and listening, respond and disengage. Check gaze and free hands while moving. For petting, select the size variant and reach the moving head. Interrupt when the target leaves. For a paired handoff, align both actors to the same object and transfer ownership exactly once. Test either actor cancelling on both sides of transfer.
- **L · Life skills.** Approach a work position, equip, load, strike, repeat or stop, stow and leave. For mine_pick compare frame 16 with the pick head at the rock. Test no reward before impact and no duplicate after impact. For fish_cast, fish_wait and fish_reel branch to catch or empty recovery from the game result. The frame 20 effect in fish_reel is insufficient evidence of success. Release both hands, line and work position on interruption.
- **M · Traversal.** Walk, run, reverse, turn, crouch, rise, jump and land at different heights. Check foot plants, capsule heading, airborne duration and immediate roll. In the converted study tracks turn180_l ended near its initial hip orientation while turn_left_180 differed by about 178 degrees. Compare controller rotation, root travel and final heading independently. Test ledge release and interrupted climb in round two.
- **B · Combat.** Draw, lock on, strafe, block, counter, chain or roll, recover and sheathe. Compare the frontal guard hit at frame 10 with the swept weapon. Exercise miss, block, guard break and interruption. For throw_cube verify frame 18 release, continuous projectile travel and no duplicate spawn. Check bow draw, held aim, release and cancellation separately from reloadable weapons.

## Review record

Record the role, style, equipment, game revision, player and model identities, input sequence, requested and resolved IDs, fallback, contact time, outcome count, object owner, final state and replay location. Distinguish animation, body, garment, equipment and gameplay findings. Preserve failure evidence.

For a focused change run the affected window, adjacent transitions and a clean control. Before broader adoption use the [room review](../../../.agents/skills/character-room-review/SKILL.md) across all three roles and both styles at defaults, pack off and remounted. Apply the [live timing audit](../../../.agents/skills/character-playback-audit/SKILL.md) for Amemori. Leave unobserved coverage open.
