# Heavy combat motion

Use this for coupled body and weapon corrections, attack branches and interrupted recoveries. Follow the [source workflow](../../blender-anime-character/references/motion-source-coverage.md#choose-inputs) before designing a new take. Keep [weapon-specific poses](weapon-actions.md) separate from shared mechanics.

## Diagnose the full chain

1. Resolve the action ID, stance, lead hand, grip stations, handle axis, working edge, blade normal and target. Inspect the actual exported skeleton, rest and inverse bind transforms, driven tracks and prop scale. Compare an unmodified transfer against the solver output to isolate a bad source, a coordinate error or a replacement curve.
2. Block the arc from support, pelvis, chest and shoulder reach. Put both palm frames on one rigid weapon. Share rotation through clavicles, elbow swivel and forearm roll. Refit the legs and trunk when moving the guard away from a knee. Preserve the weapon relative to the moving chest during torso edits. Reconstruct both grip stations after retiming rotations.
3. Inspect palm, thumb, finger pads and forearm rotation from both sides at carry, acceleration, contact, reversal and handover. Check left and right independently. Allow only the intended hand and handle contacts for that phase. Check the pommel, grip, guard, flat, edge and tip against hands, opposite limbs, trunk and floor. Include deep flexion, interpolation and any temporary palm release.
4. Measure the working point in world and pelvis space. At a cut compare its velocity with the intended edge direction and cutting plane. Check the sign through contact. Separate thrusts, flat blocks and deliberate ground carry. A clean tip trace can conceal a crossguard passing through the arm. Record the mesh coverage and excluded pairs.

## Carry momentum into the next strike

- Estimate the mass distribution along the weapon. About the grip, include each part's inertia about its own centre plus its mass times squared perpendicular offset. Use the changing lever arm under gravity, grip acceleration and available braking effort to time deceleration. Mark estimates as assumptions. Give a long blade room to continue, lower, redirect or rise through a turn.
- Inspect approach, impact, follow-through, redirect and arrest in real seconds. Compare tip velocity, angular velocity, sudden changes, reversal timing and time spent near rest. Matching endpoints can hide a hard stop or forced pullback.
- With a timely queue, choose a moving exit after impact and a compatible entry before the next hit. Carry the step, hip turn, trunk and grasp through the transfer. Preserve the last usable outgoing velocity and first incoming velocity. With no input finish braking and settle. After the cut window finish through a compatible stance. Once committed, keep the current transfer and defer replacements.
- Use direct joins for compatible moving loops. Otherwise enter through the authored start and leave through the finish. Compare queue repeat against solo wrap. A repeat of a trimmed inspection range proves neither.
- Use the [loaded-step checks](../../blender-game-motion-extended/SKILL.md#loaded-steps-and-landings) when either foot changes support. Keep motion through the hips while the planted point stays fixed. Inspect the last grounded interval and first landing interval even when both native keys look clean.

## Sustained attacks

- Map the whole action and its start, loop and finish by stable ID. Assemble the whole from the actual phase samples, remove only duplicated boundary keys and preserve travel. Verify each phase after forward kinematics. Apply the same accumulated world travel to the hips and prop. Subtracting a world offset from local hip channels creates false errors under a rotating root. Keep the display label, input hints and effect consistent with the [mounted family](weapon-actions.md#rotations-and-other-families).
- For a queue into the whole action, use the start's entry before the first accent. Depart from the finish after the last accent while it still carries motion. A primary marker near the end can skip nearly the whole series. Keep the full accent list separate from damage dispatch.
- For a held action use the direct moving loop seam. On release play one finish. A timely follow-up uses the moving exit. A late or missing input completes the loaded recovery. Test the start alone, repeated cycles, release, finish alone, whole into a different attack and a replacement after commit.
- Protect the first and last two keys and the neighbors on both sides of each departure and resume when changing a shared trajectory. Match translation and rotation with the destination offset applied. Inspect the next free interval for a stall or speed spike. Test one tick before, at and after the window in the actual player.

## Reopen the actual bank

Map public IDs to internal names before resolving state transfers. Read departure, resume, sample rate, event and actor offset from the selected bank. For the project's shared-key clips, compare two samples on each side after applying the target offset. Skip the duplicate endpoint, keep fractional time, and apply each consumed segment's travel exactly once. A connector replaces the abandoned recovery and skipped lead-in. Schedule the next event at its source tick minus resume, divided by the source rate.

Exercise early, boundary, late, replaced and repeated inputs. Inspect queue cancellation before and after commitment, mixed defense, hitstop and a final unqueued return. Compare both players on identical source time where appropriate. Verify per-hit windows separately from the primary review marker. Report route planning, measured contacts, visual review and game acceptance separately. See the [project handoff](../../../../docs/pipeline/characters/handoff-0101.md#resume-the-right-room) for the retained baseline and verification commands.
