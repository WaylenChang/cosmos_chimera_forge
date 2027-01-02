# Motion provenance and physical checks

## Choose inputs

When full-body human reconstruction or isolation is required, follow [input isolation](full-body-mocap.md). Use [shared retargeting](mocap-retarget.md) only for approved sources. For new actions see [performance](motion-and-clearance.md). For repairs identify missing, frozen or mistimed regions and protect unrelated curves, endpoints and events.

For new gameplay motion, including armed and unarmed combat, build a playable prototype with Method A before refining it with Method B. Work per action, loadout, side and entry variant. Preserve existing approved takes outside the request. These stages are independent of the [Animation Lab](../../character-room-review/SKILL.md#animation-lab) pose estimation methods A–F. Respect explicit source requests, saved ranges, exclusions and preferred videos without changing user marks. A preferred reference can guide intent even when it fails the extraction checks.

A remake needs evidence of a new performance. Keep the old bank intact. Compare time-aligned local rotations and limb motion after removing root travel and rest-length differences. A new bind pose, renamed slots or changed sampling rate alone cannot establish a remake. When the user later selects the original as the performance base, pin that exception per take and record the specific techniques borrowed.

### Separate source roles

Keep a per-action map of loaded skeletal tracks, measured video channels, authored constraints and timing references. Check the embedded animation, side, source clock and motion before trusting a filename. Preserve the parent's entry contribution. Reusing dispatch metadata does not authorize reusing a rejected performance. For [long weapons](../../equipped-motion-review/references/long-weapons.md#identify-the-actual-performance) separate common timing from the body and prop inputs.

For hierarchical tracks, apply the source joint transforms, axis conversion, scale and any mirroring before judging hand assignment. Reject mislabeled actions and prop swaps that retain another weapon's performance. Record clamped holds, excluded swaps and interpolated gaps by channel. For a composite list each child and its source interval. Count successful video seeks separately from directly driven, estimated, timing-only and missing channels.

A partial observation can inform a research layer only where those joints remain readable. Record the supported frames, interpolation, mirroring, depth uncertainty and actual blend weight. Verify the source clock and visible phase together. Keep missing phases open and do not count partial estimates as a qualified full-body capture. A nearby film, cue or prompt alone contributes no skeletal data.

### Method A prototype

Use the first suitable source below for each take. Check the actual action, grip, direction, support and phase coverage. Continue down the list for uncovered actions or phases and document any joins. Keep real operation references for noncombat tools.

1. **Open-source motion pack.** Check existing libraries and published packs. Verify the clip and its license for the intended use. Apply matching skeletal tracks directly, retargeting as needed. Skip video reconstruction for those tracks. Distinguish 3D animation tracks, skinning weights that bind vertices to joints, and pose-estimator model weights. Record which channels survive retargeting and which are replaced by authored curves or IK.
2. **Virtual mocap actor video.** Find an isolated actor performing the move with the correct prop and grip. Convert the qualifying take to a time-aligned 3D skeleton.
3. **Gameplay video.** If no suitable actor take exists, find a clean gameplay performance and use the same 3D reconstruction checks. Prefer a clear training area, restrained effects and a stable camera. For otherwise comparable project references prefer Zelda, Genshin Impact, Monster Hunter, then Diablo IV.

**Video eligibility.** For both video sources, review the actual continuous interval from entry through recovery, including fast turns, jumps and landings. The same performer must stay fully in frame from head to both feet throughout. Prefer unobstructed hands and weapon travel. Reject extraction if a cut, camera change, monster, effect, HUD or other obstruction prevents reading the support, grip, strike or recovery. Normal self-occlusion is acceptable only while the action remains legible. A thumbnail, title or tracker score cannot qualify a take. Route complex footage to [actor prompts](#missing-sources-and-actor-prompts) when no clean source qualifies.

For video, check actor identity and left/right labels against consecutive frames. Keep reference-only footage and research tracks separate from production assets. Recover timed 3D joints, separate camera movement from root travel, stabilize bone lengths and support contacts, and solve local rotations on the target rig. Reproject over the footage and inspect the 3D result from another angle. Label estimated depth, fingers, weapon orientation and hidden joints. Keep unresolvable phases open. Preserve source, license, timestamps, camera, facing, target, contacts, occlusions and reconstruction provenance in the [source mapping](#source-mapping) and review notes.

**Ready for B.** Pin the source and save a separate replayable A take on the intended skeleton with the correct loadout. Check [retargeting](../../blender-game-motion-extended/SKILL.md#retargeting-evidence) and play through entry, support changes, contact or release, follow-through and recovery at 1×. Require a readable action without tracking swaps, broken grips or missing phases. Reuse a verified A take when available. A proposed source, 2D overlay or prompt leaves the prototype pending.

### Missing sources and actor prompts

After checking all three sources, list every unresolved action or phase, even if the rest of a combo is covered. Keep a partial take in A. Continue to B independently for complete takes.

| Action ID, loadout, side, entry | Missing phase | Pack, actor and gameplay sources checked and rejection reasons | Viewed clip and time range | Next step or prompt ID |
|---|---|---|---|---|

For each gap with complex gameplay footage, watch the exact segment at normal speed and step through the action. Record timestamped observations separately from inferred choices and unreadable moments. Distinguish character travel from camera motion and hitstop from physical deceleration. Supply a complete, copy-ready **virtual mocap actor video generation prompt** for that move. Replace each bracket with specific cues from the sequence. If a monster hides the plant, for example, cite the last visible step and next visible stance, then label the proposed supporting foot as inferred in the notes. If no footage can be viewed, list the gap and needed view without claiming observations or inventing a source-based prompt.

> Film one original virtual mocap performer in fitted, contrasting clothing on a plain, evenly lit floor. Use one locked [side or three-quarter view chosen for this motion] shot at real speed for [duration]. Keep the head, hands, both feet, floor contacts and entire [plain prop with dimensions] inside the frame with margin throughout. Begin in [facing, stance, lead foot, hand positions and grip]. At [times], [describe weight transfer, steps, pelvis and chest rotation, elbow direction and wrist roll]. Drive [working edge, tip or limb] along [path, direction, height and acceleration] through [imaginary target and contact beat]. [Specify each follow-up, support change, braking, landing and recovery with timing]. Finish in [stable exit pose]. Keep the same anatomy, prop length and grip except for [intentional releases or slides]. No enemies, VFX, trails, interface, camera moves, cuts, speed ramps or freeze frames.

Adapt the brief to the action and omit irrelevant prop cues. Return the text with the gap list. Screen any generated video again under Method A as a synthetic actor take. Close the gap only when a qualifying source produces a usable prototype.

### Method B refinement

Use short reviewed reference clips and key-pose sketches to direct edits to a copy of A. Map beats to the action clock. Refine stance, anticipation, weight transfer, acceleration, contact, follow-through and recovery with editable controls and curves. Use FK for arcs and IK for planted feet and constrained grips. Check the weapon path, working face, peak speed and elbow direction between keys. Keep game hitstop, effects and camera motion separate from the physical take.

Compare the reference, A and B at matched phases and at 1×. For combat, test the [equipped action](../../blender-game-motion-extended/SKILL.md#equipped-action-review) from its actual entry, repeated, chained and interrupted. Where gameplay is available, check input buffering, cancel windows, swept hits, misses, blocks, hit reactions and return to control. Report measured changes, remaining defects and untested gameplay separately. Keep A available for comparison. For video work inspect consecutive frames beside the projected reconstruction and an independent orbit view. Stop when repeated edits no longer improve the target phase or damage another. Retain the stronger variant per phase and document the remaining gap. A nearby reference video is evidence of intent only unless it actually drove the skeleton.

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
