# Long weapons and sliding grips

Use with [source selection](../../blender-anime-character/references/motion-source-coverage.md#choose-inputs), [family requirements](weapon-actions.md#two-handed-families) and [combo mechanics](heavy-combat.md). For a continuation start with the [current project banks](../../../../docs/pipeline/characters/handoff-melee.md#resume) or the [C and F controls](../../../../docs/pipeline/characters/handoff-poles.md#resume).

## Identify the actual performance

1. Join the action and combo catalogs to the equipped prop, hands and loadout. Resolve generic IDs and compatibility names by inspecting the mounted geometry. Separate melee from projectile use of the same prop. Keep one physical item in two hands distinct from two independent items, a shield or a stored prop.
2. For each public ID separate the dispatch contract (route, stance, entry, clock, impact, cut, resume) from pose inputs (pelvis, legs, torso, arms, fingers and rigid prop). A common rig or queue resolver can serve different performances. Where fresh performance is required, load independent source tracks and rebuild both the draft and refinement from the pinned map. Reading a prior bank for timings must never import its rotations. Record every fallback.
3. Check the embedded animation and motion on the source rig. Record file digest, license, mirrored side, per-layer joints, weights, source times, parent route and holds. A donor name or file count cannot establish coverage. Compare normalized motion after removing travel, then inspect retargeted joints before the prop solve. Watch for a shared weapon curve overriding the entire donor.

## Fit a moving grip

- Work in metres and seconds. Define the usable shaft interval, butt, balance, grip radius, head, edge and off-axis hull. Keep estimated mass and inertia separate from measured geometry. Use a moving chest frame for carry and a world-space target during extension. Let the pelvis and shoulders lead the weapon.
- Transform each palm centre into weapon coordinates. Measure longitudinal station from the **physical butt**, radial gap, thumb sign and palm roll separately. Log rear station range and hand spacing over the whole attack. A good impact pose can hide a sliding rear hand in the load or recovery.
- For range, project rear palm travel relative to the pelvis onto the strike line. Compare wind angle, tip reach, signed speed at the event and continued travel after it. A distant tip may already be retracting. Keep the rear station near the butt while the shoulder sends the hand and the guide changes leverage. For a sweep measure the transverse pass. Reject extra wind that drives the tail through the torso.
- Define opening and catch on the source clock. Solve both contacts before releasing the guide. Drive the open hand from shoulder and elbow reach, spread the digits, then close in reverse order. Keep the rear constraint active. Exclude only the intentionally free hand from held-grip error, including interpolated phases. Measure actual separation at full opening and continuity through recatch. Inspect finger pads on the mesh. A centred palm does not prove enclosure.
- In a roll, feed the handle into a compact carry and clear the passing shoe. Turn the whole arm assembly about the shoulder line, then roll the head about the shaft if needed. Check blade or flag, tail, hands and soles against the floor. Keep the tuck, lift and release on the matching movement and attack. In a spin, shift load before exchanging feet and follow the rotating chest with a free palm. Recheck every entrance into the turn.

## Remove a hidden elbow revolution

A clear prop and a small wrist angle can coexist with an elbow winding once around the arm. For each side use the [transported bend check](../../blender-game-motion-extended/SKILL.md#elbow-continuity). Locate the large excursion, confirm the silhouette and compare both paths around the same shoulder-to-wrist line.

- Keep the grip, arm lengths, endpoints, weapon and impact fixed. Unwrap the bend angle, subtract the redundant full turn and ease between the neighboring valid poses. Rebuild upper-arm twist relative to the chest and forearm twist relative to the hand. Rotating both bones identically can move the snap to the wrist.
- Recheck elbow displacement, local wrist step, palm orientation, fingertip contact, shaft clearance and seams. Reject a shortcut that reverses the intended bend or changes a valid spin. If grip or reach is infeasible, adjust chest and support first.
- In the 120 Hz study a 20-key window represented about 167 ms. A net excursion above 3.95 radians flagged review candidates. These are study settings. Scale the window to the actual rate and inspect the motion before changing it.

## Compare the export

Reopen the emitted GLB and interpolate local transforms before forward kinematics. Check keys, midpoints and dense problem windows, including shared movement, shifts in support and both ends of every affected connector. Compare natural speed, loaded steps, working-face direction, minimum floor distance and per-shoe travel on actual and fixed support masks. Count affected instants separately from intersecting pairs. Report changes per action and transition against both the draft and the retained sibling. Preserve a stronger earlier phase when a correction worsens visible movement.

Use the [mounted player checks](../../character-room-review/SKILL.md#combat-comparisons). Record remaining contact, visual review and gameplay acceptance separately. Never infer complete production collision coverage from a mannequin, an empty queue, a sampled screen or a visual effect.
