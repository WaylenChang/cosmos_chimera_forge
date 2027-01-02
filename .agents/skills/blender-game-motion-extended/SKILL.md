---
name: blender-game-motion-extended
description: Source, prototype, refine and verify playable character animation for social interactions, life skills, traversal and combat. Trace Unity clip selection, retargeting, body self-contact, foot sliding, jump landings, tool use, interrupted transitions and fixed-step secondary motion for cloth and accessories.
---

# Game motion

For [fitting copies](../../../docs/pipeline/characters/static-fitting.md#integration-checks), retain the sealed art. Verify each recipient's scale, joint centers, bind pose and garment response before reusing a donor rig. Test uncovered bodies separately when available. Record missing coverage and never require reciprocal technique transfer.

## Gameplay motion

For AGC or ACG playable characters, open the [gameplay motion plan](../../../docs/pipeline/characters/gameplay-motion-plan.md) for the current task, candidate IDs and scenario checks. Follow an explicit request for a particular action or phase. For isolated fitting or cloth work use the relevant sections below.

- Trace one player input through the game state, requested ID, resolved asset or fallback, pose, contact event, gameplay outcome and return to control. Distinguish available references, exported tracks, selectable states and observed gameplay. Diagnose selection, retargeting, timing or contact before authoring another clip.
- Assign one owner for world travel and heading, each occupied hand, held object and irreversible result. Use a masked gesture only when the underlying stance remains compatible. Reserve full-body motion for weight transfer. Apply reach and gaze corrections from the evaluated pose and release them on interruption.
- For a new take, check [source mapping](../blender-anime-character/references/motion-source-coverage.md#source-mapping) and compare the reference, baseline and trial at preparation, contact, follow-through and recovery. Use frame-specific notes from actual play. Test both sides of the event, repeat input and interrupt the return. A preview or helper metric alone cannot establish game acceptance.
- Record evidence and the next bounded task in the [handoff](../../../docs/pipeline/characters/gameplay-motion-plan.md#handoff). Keep planning, local experiments, game integration and adoption separate.

### Source and refine a take

For new or rebuilt actions follow the [motion source workflow](../blender-anime-character/references/motion-source-coverage.md#choose-inputs). In Method A use a matching open-source clip directly. If unavailable, reconstruct a 3D skeleton from full-body virtual mocap actor video, then from full-body gameplay only if needed. For gaps, [list missing takes and write actor prompts](../blender-anime-character/references/motion-source-coverage.md#missing-sources-and-actor-prompts) from reviewed complex footage. Start [Method B](../blender-anime-character/references/motion-source-coverage.md#method-b-refinement) only on a verified prototype. Preserve the A take and compare timing, contacts and control transitions after refinement.

## Biomechanics

1. Review movement mechanics and the reference before posing. Record cadence, step length, trunk lean, support intervals, travel owner and event times per take. Mark non-striding phases separately. Define local joint axes and limits for elbow flexion, wrist bend and deviation before measuring.
2. Use planted-foot IK with the original knee pole and feasible reach. Recover from hip-driven FK with delayed lower-leg motion. Preserve heel and toe contact, shoe orientation and height. Ease out of stance. Keep genuine flight in running and jumping. Preserve deliberate gaze shifts. Measure horizontal drift against the same support intervals and ground speed in control and candidate.
3. Counterrotate pelvis and chest, stabilize the head and stagger shoulder, elbow and wrist motion. For fixed grips preserve the complete palm transform. Share correction through the clavicle, elbow swivel and forearm in torso space. Check velocity after filtering. Do not clip natural motion to meet a warning threshold.
4. Automate slip, joint steps and changes in angular velocity at native keys. Check intervening poses, position and velocity on both sides of wraps, shared prefixes and actual combo joins. Carry the corrected loop into entry and finish. Compare new, resolved and worsened cases by ID and side. Inspect the worst takes at 1×. See [822D](../../../docs/pipeline/characters/motion822.md) and [823F](../../../docs/pipeline/characters/motion823.md) for executable checks.

## Measured body and shoe support

1. For [shared edits](../../../docs/pipeline/characters/shared-motion.md), pin the donor core joints, parent spaces and clip grids. Apply shared, measured-profile and role overrides in that order. Preserve accessory tracks and untouched channels. Test one shared change, one local exception and an unchanged action on every role.
2. Measure the indexed bare fitted skin from sole to anatomical crown in rest pose, excluding hair, equipment and footwear. Reconcile the authoritative design, current mesh and requested target. Record centimeters, segment lengths and joint centers separately from dimensionless body sliders. Never infer kilograms from a weight slider.
3. For an authorized [physical adjustment](../../../docs/pipeline/characters/body-profile-1229.md), keep the face and limb proportions. Scale meshes, joint translations, inverse binds, translation tracks and morph deltas consistently. Use bounded local contour edits for shape. Check section widths, flipped or collapsed faces, weight and UV integrity, both outfits and pack removal. Convert units once per boundary. Install the fitting adapter before paint and measure the mounted world-space result.
4. Measure [vertical support](../../../docs/pipeline/characters/shared-support.md) on the final skinned sole for each foot, each shoe variant and bare feet. An ankle or toe proxy can agree while tread sinks. Retain the knee pole, feasible reach, original foot orientation and toe roll. Recompute after a body or shoe change.
5. For [horizontal slip](../../../docs/pipeline/characters/stance-xz.md), track the same sole material point across each interval. Use a fixed baseline support mask and the same world velocity estimate for each candidate. Report added and lost support, per-foot travel, worst intervals and direction changes. Preserve amplitude, timing and roll. A lower aggregate may hide worse walking or sneaking. Recheck actual engine displacement independently.

## Loaded steps and landings

1. Mark the last loaded toe, free flight, first and second touchdown, compression and release from evaluated soles. Track each foot independently. Hold a planted material point in world space, allow heel roll about the pivot and release the free leg. Delay airborne yaw until push-off. Complete horizontal placement before the interpolated sole crosses into contact.
2. Transfer the combined body and prop load during double support. Project estimated mass along the ankle line from the supporting foot to the receiving foot. Check that it moves toward the receiver before the other foot lifts. Verify the shoe contacts too. This projection is a balance cue, especially unreliable for coincident feet, rapid turns or flight. Report assumed masses separately from measured forces.
3. Let contact precede the absorbing knee bend and hip drop. Preserve bend range at long strides by moving the pelvis within blade clearance. Transport the knee pole through near extension. Offset the chest response in time, keeping shoulders, hands and tool coordinated. Compare the contact pose with a later loaded sample and the actual low point. Check both the queued exit and the complete return.
4. Compare the same material point on the original mask, then repeat on each version's own loaded intervals. Count added and lost intervals. Inspect subframes using the player's local rotation interpolation. Report cumulative horizontal travel separately from peak interval displacement at the same rate. Native endpoints can cancel equal and opposite half-step drift. Sum the two distances. Use both endpoint gaps for each loaded interval and carry one material point across it. Recheck near-tied lowest vertices after float packing. Absorb residual correction during swing and constrain the knee plane. Check for hover, lost travel, knee snaps and new collisions after every lock.

## Retargeting evidence

A GLB can open in a posed idle. Convert axes and mesh space, recover rest transforms from the inverse bind matrices and verify them against the editable rig before rebinding. Key neutral channels explicitly when Blender retains the previous action's pose. Reopen both formats, alternate dissimilar actions and compare actual skinned surfaces as well as matrices at keys and between them.

Compare actual exported channel targets, interpolation, key times and values against the donor and each role's own control. Check disabled substitutions, helper tracks, cyclic metadata and the live sampling branch. Distinguish root travel, wrap jumps, camera changes and runtime corrections from changed source motion. See the [Astra source trace](../../../docs/pipeline/characters/astra22.md#inputs-and-failure-history).

Trace donor tracks through parent space, bind transforms and actual weights. Check both hands with props off. Measure each fingertip in palm space on every skin. Restore the underlying animation after contact. Review [transfer failures](../../../docs/pipeline/characters/astra40b-lessons.md#trace-the-deformation).

## Elbow continuity

Track the upper arm, forearm and wrist separately. Project the shoulder-to-elbow vector onto the plane normal to the shoulder-to-wrist line. Transport the previous bend direction by the shortest rotation between successive line directions. Measure the signed angle from that transported direction to the current one about the new line. Accumulate the signed increments over a short interval in seconds. Comparing endpoints alone loses a complete turn.

Near extension the projection can collapse. Retain the last reliable pole, flag ambiguous samples and compare elbow displacement, silhouette and local wrist velocity before intervening. Distinguish a torso turn or inverted roll from elbow swivel. For a closed grip use the [alternate elbow path](../equipped-motion-review/references/long-weapons.md#remove-a-hidden-elbow-revolution).

## Equipped action review

For [single-hand motion](../equipped-motion-review/references/single-hand.md), track per-hand grip history and signed stroke direction. For aerial rotation, compare body articulation and axis stability independently.

For Amemori weapon design and changes use [equipped motion review](../equipped-motion-review/SKILL.md) for source reconstruction, grip, impact, shared movement, exchanges and interruptions. For facial or gesture layers check [social controls](../character-room-review/SKILL.md#expressions-and-social-layers).

For abrupt movement use the [frame review](../equipped-motion-review/references/frame-review.md) before smoothing a strike or planting a foot. Map game contracts to mounted actions. Label variants, exercises, substitute tools and missing equipment. Verify the actual mesh, working end, grip zones, hand assignment and release event. Test direct launch as well as selection after another action.

When references are requested, record the viewed source and timestamp for each covered action. Mark family analogies and unreviewed phases. Compare reference, original and trial at preparation, load, contact or release, follow-through and recovery, including the intervening motion. Identify which tracks were redesigned and which were retained or adjusted by runtime IK.

Check stance, planted feet, pelvis, torso, shoulder and elbow bend direction from front and profile before fitting fingers. Trace the elbow plane through extension, wrist twist, shaft clearance and working-axis velocity. Reject a backward bend even with exact palm targets and clean digit samples. Recheck [the actual skinned grip](../blender-anime-character/references/motion-source-coverage.md#held-objects-and-transitions) under load and interruption. See [the rejected Amemori study](../../../docs/pipeline/characters/motion418.md).

## Body self-contact

- Apply the [body policy](../blender-anime-character/references/human-deformation.md#body-overlap). Inspect the uncovered body first. Recover covered faces for measurement while leaving the requested outfit mounted. Sample final skin positions after pose, grip and joint corrections.
- Distinguish a shared joint crease from one limb entering another region. Bound exclusions to the actual bend. A distal upper arm entering the chest still fails. Inspect borderline faces and fingers visually. Record proxy hits, triangle crossings and measured depth separately.
- Diagnose at the source. Fix local pinching with weights or corrective shapes. For distant contacts adjust reach in the moving body frame, preserve wrist orientation and recheck timing, grip and both hands. Restore temporary edits before each mixer evaluation. Compare a repeated seek after another pose.
- Within the requested scope, densify attacks, rolls, jumps, throws, hand exchanges and prior failures. Match a fast scan to full playback at the same clocks using contacts and wrist positions. Check transitions and swept motion separately. See [Body 84](../../../docs/pipeline/characters/body84.md) for a replayable example.

## Paired motion screens

- Join by clip identity and normalized phase. Reject duplicates, missing phases, mismatched matrices and partial workers. Compare actual time, style, equipment, solver history and loop endpoints. Padded bone buffers can exceed joint count.
- Count affected, newly affected and worsened poses separately for body, self, layers and props. Remeshing changes triangle density. Verify visible depth and persistence before ranking fixes. A sparse catalog sweep does not establish continuous clearance.
- Use the [paired Amemori screen](../../../docs/pipeline/characters/rain73.md#reproduce-the-73-screen) for an example. Record whether contacts were reconstructed from skinning or measured on final rendered surfaces.

## Release and contact

On a shared skin identify digits from actual influences. Keep the role-specific palm origin. Include the palm boundary ring when moving pads. Approach a real face, check the whole swept patch, bound corrections and record failed fallbacks. Transfer deformation to nearby glove sections. Rebuild from rest on each seek. Blend back through release. Preserve the socket and bone motion in surface-only work.

A nearest-vertex gap can miss edge contact. Record face crossings, independent inside votes, correction distance and support separately. Check every manual tool on the mounted hand and repeat the worst samples in flight and through interruptions. See [Astra grip failures](../../../docs/pipeline/characters/astra25.md#regressions-to-reproduce).

- Compare both wrist paths with the socket manifest. Select the active hand from the exported motion. Check the signed forward velocity of the prop center. A valid event marker can land in recovery.
- Preserve the game event contract when retiming a preview. Map the forward swing smoothly onto release, sample world transforms on both sides and keep the release transform continuous. Restore the requested pose after sampling. Test a direct seek past release, rewind, loop and interruption.
- Fit opposition and opening to actual prop surfaces. Check all five digits on the rendered hand, including numbered mesh names. Test the moving prop through follow-through. Report gaps, penetration estimates, probe coverage and assumptions separately. See the [Astra throw case](../../../docs/pipeline/characters/static-fitting.md#throw-timing).

Check both triangle directions, closest faces and edge pairs. Compare props off, automatic and manual. Include onset, contact, release and recovery. Retest after mesh replacement.

## Soft attachments

### Fixed-step physics

- In a [focused cloth replay](../gravity-drape-review/SKILL.md#focused-regression), skip only stateless observations. Run the full fitting path on every tick. Sampled differences across gaps cannot establish consecutive velocities, accelerations or swept contact. Keep terminal clamping distinct from a natural wrap.

- Accumulate elapsed simulation time at the selected rate. Derive pose time from an integer tick and a time origin. Advance the mixer, moving supports, contact solver and inertial state on every owed tick. Retain finer integration steps, solver passes, sample density and collision order. Defer only work proven to have no effect on subsequent states.
- Distinguish a natural wrap from a seek, replay, remount or new clip. Preserve history through wrap. Define which state resets or carries across a switch and test re-interruption. A deterministic reset does not establish velocity continuity. Keep camera redraws and repeated paused frames from advancing dynamics.
- Compare identical simulated times under low, high and irregular display rates. Include a stall longer than the legacy reset threshold, multiple wraps, interrupted gestures and return to the original clip. Compare phase, bones, velocities, loads, contact results and deformed geometry. Check both sides of each boundary. Record missing observations separately from missed ticks.
- Preserve debt and measure recovery with [room timing checks](../character-room-review/SKILL.md#playback-performance). A time-scale change, pose buffer or forced catch-up invalidates a live trial.
- For [parallel solvers](../character-room-review/SKILL.md#parallel-solvers), partition independent vertices or channels. Retain sequential updates wherever the next constraint reads the previous write. Preserve seam synchronization, traversal order, precision at each store and the original comparison at slack thresholds. Keep grazing or uncertain parallel rays eligible for exact tests.
- Regression-test skin edits, singular transforms, changing visibility and pack remounts. Compare acceleration against the same pose history. Identical outputs can preserve existing intersections or excessive strain.

#### Gait transitions

- First compare independent entries through wrap. Then switch with the playing room controls in both directions, reversing again during a blend. A new URL only tests startup. Check actor and worker identity, support positions and cloth state immediately before input, at zero elapsed time and over the next ticks.
- Align locomotion phase using the actual leg cycles. Blend from the current weights and evaluate cloth once against the blended supports. Keep gait selection in the mixer. Preserve inertial history. Recheck foot slip, pelvis-relative cuff displacement, velocity and acceleration across switches. A stationary input frame alone proves only positional continuity.
- Compare identical input schedules. After blending begins, poses can legitimately differ from a control that remounts. Check repeatability on a second run of the same build. Test pause, reset, other clips and remount separately. See [427 limits](../../../docs/pipeline/characters/cloth427.md#handoff-verification).

#### Travelling loops

- Separate exact source endpoints from fixed ticks. A floating-point duration slightly longer than an integer tick can create a near-zero extra interval in a survey. Keep the historical schedule for parity. Independently advance the actual clock past wrap and inspect at least two ticks on each side.
- Compare the world trajectory, parent-transformed root translation, relative joint motion and local cloth deformation. A shared fabric object does not prove that internal solvers retained velocity. Check support rotation, pinned targets, free positions and contact history.
- For a repeating translation, test moving previous world positions and targets by the same first-minus-last root offset. Preserve velocities and the motion inside the tick. Never apply the offset to both actor and cloth. Exclude seeks, teleports, remounts and clip switches. Verify unaffected clips, rotated parents, both directions and a stationary control. See [the Amemori experiment](../../../docs/pipeline/characters/shared-cloth.md#evidence-and-next-decision).

### Moving supports

- Preserve immutable cut dimensions before placement. Bind to the visible geometry after cloning. Rebuild stale handles on remount. Apply [attachment constraints](../gravity-drape-review/SKILL.md#cut-response) after swing on both scalar and batched draw paths, including deferred draws. Restore before advancing. Compare a paused redraw, motion and remount for drift.

- For [layered skirts](../gravity-drape-review/SKILL.md#layered-skirts), separate waist transport from thigh support. Check world motion and knee motion relative to the pelvis on both sides of the sampled step. Compare the faster knee with the clip distribution. A slow hold can occur mid-clip. Verify time mapping before using [source speeds](../../../docs/pipeline/characters/cut319.md#phase-check).
- Resolve contact against the moving support at the same substep. Use the supporting layer's velocity for cloth-on-cloth contact. Limit friction by normal reaction and relative tangential speed. Apply each impulse once to velocity carried into the next step. Keep pins fixed to their moving attachments.
- Trace the same material row through contact, redistribution, inverse skin write and final deformation. Maxima at different stages may belong to different rows. A change across multiple stages does not identify the faulty operation.
- Compute neighboring forces from one state before updating velocities. Test matching velocities, opposite slip directions, sticking, release, support switches, zero-time redraw and reset. Check [loss during reconstruction](../gravity-drape-review/SKILL.md#sliding-and-compression) before increasing friction or stiffness.
- Under vertical load, free the hem to slide up and settle under gravity. Check squats, jumps and landings within scope. Watch for discontinuities when contact releases or the nearest leg changes. Keep unsupported folds free and check zero-time redraws.

- For [turned hems](../gravity-drape-review/SKILL.md#sleeve-roots-and-turned-hems), distinguish a pinned return from a free edge. Reset history on solver changes. Verify an unaffected action with the same sampled vertex history and test switching separately.

- Inventory the actual support, free span and rigid details per side. Sample an immutable bind ring through its weighted bone transforms. Track a second point off the pivot to capture rotation. Use separate regions for free hair with a shared displacement field for highlights. Let a long tail follow a moving intermediate support.
- In world axes split the attachment into actor translation and a relative vector. Keep rotation in the relative term. Difference each in animation seconds. Divide velocity differences by the interval between their midpoints. Verify the sums against the world trajectory. Never add root travel twice or infer forward motion from in-place gait.
- Choose one frame. In a translating frame use gravity minus total support acceleration and transport the seam once. In world space move the pins each substep and let constraints transfer the load. Never subtract pin acceleration again. Use cloth velocity relative to the air for drag. Label estimated entrainment and density. Check resets and unequal steps with [88b](../../../docs/pipeline/characters/motion88.md).
- Trace [final cloth motion](../gravity-drape-review/SKILL.md#softness-in-motion). If keys overwrite dynamics, retain the supported edge and give the free span one solver. Couple faces at the seam and preserve material lengths, shear and local bending. Invert the actual skin blend for world corrections. Restore display geometry before the next sample. Feeding fitted positions back into the support caused paused drift in [Swing 85](../../../docs/pipeline/characters/swing85.md).
- Exercise translation alone, joint rotation alone, combined motion, sudden stop, settling, pause, loop, seek and teleport at several rates. Check real vertex travel with the added response disabled at the same time. Separate solver state, rendered geometry and collision evidence.

- For [soft cloth](../gravity-drape-review/SKILL.md#softness-in-motion), match clocks, bone matrices and support loads. Measure free-edge motion relative to the wrist through reversal and wrap. Separate local bending from world speed. Inspect shared displacement and late overrides before changing gravity or damping.

### Suspended trim

- Classify the attachment from its construction. Trace the rendered stud, ferrule, strap or seam to its moving support on each outfit. Recompute offsets from that style's geometry. A nearby bone or mesh origin can leave the top floating. Check similar parts on the other side, belt and pack.
- For one free end, pin the real root, preserve length and let gravity settle the free span toward world down. Keep intentional routing over an obstruction fixed up to the last guide. Apply inertia only to the free span. Transport the end fitting and all rigid details together. For a tether with two anchors constrain both ends, preserve width and carry the transverse frame to prevent edge swaps. Keep sewn trim on its support.
- Measure root gaps, length, end alignment and roll after the final skin and player overrides. With the support held still, advance physics to test settling. Separately pause and redraw to test drift. Check turns, stops, remounts and both styles. Match [C152 and C153](../../../docs/pipeline/characters/release-C153.md#repair-history) only for the corresponding constructions.

### Attachment checks

- For [loaded webbing](../astra-fitting-audit/SKILL.md#backpack-webbing), follow the moving torso immediately and damp only residual equipment motion. Preserve clothing and arm swing. Reset history after seeks, switches and remount. Compare uninterrupted playback with isolated poses at the same clocks, including wrap and reversal.
- Replay every frame of walk and run from the same entry history. Track both edges by material station after final deformation in chest space. Report peak adjacent-frame displacement with frame pair and station. Check reversals and support switches against the worn mesh. Chord changes mix bending and stretch. Verify rail length, width, twist and contact separately. Test wrap and interrupted playback explicitly.

- Inventory [hanging assemblies](../../../docs/pipeline/characters/hang61.md) by role, slot and mesh, including generated children, rigid details and retention hardware. Separate intentional joints, free ends, body, garment and adjacent gear. Pivot at the true anchor or taper offsets to zero there. Carry rigid components together. Apply display corrections to a copy of the simulated path to avoid feedback.
- Compare each pair at matching phases with equipment off and remounted. Check new contacts outside the original target, including wrists, swinging sleeves and neighboring fasteners. Isolate the part that regressed before moving a whole assembly. Verify that a cleared object remains attached.

- Derive attachment roots from each mounted style. Bind the end fold to the rendered last section, including its transverse orientation. Convert back through the trim's own blended skin transform. Reject missing or singular transforms. Keep the rigid end fitting intact.
- Preserve successful swing while isolating local contacts. For a contact-only fix compare free-panel positions in the same arm frame at matched times. After a construction change compare silhouette, reach, drop and phase across both arms instead.
- For persistent jitter inspect angular cutoffs, variable substeps and velocity history. Prefer continuous bending resistance. Repeat high-risk poses after a passing run. For a controlled stop replay to the same pose at both rates, hold skeletal time and advance cloth time only. Verify the held joint matrices. Report travel from stop and residual per-step motion separately. Use [Tailor's stop protocol](../../../docs/pipeline/characters/tailor35.md#evidence-and-limits) for that candidate.

- Inspect the bind mesh first. A strip with only two end rings rotates as a board. Anchor its sewn edge using actual blended weights. Give the strip intermediate sections, distributed inertia, gravity, damping and length constraints. Couple folds, fasteners and attached cards to the correct station. Test the centerline against the rendered strip and measure curvature relative to the endpoint chord over time.
- Track each moving support in the same world frame. For cyclic clips estimate acceleration across wrap in seconds, settle the damped response and compare support and corner extrema on both swings. Check slow flare, reversals, wrap and settling at matched 30/60 Hz. Distinguish retimed baked motion from a fresh solve.
- Measure material paths on both faces and lining separately from projected span. Solve each binding rail against its own cut. A copied outer rail stretches the shorter inner edge. After smoothing or subdivision, measure the rendered rails again. Keep the terminal tangent aligned.
- Preserve material coordinates across folds. If interpolation loses length or reverses a face, refit denser cloth samples at the original clip times. Keep bone tracks and duration unchanged. Check between the new keys with player corrections active. See [gravity review](../gravity-drape-review/SKILL.md) and the [rejected length trial](../../../docs/pipeline/characters/tailor40.md).
- Simulate free fabric under gravity with stretch, crosswise tension, bending resistance, inertia and damping. Gather folds when the arm drops. Apply support near actual contact and damp outward impulses. Inspect compressed areas and tip spikes. Keep the body motion unchanged.
- Warm up from the held pose on reset. Substep in seconds, account for changing step size and avoid integrating a repeated timestamp. Compare lift and descent at matched angles, moving tip and middle vertices, then compare first and settled poses. Use interpolation or an exact frame pair. Check more than one frame rate. See the [controlled lift](../../../docs/pipeline/characters/astra33.md#measurements-and-limits).
- Compare rest, acceleration, reversals and settling. A swinging rigid transform can show large travel. For [impact holds](../gravity-drape-review/SKILL.md#impact-and-settling), separate arm motion, support drift, simulated travel and reconstructed tip motion. Report actual vertex motion separately from solver states, guide length, edge strain and collisions. Test [state continuity](../blender-anime-character/references/targeted-repairs.md#secondary-motion) across pauses, seeks, wrap and interrupted playback. Preserve natural actions.

## Review sequence

1. Map exact clip IDs, intent, entry pose, contact, hit, release, cancel window and recovery. Retiming requires event updates. Follow [source coverage](../blender-anime-character/references/motion-source-coverage.md).
2. For every held item, read [human operation and loads](../blender-anime-character/references/human-tool-motion.md) and [collision and transition rules](../blender-anime-character/references/motion-source-coverage.md#held-objects-and-transitions). Check the actual task before reusing a clip. Test the most constrained pose first.
3. Classify locomotion from foot contacts. Walking needs alternating support and double support. Ordinary running needs flight, single-foot impact absorption, arm swing and appropriate lean. Compare cadence, stride, speed, slipping, weight transfer, starts and stops against character scale and human reference. Changing playback speed alone is insufficient.
4. Compare similar clips side by side. Enter from the evaluated preceding pose. Test normal completion, cancellation, repeated triggers and re-interruption. Check lingering pose or cloth weights, direction, support and object attachment. Retest after integrating shared code and per-character corrections.
5. Use [joint diagnostics](../blender-anime-character/references/human-deformation.md) for volume loss, digit synchrony, IK and rotation discontinuities. Consult [secondary motion](../blender-anime-character/references/targeted-repairs.md#secondary-motion) when transferring state between views.
6. Verify integrated playback through [room review](../character-room-review/SKILL.md).
7. Complete the [motion review](../blender-anime-character/references/quality-gate.md#motion-checks) and [character acceptance](../blender-anime-character/SKILL.md#motion-acceptance). A missing export, load reference, angle curve or playback remains pending. Preserve known violations as failures.
