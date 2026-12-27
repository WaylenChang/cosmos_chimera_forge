---
name: equipped-motion-review
description: Author or review Amemori equipped game motion, weapon grips, impact timing, directional attack branches, physical exchanges and interrupted locomotion in the fitting room.
---

# Equipped motion

Resolve the requested player and matching model in the [motion handoff](../../../docs/pipeline/characters/gameplay-motion-plan.md#handoff). Keep control files immutable. A stage can hard-link its parent. Write a new file and replace only the sibling entry. Verify served hashes, prop definitions, grip variants and the active mixer.

## Establish the take

- Keep applied open-source motion for unarmed actions unless a revision is requested. Verify provenance, both forearms and all five digits per hand. For held actions identify the exact tool, loadout, target and working end. Separate game IDs, exported names, viewer aliases and proposed variants.
- Follow a specifically requested reference first. Otherwise prefer Zelda, Genshin Impact, Monster Hunter, then Diablo IV for this project. Seek alternatives for missing actions, including real operation for noncombat tools. Record source, visible time range, camera, facing, target, contacts and occlusion per action. Distinguish measured landmarks from inferred depth, family analogy and authored motion. A chapter title or a few frames cannot establish a full skeleton or speed curve.
- Normalize the observed body to one rig, axes, rest lengths, support plane, handedness, mass distribution and weapon dimensions before authoring. Redesign the whole movement from feet through trunk to hands. Refit the posture and markers after resizing a weapon. Check the [family requirements](references/weapon-actions.md). Keep the actual controller and [gameplay event](../blender-game-motion-extended/SKILL.md#gameplay-motion) separate from visual timing.

## Prove a branch

1. Map attack ID to loadout, movement, side, source offset, last common tick, impact and recovery. Begin standing attacks in the matching armed idle. Preserve loop and finish phases from their predecessor. Start rising cuts from the actual crouch or moving sneak. Do not restart from standing.
2. For running, rolling and jumping attacks, share the first **one quarter to one third of attack duration** with the corresponding movement. Test front, back, left and right where present. Reopen the export and evaluate both native time grids, including intermediate samples and the seam. Compare hip translation and every rotation up to quaternion sign, then grip, edge orientation, velocity and foot support. Use per-route offsets and lengths.
3. On an early input continue at the next matching local tick. For a queued pair switch at the common boundary. Defer late airborne changes to safe support. Check early, exact, late, repeated and interrupted input. Preserve actor, root ownership, equipment and physical history. Exercise idle to movement and back for walk, run, jump, roll, crouch and sneak.
4. On braking, choose the loaded foot from the evaluated pose and velocity. Transfer weight before lifting or collecting the other foot. Measure both soles in world space, ankle slip, knee travel and acceleration changes through release. Avoid filler steps. Reduced sliding can increase jerk.
5. Resolve equipment when the step starts. Retain same-loadout ownership. Across loadouts, include empty hands, actual stow to hip or back, release, reach, grasp and draw. Use one object per physical item and check both mounts through interruption, loop and remount. Test long shafts, stored items, off-hand shields, pack and sleeves from behind and in profile.

## Inspect the result

Track the actual head, edge or tip in target space and relative to the pelvis. Check signed travel, speed, reach and direction around contact. A wrist proxy cannot prove a blade hit. Review stance, silhouette, hand roll, elbow plane and [skinned contact](../blender-game-motion-extended/SKILL.md#equipped-action-review) at full speed and through reversals. Separate intentional contact, ground clearance, swept self-contact, cloth and target damage. Preserve natural motion when correcting clearance.

Verify [room controls](../character-room-review/SKILL.md#actions-and-combos), [continuous playback](../character-playback-audit/SKILL.md#continuous-weapon-playback) and [remaining failures](../../../docs/pipeline/characters/equipped-lessons.md) separately. After merging, repeat the affected branch, its parent movement and an unchanged control. Report changed, preserved and untested takes by loadout.
