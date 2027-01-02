---
name: equipped-motion-review
description: Author and verify equipped combat motion on review rigs and fitted characters. Use for weapon-specific source selection, dagger grip changes, thrusts, shield charges, spins, sliding grips, elbow continuity, prop clearance, attack momentum, flurry phases, queued recovery and frame-by-frame diagnosis of arm shake or foot slip.
---

# Equipped motion

Resolve the requested player and matching model in the [motion handoff](../../../docs/pipeline/characters/gameplay-motion-plan.md#handoff). Keep control files immutable. A stage can hard-link its parent. Write a new file and replace only the sibling entry. Verify served hashes, prop definitions, grip variants and the active mixer.

## Establish the take

- Keep applied open-source motion for unarmed actions unless a revision is requested. Verify provenance, both forearms and all five digits per hand. For held actions identify the exact tool, loadout, target and working end. Separate game IDs, exported names, viewer aliases and proposed variants.
- Follow [Method A and Method B](../blender-anime-character/references/motion-source-coverage.md#choose-inputs) for each new attack branch. Verify the playable prototype before refining key poses, grip and impact. For unresolved moves return the [gap list and virtual actor prompts](../blender-anime-character/references/motion-source-coverage.md#missing-sources-and-actor-prompts). Keep family analogies and authored motion distinct from measured landmarks.
- Normalize the observed body to one rig, axes, rest lengths, support plane, handedness, mass distribution and weapon dimensions before authoring. Check the whole movement from feet through trunk to hands. Preserve the original timing and support where they work. Refine the affected phases. Refit the posture and markers after resizing a weapon. Check the [family requirements](references/weapon-actions.md). Keep the actual controller and [gameplay event](../blender-game-motion-extended/SKILL.md#gameplay-motion) separate from visual timing.

For jitter, limited range, foot drift or abrupt joins use the [frame review](references/frame-review.md). Start with the named sibling and screen every affected alias and route. Classify impulses before modifying motion.

## Preserve the movement

- For motion packs, inspect the source animation against the retargeted take. For video, review consecutive footage beside projected joints. Mark the support change, hip lead, delayed weapon head, final acceleration, resistance and recovery. Measure the working point in both world and pelvis frames. Record obscured hits and borrowed timing. Keep existing footage separate from new capture.
- Apply the [biomechanics checks](../blender-game-motion-extended/SKILL.md#biomechanics) before solving the grip. For Amemori keep both elbows below their shoulders at idle, during carry and at both ends of attacks. Check for an upward fold throughout the motion, including blends. In the moving chest frame subtract the elbow's projection onto the shoulder–wrist line. Track the remaining bend direction through keys and midpoints. Near extension carry the previous pole and inspect the silhouette. Height alone confuses a raised strike or inverted body with a flipped elbow.
- Preserve wrist mobility beyond 90 degrees of combined motion. Measure flexion, lateral deviation and forearm roll separately. Verify grip direction against the handle and thumb, including the support hand. An unchanged grip relative to an incorrect idle still fails. Use the [carry and defense rules](references/weapon-actions.md#carry-and-defense).
- When work is split by family, assign each ID once, share the movement source and event clock, and reconcile ownership of common takes before merging. Reopen the integrated tracks and repeat the same checks on mounted variants. Compare per-take regressions even if totals improve.

## Single-hand melee

Use [single-hand motion](references/single-hand.md) for one blade, paired weapons or a shield. Identify the working hand and visible mounts at each beat. Keep grip across recovery, prove the actual cut or thrust and test live queues, including airborne entry and exit. For a pose-preserving edit compare the protected channels separately from the requested change. Start with the [AF handoff and audit](../../../docs/pipeline/characters/handoff-single.md#resume).

## Long weapons and casting

Resolve [family intent](references/weapon-actions.md#two-handed-families) before borrowing an earlier take. Use the [long weapon workflow](references/long-weapons.md) for independent donors, moving stations, slide and release, off-axis clearance and rapid elbow turns. Preserve the original comparison, playable draft and refined bank. Reopen the exported tracks before checking the [mounted effects and film](../character-room-review/SKILL.md#combat-comparisons).

## Heavy weapons and combos

- For a requested original performance, retain its timing, direction, stance and readable silhouette. Borrow specific corrections from later trials. Inspect the donor, the exported actor and the prop tracks independently. An authored weapon curve can override both arms even when the donor is native 3D.
- Solve both grip frames, working face and weapon path with the whole body. Check the support hand in handle space through reversal, including palm normal, thumb side, finger wrap, forearm rotation and elbow pole. A small wrist error can coexist with an inverted palm. Apply the [defense exception](references/weapon-actions.md#carry-and-defense) only where intended.
- For a queued strike, use the moving exit to drive the next entry. Without a timely input, show the full loaded recovery. Test both paths and the missed window. See [momentum and branching](references/heavy-combat.md) for the solve, playback contract and failure checks. For multi-hit moves verify the [complete series](references/heavy-combat.md#sustained-attacks). For the original greatsword read the [review handoff](../../../docs/pipeline/characters/handoff-0101.md#resume-the-right-room).

## Prove a branch

1. Map attack ID to loadout, movement, side, source offset, last common tick, impact and recovery. Begin standing attacks in the matching armed idle. Preserve loop and finish phases from their predecessor. Start rising cuts from the actual crouch or moving sneak. Do not restart from standing.
2. For the Amemori movement-to-attack contract, running, rolling and jumping attacks share the first **one quarter to one third of attack duration** with the corresponding movement. Test front, back, left and right where present. Reopen the export and evaluate both native time grids, including intermediate samples and the seam. Compare hip translation and every rotation up to quaternion sign, then grip, edge orientation, velocity and foot support. Use per-route offsets and lengths.
3. On an early input continue at the next matching local tick. For a queued pair switch at the common boundary. Defer late airborne changes to safe support. Check early, exact, late, repeated and interrupted input. Compare the first distinct velocity after the shared keys. Verify the grip actually leaves carry for impact. Preserve actor, root ownership, equipment and physical history. Exercise idle to movement and back for walk, run, jump, roll, crouch and sneak.
4. On braking, choose the loaded foot from the evaluated pose and velocity. Follow the [support and landing checks](../blender-game-motion-extended/SKILL.md#loaded-steps-and-landings). Recheck clearance when a corrected knee passes the hands or guard.
5. Resolve equipment when the step starts. Retain same-loadout ownership. Across loadouts, include empty hands, actual stow to hip or back, release, reach, grasp and draw. Use one object per physical item and check both mounts through interruption, loop and remount. Test long shafts, stored items, off-hand shields, pack and sleeves from behind and in profile.

## Movement and defense

Test walk, run and sneak into guard, block and parry and back. Sample both hands against the same moving weapon in chest space. Evaluate the destination at blend end without advancing the live clock. Share lift through the clavicles, roll along the forearm and move the support hand around solid geometry. Recheck hands, fingers, shafts and body just before and after the blend. Record queued reversal latency separately from immediate cancellation.

Inspect bow thigh clearance around the two-hand axis, launcher-specific grip cylinders, banner finger release before hand crossing and both axe hands through transfer. A zero displacement at the seam can coexist with an extreme wrist turn or a carry collision. When carry changes, recheck its dependent attacks.

## Inspect the result

Track the actual head, edge or tip in target space and relative to the pelvis. Check signed travel, speed, reach and direction around contact. A wrist proxy cannot prove a blade hit. Review stance, silhouette, hand roll, elbow plane and [skinned contact](../blender-game-motion-extended/SKILL.md#equipped-action-review) at full speed and through reversals. Separate intentional contact, ground clearance, swept self-contact, cloth and target damage. Preserve natural motion when correcting clearance.

Verify [room controls](../character-room-review/SKILL.md#actions-and-combos), [continuous playback](../character-playback-audit/SKILL.md#continuous-weapon-playback) and [remaining failures](../../../docs/pipeline/characters/equipped-lessons.md) separately. After merging, repeat the affected branch, its parent movement and an unchanged control. Report changed, preserved and untested takes by loadout.
