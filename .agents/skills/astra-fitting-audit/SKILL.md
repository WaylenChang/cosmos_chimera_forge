---
name: astra-fitting-audit
description: Diagnose Astra fitting copies for Roen, Yeh and Amemori. Use for skin coverage, open hems, collars, hoods, headphones, pack straps, sleeve drape, hair, knees, grip and outfit parity.
---

# Astra fitting audit

## Resolve the control

Read [MEMORY.md](../../../MEMORY.md) and the [current handoff](../../../docs/pipeline/characters/astra33.md). Verify the selected Release and candidate separately. Record the served role, revision, GLB and script hashes, LOD, clip, clock, camera, outfit, visible meshes and prop. [Stage a fresh replay](../../../docs/pipeline/characters/astra33.md#fresh-replay) of the local candidate. For underlying garment inputs use [Review25](../../../docs/pipeline/characters/astra25.md#resume).

For clothing work preserve the skeleton, inverse binds, timing, playback corrections, shared skin, grip and knee behavior. Run the [fixed-layout garment guard](../../../docs/pipeline/characters/astra25.md#verify-an-apparel-edit) where compatible. Check the changed byte ranges and JSON, including accessory ownership, accessor bounds and shared attributes. Re-bake through the same viewer. Compare joint matrices, drape values and rendered landmarks. Never improve collision counts by restricting motion.

## Distinguish skeleton, skin and equipment

- Start with props off. Compare uncovered, partial and dressed views at identical clocks, morphs and angles. Remove the pack and inspect the back, side, waist, seat, cuffs and shoe soles. Repeat with equipment. A similar silhouette can conceal a moving gap.
- If both views fail, check joint lengths and actual weighted surfaces before moving garments. For necks measure chin and shoulder surfaces. For hands track the fingertips in palm space. Test both sides on each role independently. See [deformation tracing](../../../docs/pipeline/characters/astra40b-lessons.md).
- If only clothing fails, compare bind cross-sections with the body at the same heights. Correct center, circumference, length and clearance before tuning weights. Anchor belt and pockets near the pelvis. Blend each leg into its own thigh. Keep the waist overlap through bending. Move cuffs, lining, bands and trim with the owner. Use projected mesh bounds to identify floating pieces, then verify names, side, material, slot, style and dominant joints.
- If the defect changes after restore, trace omitted style keys, default-off pieces, joined outfits, cached masks and stale mounts. A missing style must follow the renderer's default. Preserve immutable original indices, clone per view and share the active range with temporary grip geometry. Never seed a new mask from an already compacted index. Check full index order after removal.

## Visible surfaces

- Reproduce the user's camera and layer first. Inspect the uncovered surface, clothing alone and the dressed result at the same clock. Look up through open hems from front and rear in both styles and during a stride. Trace hidden faces, culling, missing geometry and displaced weights separately.
- Compare immutable source indices against the actual drawn range. If an opaque lining replaces hidden triangles, derive both sets from one predicate. Check ordered face identity, disjointness, bind transforms and the animated boundary. Check material opacity and visible gaps. Remove the lining in body mode and when the garment is off. Preserve unrelated coverage and grip buffers.
- Use [hair and insignia](../blender-anime-character/references/targeted-repairs.md#hair-and-insignia) for fidelity and [soft attachments](../blender-game-motion-extended/SKILL.md#soft-attachments) for dynamics. Compare visible geometry after remount. A matching count, clean guide or unchanged skeleton cannot establish appearance.
- Inspect cap fans on every overlapping layer. Identify the distal end in bind coordinates and preserve bevels, return loops, seams and the opposite end. Restore underlying skin only through the passage. Check both the opening and exterior for gaps or exposed joints. Recheck culling and draw ranges after remount. Triangle numbers and mask thresholds belong to one topology.
- Trace a floating strap from its fixed rear stitches over the shoulder to the chest and waist. Fit piping, pads, keepers and buckles together. Blend with the supporting torso and inspect raised arms. Separate load-bearing straps from free tails.
- Inspect a collar without the pack from high oblique, rear and side views. Follow both neckline and outer edge across the shoulder. Carry trim on the same surface. Recheck the blouse at the nape, then restore equipment and inspect the strap path.
- For a hood, measure cross-sections through the shell, lining, binding and stitch. Keep the turns narrow and offset layers along the local surface normal. Fit hanging headphones to the upper chest. Check hair, hood and headphones pairwise after skinning, then inspect the shirt, harness and exposed headband. Thin edges can still intersect hardware.
- Use the [recorded failures](../../../docs/pipeline/characters/astra33.md#design-corrections) to choose regressions. Retain sampled failures separately from visual decisions.

## Knee volume

Use the same bind-space vertices within 3 mm above and below each knee for this rig. Compare principal spans, joint lengths, silhouette and orientation through extension, deep bends and wrap. A moving camera or a single projection can conceal compression. Trace weighted joints before using named helpers.

For two normalized rigid influences the transverse linear-blend scale is `sqrt(1 - 4ab sin²(theta/2))`. Use relative skin rotations in a common frame. Restore a bounded transverse radius in the half-angle frame. Taper along the leg, distribute posterior compression longitudinally and map the displacement back through the blend. Recompute from immutable rest data each frame. Keep the original pose, coverage, morphs and hand stream. Check the zero-angle and near-singular cases.

Compare front and back face orientation, local strain, folds and actual post-skin vertices. Reject a wider knee that simply folds behind the joint. Report span, intersection risk and appearance separately. See [measurements and controls](../../../docs/pipeline/characters/astra25.md#regressions-to-reproduce).

## Verify changes

- Compare both styles and hidden skin on the same pose ledger. Record new and cleared crossings, worst stretch, moving trim and missing probes. Shortlists select trials. Repeat the full scan before claiming improvement. Keep the [historical scanner](../../../docs/pipeline/characters/static-fitting.md#dressed-clip-replay) on compatible copies.
- Run [paired and continuous replay](../character-room-review/SKILL.md#fitting-regressions) and [contact checks](../blender-game-motion-extended/SKILL.md#release-and-contact). Check actual visuals and unresolved cases per role. Keep visual acceptance, release selection and production adoption separate.
