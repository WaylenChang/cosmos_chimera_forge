# Amemori clothing collision and live simulation

This plan describes the [317 baseline](cut317.md). Resolve [current rooms](../../../MEMORY.md) first. Check [328–428 outcomes](live-cloth.md) before repeating a proposal, especially GPU reconstruction, fewer substeps, sampled contacts and sleeve steering.

## What to preserve

The red support skirt can expand sideways. Outer pleats should open, fold and slide while preserving the cut width. Flexible piping and straps can bend. Rigid assemblies should translate and rotate together without scaling. Keep the original waist attachment, garment length, thickness, reach and swing. Use the same physical rules across clips.

315 already combines moving pins, gravity, inertia, drag, iterative distance constraints, local support fields and selected skin triangle tests. In 315 each 30 Hz tick advances four 1/120 s substeps. [415](perf415.md#implementation-and-concessions) changed that contract for its descendants. Six constraint passes per substep are only part of the cost. Surface reconstruction, lining, trim and accessory corrections also run. Check the final skinned geometry after both accessory draw paths. An orientation check alone cannot detect two separate sheets crossing.

## Historical focused comparison

- Trace the red support before the final ring retry. Start with pet_s 39–41, getup 12–14 and 18–20, defeated 11–13 and 22–24. Keep dodge_miss as the clean control. Narrow the selection to affected mechanisms.
- Test moving thigh support and swept contact while retaining original pins, lateral give, outer dimensions and swing. Separate existing intersections from new ones. Follow [focused regression](../../../.agents/skills/gravity-drape-review/SKILL.md#focused-regression).
- Preserve [315 hardware and pennant findings](cut313.md) and [316 compression tradeoffs](cut316.md). Revisit them only for relevant changes.

## Proposed engineering order

| Priority | Experiment | Decision criterion |
| --- | --- | --- |
| P0 | Profile integration, collision search, surface reconstruction, accessory updates and rendering separately. Reuse a common body collision query with simple limb supports and targeted skinned triangles. | Compare against the same pose history and record missed contacts, new contacts and time per stage. |
| P0 | Test a coarse simulation mesh driving the detailed garment through material coordinates. Retain final surface checks around elbows, waist, openings and trim. | Preserve the visible folds, collisions, gauge, seams and complete fixed-step history. At 1× sustain 30 rendered frames and 30 current physics ticks per second with no growing debt. Verify visual and numerical parity separately. |
| P1 | Add selective self-contact and layer interaction. Start with adjacent pleats and opposing sleeve walls. Exclude sewn neighbours from repulsion. Test point-face and edge-edge contact, friction and sliding. | Verify separation through compression, reversal and release without locking folds or inflating the garment. Prefer one-way support where the inner layer should stay stable. Test two-way response where both pieces should yield. |
| P1 | Use swept collision tests on fast relative motion, especially kicks, rapid arm swings and turns. | Check between-step crossings against a finer offline reference. Separate loop discontinuities and teleports from actual motion. |
| P1 | Define reusable garment data for material, panel connectivity, pins, seams, fold direction, support layers, collision pairs and accessory type. | A second garment can use the shared solver without action-name branches. Test open wraps, split panels and petticoat support on appropriate assets before claiming coverage. |
| P2 | Evaluate joint-driven corrective shapes for persistent local fit errors and distance-based simulation detail where justified by profiling. | Preserve unrestricted motion and continuity through transitions, camera changes and remounts. Keep full-detail acceptance independent. |

For art preparation, blend anchored and free regions according to construction. Treat any weight ratios as garment-specific. Hide only permanently covered skin for presentation after verifying all openings and outfits. Retain the complete body for collision and inspection. Never count masking as a collision fix.

## Review and references

Use the existing room controls and default outfit. Compare matched actions through starts, reversals, settling and wrap. Restore all isolated pieces. Report measured, visually reviewed, failed, deferred and untested actions separately. 315 recorded 159 actions and 5,935 poses. Later focused results do not inherit that coverage or establish live performance.

- [Unity Cloth](https://docs.unity3d.com/6000.0/Documentation/Manual/class-Cloth.html) covers explicit collider selection, one-way interaction and selective self-collision.
- [Unreal Chaos Cloth](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/ChaosClothAssetDataflowNodes/FChaosClothAsset-_28) exposes self-contact layers, exclusions and friction.
- [Houdini Vellum](https://www.sidefx.com/docs/houdini/vellum/vellumtips) describes thickness, post-collision passes and asymmetric layer response. Use it as a design reference for layering, without assuming the same runtime cost.
