# Single-hand combat

Use the [review handoff](../../../../docs/pipeline/characters/handoff-single.md) for pinned builds, action IDs and measured examples. The thresholds there describe one rig. Preserve the user's latest correction per phase. A request to keep a pose protects everything outside the specified change.

## Resolve the hands

1. Resolve each stable slot, alias and accent to the mounted prop, animated scale, hand, grip, working end, event and queue window. A shield node can be hidden. A dagger bank can share a name with a wand. Check crouch, sneak, dash, jump, roll, backward and alternating attacks individually. Exclude unrelated casts, throws and inactive props.
2. Preserve the original, a playable draft and previous comparisons. Separate actual skeleton inputs and borrowed timing from hand-authored layers and reference film. Prefer clear views of hands, axis, foot release and landing. Record intervals, gaps and rights. See [source coverage](../../blender-anime-character/references/motion-source-coverage.md).
3. For Amemori, sword and dagger rising cuts become forward-grip thrusts. Replace dagger side sweeps and downcuts with directed reverse-grip thrusts. Keep the sword downcut vertical. Give dual wielders lateral escapes, line changes and alternating cover and counterattacks. Shift weight behind a mounted shield, absorb load and counter from cover. Retain the axe's working edge.

## Persistent grip

- Store forward and reverse idle and ready poses independently. Preserve the outgoing grip per hand through recovery, movement and idle until an incompatible next action requires a change. Avoid forcing a reverse blade to point at the target while waiting. Test same grip, changed grip, alternating hands, missed input and return to idle. Avoid shared mutable arrays between poses.
- Start hand travel before the pivot. Release fingers in sequence, accelerate the handle around a supported pinch inside the palm, brake quickly and reclose while still moving. Keep the gripping hand mobile. Move the free hand out of the lane before altering the striking hand. Never flip the blade in recovery just to avoid a crossing.
- Reconstruct the exported handle relative to the palm. Check both ends of its graspable length and the actual facets. For each digit record signed surface distance, depth and the angular position of contact around the shaft. Require support from distinct opposing fingers throughout the pivot. Two nearby fingertips on the same side can still drop the handle. Inspect close views at opening, midpoint and closure. A small seat error or opposition proxy alone cannot prove grip force.
- Use extra keys locally for a fast regrip. Derive sample counts from each connector's density. Resolve source and destination key times before joining takeoff, landing or another density. Keep boundary poses and velocities intact. Recheck interpolated fingers and prop transforms in the real mixer.

## Strike and momentum

- Evaluate each hand around its own hit. For a thrust project tip and hand displacement onto the working blade direction. Measure forward feed, transverse drift, velocity alignment, acceleration, penetration, braking, withdrawal and unintended backtracking. For a downcut check signed descent and side travel. A long tip path can be a sweep. Correct direction before comparing speed and arc to a valid control.
- Roll or jump markers can sit on the somersault. Locate the actual hit after traversal. Protect the first and last accents and the whole committed stroke from early departure and late resume. Carry root velocity, loaded foot, hip and arm rotation and weapon momentum into the next action. Allow full recovery on a missed window. Check short blade extraction, sword follow-through and heavy head braking separately.
- Preserve elbow bend planes, solve forearm roll across adjacent phases and unwrap accumulated twist around the limb axis. A small per-frame angle can hide several turns. If the tip path works, keep it and redistribute rotation through shoulder, elbow, forearm and palm. Keep collision corrections local to the affected phase. Check the neighboring hand's next hit again.

## Turns and airborne attacks

- Fix the strike interval before measuring. Use the same bounds on both versions. Exclude entry and braking from the score. Project each working point onto the intended plane and sum signed unwrapped angle increments. Inspect the slowest interval, reversals, radius and end speed. Check hilt, blade and tip separately. Retest around a fixed center to catch apparent turns caused by pelvis travel. Reject near-zero radii. Never splice positive fragments into a full turn.
- For a ground sweep, horizontal rotation means yaw around the vertical axis. Heights and pitch can vary. Keep the named control's high and low paths, hip lead, supporting forefoot and shield offset. Add only the missing yaw through the shoulder and arm. Measure height and pitch errors over the whole take. The hands may require different corrections. Preserve a single accelerating turn through the strike. Check the loaded pivot and the next foot plant through both seams.
- Show a standing dip, arm drive, knee lift and push. Initiate banking and torque from support, carry the rising mass into a horizontal long axis and turn the blades continuously in a vertical plane. Avoid a midair restart. Exchange reach and tuck between opposite arms and legs. Offset pelvis, shoulders and gaze. For stiffness, increase controlled joint excursions before adding axis drift. For instability, reduce tilt while preserving articulation. Use repeatable phase curves and compare both controls.
- Track modeled mass center, moment of inertia and angular momentum in the translating frame. Label assumed masses, kinematic airtime and fitted components. A stable chest axis alone cannot establish physical plausibility. Open the legs before contact, strike into a low loaded landing and absorb the drop before rising. Check knee extension and toe slip.
- Run start, two cycles and finish through the serialized queue, including direct loop requests, interrupts and exits to ground attacks. Route grounded entry through takeoff and airborne exit through touchdown. Check signed travel through seams as well as within every cycle. Compare the assembled solo with its actual phase sequence.

## Heavy shield impact

Prepare under cover, drive with alternating loaded steps, then carry torso and shield into impact and brake under load. Repeat the middle phase at its original displacement. Use the shield face for the event. Track the weapon beside the rim in shield space, including fore-aft offset. Verify the actual sword point, axe edge or hammer face aims forward throughout the drive. A silhouette can hide a trailing axe. Check support and lowest shoe height together. Recheck the transition from impact into a pivot.

Use [frame review](frame-review.md) for impulse classification, support and regression reporting. Keep numerical coverage, selected visual checks and game acceptance distinct.
