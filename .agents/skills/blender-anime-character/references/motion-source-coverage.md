# Motion provenance and physical checks

## Choose inputs

When full-body human reconstruction or isolation is required, follow [input isolation](full-body-mocap.md). Use [shared retargeting](mocap-retarget.md) only for approved sources. For new actions see [performance](motion-and-clearance.md). For repairs identify missing, frozen or mistimed regions and protect unrelated curves, endpoints and events.

<a id="&#20358;&#28304;&#34920;"></a>
## Source mapping

Key `mapping.json` by exact clip ID. Resolve case, aliases and transitional uses. Reject unknown IDs. Do not map a roll recovery to an attack.

- Verify `file`, `sha256`, `source_fps`, `start0` and `end0` against the source. Record origin, license, actor, axes and joint order.
- In `match` distinguish direct capture, cross-task adaptation, designed motion and display poses. Record cropping, timing, mirroring, blending, contact edits and reused ranges.
- In `regions` distinguish captured, static, solved, inferred and keyed root, hips, trunk, neck, head, shoulders, elbows, wrists, fingers, legs and feet. Label research and video as references. Mark unknown performer details and missing signals.

Run `python tools/acg-character/motion_source_coverage.py main.glb lod1.glb mapping.json report.json`. It compares first-skin bone names, clips and LINEAR skeletal channels. Local rotation changes above 0.01 degrees count as activity. Match complete digit names to avoid classifying Fringe as Ring. Activity alone cannot prove world motion, provenance or natural movement.

## Fingers

Check both hands against the [event specification](../../../../docs/pipeline/characters/skeleton_actions.md). Separate absent tracks, constants, activity and single-frame poses. Preserve intentional stillness. Extend display poses only when requested and record timing. Repair joint order, inverse binds and regional weights if phalanges are missing. Keep existing bone order and respect thumb anatomy.

Record object, target side, acting hand, trial and contact time. Do not infer dominance from target side. Label angles inferred from thumb-to-finger distances. Check opposition, knuckle sequence and distal motion in local axes. Verify skinned high-weight fingertip trajectories relative to a fixed wrist and in whole-body motion. Recheck closure and load phases after timing or proportion changes. Count a duplicate loop endpoint once.

<a id="&#25345;&#29289;&#33287;&#36681;&#22580;"></a>
## Held objects and transitions

Start with [whole-body motion and reference coverage](../../blender-game-motion-extended/SKILL.md#equipped-action-review). Keep per-action evidence tied to its actual player and loadout.

1. Read [human operation and loads](human-tool-motion.md). For three-character requests cover Roen, Yeh Chengxi and Amemori Sumiha on main and LOD1. When delegated, assign independent character directories, freeze changes and rerun the shared integration. Preserve Arcane-style bodies, Genshin-style faces and personality-specific palettes without forcing strong complementary colors.
2. Use Drive `procedural_gear_tryon` and `field_tools` geometry. Pair life skills with project creatures or moves. Mount in a disposable preview only. Never write demo equipment to the character, adopted version or player save. For two-handed actions both hands grip separate zones on one object with no shield. Exercise dual attacks independently and weapon plus shield with the correct handle or arm strap.
3. Calibrate local axes and neutral poses separately. Measure wrist flexion, deviation and twist relative to the forearm under load. Let the forearm pronate and supinate. Share reach with elbow, shoulder, torso and stance. Test combined extremes and angular velocity. Never stretch bones, force the wrist or detach the tool to hide an unreachable target.
4. Evaluate after blending, IK, morphs, skinning and collision response in the same world space. Test skin against skin, equipment against equipment and all held parts against the entire body, including shield rim, straps, guard, pommel, tool head, covered skin and the opposite hand. Proxies only locate candidates. Test triangle crossing, containment and fast swept paths.
5. Evaluate human self-crossings under the [body overlap policy](human-deformation.md#body-overlap). Reject held-object penetration. The only held-object exception is minute local overlap of an actively gripping digit with its own assigned handle patch. Review each instance with side, digit, surface, depth, extent, time and close-up at scale. Exclude palms, wrists, forearms, other fingers, shield straps, blades, release and flight. Never waive whole meshes, unseen or brief events. Surface contact is allowed. Unresolved contacts stay pending.
6. Enumerate legal ordered transitions, loadout changes and cancel windows. Start from actual output including grip, impact, release, recovery and loop seams. Interrupt again during blending. Cover each trigger frame, event boundaries, random subframes and fast continuous sweeps. Save seed, times, blend weights, worst frame and object pair. Replay failures, neighbors and clean controls before rerunning affected combinations. Random sampling cannot certify arbitrary timing.

## Swimming and climbing

For freestyle compare hip-relative pull and recovery heights, elbow lead, torso roll and kicks in a defined water plane. Check submerged pull below recovery. Test other strokes, controller direction and waterline separately. For climbing align relaxed reach, closure, loaded elbow pull, weight transfer, release and foot support. Check slipping, hold lock and wall distance. Label dry-land or playground adaptations and missing environment tests. Recalibrate angles, offsets and durations for each character.
