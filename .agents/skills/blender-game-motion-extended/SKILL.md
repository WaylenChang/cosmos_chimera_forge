---
name: blender-game-motion-extended
description: Build and verify game motion, retargeting, tool contact, interrupted transitions and secondary motion for cloth, sleeves, straps and hanging accessories.
---

# Game motion

For [fitting copies](../../../docs/pipeline/characters/static-fitting.md#integration-checks), retain the sealed art. Verify each recipient's scale, joint centers, bind pose and garment response before reusing a donor rig. Test uncovered bodies separately when available. Record missing coverage and never require reciprocal technique transfer.

## Retargeting evidence

Compare actual exported channel targets, interpolation, key times and values against the donor and each role's own control. Check disabled substitutions, helper tracks, cyclic metadata and the live sampling branch. Distinguish root travel, wrap jumps, camera changes and runtime corrections from changed source motion. See the [Astra source trace](../../../docs/pipeline/characters/astra22.md#inputs-and-failure-history).

Trace donor tracks through parent space, bind transforms and actual weights. Check both hands with props off. Measure each fingertip in palm space on every skin. Restore the underlying animation after contact. Review [transfer failures](../../../docs/pipeline/characters/astra40b-lessons.md#trace-the-deformation).

## Release and contact

On a shared skin identify digits from actual influences. Keep the role-specific palm origin. Include the palm boundary ring when moving pads. Approach a real face, check the whole swept patch, bound corrections and record failed fallbacks. Transfer deformation to nearby glove sections. Rebuild from rest on each seek. Blend back through release. Preserve the socket and bone motion in surface-only work.

A nearest-vertex gap can miss edge contact. Record face crossings, independent inside votes, correction distance and support separately. Check every manual tool on the mounted hand and repeat the worst samples in flight and through interruptions. See [Astra grip failures](../../../docs/pipeline/characters/astra25.md#regressions-to-reproduce).

- Compare both wrist paths with the socket manifest. Select the active hand from the exported motion. Check the signed forward velocity of the prop center. A valid event marker can land in recovery.
- Preserve the game event contract when retiming a preview. Map the forward swing smoothly onto release, sample world transforms on both sides and keep the release transform continuous. Restore the requested pose after sampling. Test a direct seek past release, rewind, loop and interruption.
- Fit opposition and opening to actual prop surfaces. Check all five digits on the rendered hand, including numbered mesh names. Test the moving prop through follow-through. Report gaps, penetration estimates, probe coverage and assumptions separately. See the [Astra throw case](../../../docs/pipeline/characters/static-fitting.md#throw-timing).

Check both triangle directions, closest faces and edge pairs. Compare props off, automatic and manual. Include onset, contact, release and recovery. Retest after mesh replacement.

## Soft attachments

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
- Compare rest, acceleration, reversals and settling. A swinging rigid transform can show large travel. Report actual vertex motion separately from solver states, guide length, edge strain and collisions. Test [state continuity](../blender-anime-character/references/targeted-repairs.md#secondary-motion) across pauses, seeks, wrap and interrupted playback. Preserve natural actions.

## Review sequence

1. Map exact clip IDs, intent, entry pose, contact, hit, release, cancel window and recovery. Retiming requires event updates. Follow [source coverage](../blender-anime-character/references/motion-source-coverage.md).
2. For every held item, read [human operation and loads](../blender-anime-character/references/human-tool-motion.md) and [collision and transition rules](../blender-anime-character/references/motion-source-coverage.md#held-objects-and-transitions). Check the actual task before reusing a clip. Test the most constrained pose first.
3. Classify locomotion from foot contacts. Walking needs alternating support and double support. Ordinary running needs flight, single-foot impact absorption, arm swing and appropriate lean. Compare cadence, stride, speed, slipping, weight transfer, starts and stops against character scale and human reference. Changing playback speed alone is insufficient.
4. Compare similar clips side by side. Enter from the evaluated preceding pose. Test normal completion, cancellation, repeated triggers and re-interruption. Check lingering pose or cloth weights, direction, support and object attachment. Retest after integrating shared code and per-character corrections.
5. Use [joint diagnostics](../blender-anime-character/references/human-deformation.md) for volume loss, digit synchrony, IK and rotation discontinuities. Consult [secondary motion](../blender-anime-character/references/targeted-repairs.md#secondary-motion) when transferring state between views.
6. Verify integrated playback through [room review](../character-room-review/SKILL.md).
7. Complete the [motion review](../blender-anime-character/references/quality-gate.md#motion-checks) and [character acceptance](../blender-anime-character/SKILL.md#motion-acceptance). A missing export, load reference, angle curve or playback remains pending. Preserve known violations as failures.
