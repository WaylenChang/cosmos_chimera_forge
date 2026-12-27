---
name: gravity-drape-review
description: Diagnose garment motion across actions, including sleeve rotation, cuff kinks, walk/run transitions, sustained deep flexion, moving thigh support, friction, skirt sliding, bunching, reversed lining, pleat strain, sleeve compression, accessory drift and lost swing. Run focused comparisons on final skinned surfaces.
---

# Gravity and garment motion

## Choose the control

- Resolve release, motion baseline, pose study and candidate in [MEMORY.md](../../../MEMORY.md). Compare the same cut, arm clearance, pack, history and style. Disclose control changes. Preserve the accepted opening independently of inferred depth or fold count.
- For Amemori use the [action-specific handoff](../../../MEMORY.md). Use [motion history](../../../docs/pipeline/characters/motion-lessons.md#amemori-secondary-motion) and [gait guidance](../../../docs/pipeline/characters/tailor58.md) to trace overrides. Keep the widened endpoint exclusive to the T study. Retain each front cut and confirmed lip direction.
- Compare isolated binding and full sleeve along the forearm. Add unclipped dressed front, side, oblique and rear views. Check both arms, elbow and waist. Use [Astra construction checks](../astra-fitting-audit/SKILL.md#free-sleeves) for shell, lining, motifs and trim.

## Multi-action priority

- Prioritize shared failures within the requested scope. Use [focused regression](#focused-regression) for bounded revisions. Keep one solver and compare the same complete actions against the same control. Address failures shared by many actions first and protect already passing motions. Track measured, passed, failed, deferred and untested actions separately. A clean sample or an improved average cannot establish a pass.
- When repeated changes cycle between defects or improve one pose without improving coverage, stop that branch. Tell the user promptly which action, phase and garment are affected, what was tried, what regressed and why it remains unresolved. Preserve the best shared control and a reproducible example. Defer the outlier and continue other actions without waiting for approval.
- Revisit deferred cases after the broader pass, when new evidence suggests a different mechanism, or when the user explicitly prioritizes one. Keep them visible in the remaining scope. Do not relax acceptance criteria or add clip-specific fixes to raise the pass count.

### Focused regression

1. Read the [current handoff](../../../MEMORY.md). Resolve the candidate, matched control, source geometry and Release separately. Reuse verified raw clips and pictures. A summary can cover only the first completed clip.
2. Select affected actions and a small clean control. Keep action names in the harness. Replay every [fixed step](../blender-game-motion-extended/SKILL.md#fixed-step-physics) from the start in the original outfit. Sample before, at and after each failure. Verify IDs, times, mesh names and approach history. Report advanced poses, measured poses and elapsed wall time separately.
3. Compare each cut, wall and pose. Record added and removed contact identities by limb and cloth triangle on matching topology. Report newly affected pieces and the worst increases even when totals fall. Match dressed fixed and moving views using [room capture checks](../character-room-review/SKILL.md#bounded-captures-and-cleanup).
4. Distinguish sample improvements, persistent defects and untested motion. A sparse one-shot replay cannot certify continuous clearance, natural swing, wrap, remount or real-time performance. Keep promotion gates separate.

### Fast turns and resets

At a reported snap, replay from entry and log per-tick seam displacement, support rotations, reset reason, velocity history and worker completion on both sides. Distinguish a real seek or remount from fast continuous travel. In [808B](../../../docs/pipeline/characters/motion808.md) a forward flip crossed the teleport threshold every loop. Compare the unaffected wall, strain and contact before and after a substep change. Preserve history through genuine continuous motion. A reset fix alone cannot establish smooth playback.

### Shared solver checks

1. Pin the model, player, original cut, default outfit and clock. Compare complete matched actions from the same initial state. Use the [Amemori handoff](../../../docs/pipeline/characters/shared-cloth.md) for the study-specific tools and rejected branches.
2. Keep gravity, damping, air drag and moving supports on one time step. Use material parameters, pins, construction and contact for differences between pieces. Do not select constraints by motion name or phase. Trace later skinning, overlays and trim before blaming the integrator.
3. Compare both walls per piece, pose and face. Measure longitudinal and transverse paths against the cut, signed stretch and compression, area, paired distance, signed normal gap and opposing triangle normals. A correct distance can mask inversion. Verify the sewn and free boundaries independently. Report newly affected poses, including increases hidden by an unchanged group maximum.
4. Distinguish constrained compression from free stretch. Check skinned pin positions before modifying pressure. Neither extra iterations nor a lower mean strain guarantees contact safety. Preserve the best control if corrections transfer load to a neighbor, reverse a face or remove swing.
5. Check the same action through [fixed-step wrap](../blender-game-motion-extended/SKILL.md#fixed-step-physics). Use identical approach histories, both sides and isolated layers. Compare each mechanism against untouched controls before combining changes. Clean up via [capture recovery](../character-room-review/SKILL.md#capture-recovery).

## Softness in motion

1. Reproduce one visible failure at matched cut, equipment, history and speed. Trace the last writer from simulation through baked grids, clip overrides, strip rotations, fitting, binding and skinning. A moving solver can feed a rigid rendered strip.
2. Measure signed height along each face and column in world space. Separate support-to-tip drop from the final band's descent. Count local reversals before averaging. Report the worst magnitude, affected steps and coverage. An average can hide an inverted lip.
3. Remove proper rigid motion per face between adjacent samples. Compare the lower panel and lip separately. Check changing curvature, crease travel and both wrist reversals. World speed includes the arm, static curvature survives on a rigid shell and high residual can indicate a snap. Check synchronized front and profile views.
4. Warm up through wrap. Hold the actor while advancing cloth time. Verify fixed bone matrices and solver pins. Measure any sliding of the reconstructed opening separately. Compare early and late tip displacement, overshoot and remaining motion. A paused mixer alone cannot isolate settling. Flag ambiguous lag when signals are weak or periodic.
5. If the failure persists, isolate the responsible layer. Test a mechanism with a predicted effect. Stop repeating coefficient changes when evidence contradicts the model. Defer contact work in a motion-only study. Preserve rejected trials and report gaps.
6. Use the [current action handoff](../../../MEMORY.md) before capturing again. Historical probes may miss hidden skin, the underarm or a later override.

### Different drape across gaits

1. Reproduce the marked pose or label the nearest sample. Trace the same cut through attachment, sweep, contact, pin restoration, lining and final draw. Measure each wall against persistent coordinates on the moving shoulder cover. Track adjacent rotation and slip. A closed two-wall seam can still detach from the coat.
2. Compare the arm frame, elbow plane, gravity, integrated load, applied twist and free response in both gaits. Look for pose-dependent stiffness or a flexion target that steers the entire free span. Let the arm support the cloth through contact and relative friction. Carry the last stitch displacement smoothly into free rows. Preserve the authored swing.
3. Measure the opening **between opposing faces of one sleeve** at corresponding unsewn stations. Also measure the surrounding band, both arms separately, and the sewn end. Separate left-to-right silhouette width from opening. Trace adjacent 3D tangent turns and winding on both walls across the cuff, including the return. Inspect fixed profiles for a right angle, doubled surface or edge-on collapse.
4. Compare every longitudinal path with its own cut, transverse excess, local and total triangle area, normal orientation and nonrigid motion. A nearly constant gap can hide lost swing. Check the [gait switch](../blender-game-motion-extended/SKILL.md#gait-transitions) separately from independent entries. See [Amemori stations and controls](../../../docs/pipeline/characters/live-cloth.md#sleeve-regressions).

## Impact and settling

1. Match pose, equipment and approach history. Compare normal recovery with the same strike stopped at impact while cloth time advances. Check fixed front, both sides and back, then obliques and isolated openings. A moving camera can conceal twist.
2. Trace both walls from above the last support through the shared hem. Include a neighbor on each side of every join when measuring turns. Locate the worst row, column, face and time. Compare width, accumulated upward steps and adjacent tangent angles independently. A descending strip can still kink. Check that the crease did not just move one row down.
3. Compare longitudinal paths with the original cut and prior player. Include panel interiors, binding, area, paired shell-to-lining gaps, seam closure and swing. For a pinched mouth, release along the arm tangent. If one wall shortens, balance both around the shared tip. Reconstruct continuous tangents across sparse stations. Keep display corrections out of solver history.
4. Inspect impact, recoil and rest. Replay the full action for new contacts with the requested surfaces, including hidden skin, after all corrections. Repeat matched visual review while it yields progress. For a stalled case in a broader sweep, follow the [multi-action priority](#multi-action-priority). Preserve rejected trials.

## Cut response

1. Trace underside sections at waist, middle and hem. Identify sewn neighbors, sliding overlaps, open panels, fold returns and separate supports. A closed driver can carry an open outer layer. Do not weld adjacent free edges by proximity. Confirm any petticoat or hoop before assigning volume support.
2. Keep material compliance, seam topology and shape recovery independent. Allow transverse give only where specified. Let pleats open by changing fold angles and overlaps slide while preserving surface path lengths. Test large lateral expansion and rigid rotation on the original cuts. A solver tolerance or dead band does not bound the rendered strain.
3. Compare both walls in final world space with their own rest rows. Sum signed edge differences per row before taking positive maxima. Also inspect local edge strain, compression, warp, thickness, individual pins, seams and contact. A chord can widen without stretching cloth. A preserved row centroid can hide sliding anchors. Measure hardware across parts and flexible trim along edges separately.
4. Isolate the first violating stage across skinning, constraint projection, lining, contact retries and draw. Recheck all coupled constraints after each correction. Protect clean controls and compare complete motion coverage before promoting a fix. Use the [current Amemori control](../../../MEMORY.md).

### Deep flexion and thigh contact

1. Identify the priority phase from [relative knee motion](../blender-game-motion-extended/SKILL.md#moving-supports). For sustained contact, inspect free material length, overlap, support and vertical travel before tuning velocity response. For fast crossings, also test interpolated supports, swept contact and tangential slip. Keep clip names and timing out of the solver.
2. Report new and removed intersections, flips, opposed walls, signed strain and visible bunching together. Preserve separate controls when the best clearance worsens fit. See the [Amemori control map](../../../docs/pipeline/characters/motion-lessons.md#amemori-secondary-motion).

#### Sliding and compression

- Follow [substep motion](../blender-game-motion-extended/SKILL.md#moving-supports) from contact to material rows, each rejected projection and final skinned vertices. Record where displacement disappears. Compare proposals against the same baseline. A local tolerance against an intermediate state cannot bound a version-to-version change.
- Resolve the [selected Amemori control](../../../MEMORY.md#selected-amemori-fitting-room) before reopening a historical study.

### Panel overlap

- Separate flare, fold depth and contact response with matched controls. Measure actual panel area, hem path, width, depth and vertical reach. Count visible pieces by layer and identity. A radial edit can change area even without extra folds.
- Establish sewn rows and free overlaps from the cut. Match neighbors once in rest coordinates. Project edge separation onto a shared local width direction on both walls. Flag folded-back or degenerate axes. A negative projection alone cannot prove a visible opening. Compare against dressed views.
- Preserve sewn rows, material paths and trim. Test both directions, rotations, zero overlap and release. Record proposed travel, accepted motion and the final skinned result separately. Check the preceding and following poses for migrated stretch.
- Where hidden contact is explicitly accepted, retain the contact record and check occlusion through normal camera movement and recovery. Mark unsampled angles unknown. Do not hide geometry or restrict motion to pass.

## Layered skirts

1. Compare unloaded front, three-quarter, side and back silhouettes. Measure width and depth separately at matching waist, middle and hem stations. Preserve the sewn waist, pleat returns, trim and lining. Account for released flare in vertical length. Report recutting or area loss.
2. Inspect the heavier cloth through alternating steps, leg lift, release and stop. Keep local bending. Track hem position relative to its own waist station. At matched time steps compare typical and peak step size and second differences. Inspect the worst frames visually. Check the pose and force history before blaming stiffness.
3. Separate supported from free stations. Avoid double-counting thigh motion. Let unsupported pleats retain inertia. Resolve leg clearance again after side pressure and lag, then support the outer layer on the inner one. Test both faces and trim against both legs including covered skin. Report other contacts separately. Fixed local waist coordinates alone cannot prove contact with the moving sash.
4. If a moving waist pin crosses the pelvis axis, compare the direction against the cut in pelvis space before increasing damping. Recheck thigh support after any added lag. Where stretchable visual inserts are requested, bridge final lining edges around each closed ring, including the last join. Check weights, both faces and removal with the skirt. Keep these inserts force-free and report intersections separately. They establish neither clearance nor preserved pleat width.

## Sleeve roots and turned hems

- Map the shoulder cover, supported rear return, free walls, shared bottom and binding. Check crown and hem closure separately from sleeve-to-coat proximity. Track fixed material stations against the same-side cover. Report median, tail, maximum, largest per-step jump through wrap and adjacent span. A small nearest distance can hide switching or stretch.
## Follow the load

### Raised arm regression

- Test climb hold and movement on both arms. Trace gravity through the world grid, cuff projection, keyed replacements, fitting, binding and final skin. A correct grid can still produce an inverted hem. Projecting gravity onto the cuff plane loses its axial component when the arm rises.
- Keep the mouth around the forearm. Allow the free strip to bend along the arm under world gravity and inertia. Roll the opening where needed, spread the two faces around the elbow and rejoin the lower seam. Preserve the lining and motif anchors. Check arc length before accepting a lower tip.
- Compare signed world height from a stable material station to the tip on each face. Sum upward edge increments separately. Include interior columns, reversals and wrap. Use the [Climb 87](../../../docs/pipeline/characters/climb87.md) thresholds only for that cut and clip grid. Distinguish spatial inversion from the whole sleeve rising with a moving hand.

- Use the posed forearm for the signed lip tangent after skinning, the moving mouth for mirrored inward and rear offsets, and world heights for descent and rebound. Track distance to the gravity line in both horizontal axes. Check downward openings where projected gravity vanishes.
- For Amemori let the corner align before gathering inward. Follow with lower, middle and upper cloth in one broad fold. On lift release from the arm down. Compare onset, nearest alignment and peak bend using stable rest-pattern stations. Inspect each face against the paired centreline through hold, reversal and wrap.
- For periodic gait, difference each support trajectory in seconds across the cycle. Filter key noise, warm up the damped response and let the lower panel lag. Measure both swing extrema separately. Preserve arm tracks and distinguish baked guidance from simulated or interrupted motion.

## Continuity and contact

- A closed seam can still look detached. Check boundary distance, tangent reversal, changing constraint masks, tape straightening and shading. Measure the seam row, neighbouring band, worst row and local reversals. A lower average can hide a displaced crease.
- Couple both faces through shared stitches. Spread stretch and bending along both axes. Preserve shoulder anchors, wrist volume and free edges. Smooth the correction field. Recover lost slack over a broad area and recheck the original contact after recovery.
- Test triangles after skinning, including the binding. Clear vertices can span a limb. At a bent elbow keep adjacent faces on a coherent side of the bend. Guard against degenerate or flipping elbow planes near extension. Restore clearance without dragging the opening through the wrist.
- When layers compete, slide tangentially past the arm. Let compliant layers yield locally within their material limits. Transform corrections through each mesh's actual blended skin inverse. Restore from source every evaluation. Recheck body, gloves, skirt, straps, loose ornaments and self-contact separately. Report new contacts and silhouette changes.

## Preserve material paths

- Fix targets before solving. Measure whole rest-pattern area per sleeve, upper and lower strips, the shared hem, each loaded rim and internal cross sections. A crossed pose can inflate area. A free-panel sum misses the crown. Preserving the sum can still distort motifs or collapse a strip.
- For a deep bend, fan ordered sections around the elbow. Keep the inner radius positive, let outer folds spread and reserve space for the returning wrist. Check the shoulder against the hand. A straight-arm sweep can fail where the arm doubles back.
- Fit coupled dimensions together. When independent row corrections reverse triangles, distribute corrections over nearby stitches in space with a smooth field. Preserve seam pairs and keep opposing layers distinct. Recheck clearance after restoring area, especially near waist trim. Reject gains from shrinking cloth.
- Refit intermediate cloth poses if key-only constraints produce crossings during interpolation. Keep the clip clock fixed. Test quarter and half steps between the new keys through wrap with player corrections active.
- Check nonadjacent triangle pairs within and across sewn faces. Exclude shared topology, including duplicate stitch IDs, without merging unrelated close vertices. Report affected poses and pair counts separately. Locate hits by side, face and material station. Name missing coplanar, lining, tape, thickness and continuous-time coverage.
- Report interpolation residual, variation already in the keys and rendered lengths separately. Include worst locations and failures. Follow [room review](../character-room-review/SKILL.md#fitting-regressions) for remount and playback. Separate sampled evidence, visual review, export and adoption.
