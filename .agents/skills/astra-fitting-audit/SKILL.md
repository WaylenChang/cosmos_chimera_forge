---
name: astra-fitting-audit
description: Diagnose Astra fitting copies for Roen, Yeh and Amemori. Check garment construction, separating trim, sleeve volume, harness fit, material response, skin coverage, knees, grip and outfit parity.
---

# Astra fitting audit

## Resolve the control

Read [MEMORY.md](../../../MEMORY.md) for pose-specific controls. Verify the selected Release separately. Record served role, revision, model and script hashes, LOD, clip, clock, camera, outfit, visible meshes and prop. See [Review33](../../../docs/pipeline/characters/astra33.md#fresh-replay) and [Review25](../../../docs/pipeline/characters/astra25.md#resume) for earlier inputs.

For clothing work preserve the skeleton, inverse binds, timing, playback corrections, shared skin, grip and knee behavior. Run the [fixed-layout garment guard](../../../docs/pipeline/characters/astra25.md#verify-an-apparel-edit) where compatible. Check the changed byte ranges and JSON, including accessory ownership, accessor bounds and shared attributes. Re-bake through the same viewer. Compare joint matrices, drape values and rendered landmarks. Never improve collision counts by restricting motion.

## Clothing review order

1. Trace each attachment from the fixed seam through its load path to the free end. Check both styles against their own rest dimensions. For sparse hardware, use point-to-triangle distance and follow the same barycentric station. Track drift separately from separation. A positive projected gap proves separation along that axis. Overlapping projections cannot prove contact.
2. Review [material-specific motion](../blender-game-motion-extended/SKILL.md#soft-attachments) during lift, running, reversal, abrupt hold and settling. Retain the motion the user approved when repairing construction.
3. Compare metal, leather, cloth and silk under a shared light from several angles. Check actual shader assignments and moving highlights. Record source material properties separately from preview shading.
4. Match pose, lens and outfit to the approved front, oblique, profile and rear sheets. Inspect insignia, collar outline and sleeve motifs. Label inferred hidden detail and unreferenced alternate colors.

## Distinguish skeleton, skin and equipment

- Start with props off. Compare uncovered, partial and dressed views at identical clocks, morphs and angles. Remove the pack and inspect the back, side, waist, seat, cuffs and shoe soles. Repeat with equipment. A similar silhouette can conceal a moving gap.
- If both views fail, check joint lengths and actual weighted surfaces before moving garments. For necks measure chin and shoulder surfaces. For hands track the fingertips in palm space. Test both sides on each role independently. See [deformation tracing](../../../docs/pipeline/characters/astra40b-lessons.md).
- If only clothing fails, compare bind cross-sections with the body at the same heights. Correct center, circumference, length and clearance before tuning weights. Anchor belt and pockets near the pelvis. Blend each leg into its own thigh. Preserve the intended overlap or exposed waist through bending. Move cuffs, lining, bands and trim with the owner. Use projected mesh bounds to identify floating pieces, then verify names, side, material, slot, style and dominant joints.
- If the defect changes after restore, trace omitted style keys, default-off pieces, joined outfits, cached masks and stale mounts. A missing style must follow the renderer's default. Preserve immutable original indices, clone per view and share the active range with temporary grip geometry. Never seed a new mask from an already compacted index. Check full index order after removal.

## Visible surfaces

- Reproduce the user's camera and layer first. Inspect the uncovered surface, clothing alone and the dressed result at the same clock. Look up through open hems from front and rear in both styles and during a stride. Trace hidden faces, culling, missing geometry and displaced weights separately.
- Compare immutable source indices against the actual drawn range. If an opaque lining replaces hidden triangles, derive both sets from one predicate. Check ordered face identity, disjointness, bind transforms and the animated boundary. Check material opacity and visible gaps. Remove the lining in body mode and when the garment is off. Preserve unrelated coverage and grip buffers.
- Use [hair and insignia](../blender-anime-character/references/targeted-repairs.md#hair-and-insignia) for fidelity and [soft attachments](../blender-game-motion-extended/SKILL.md#soft-attachments) for dynamics. Compare visible geometry after remount. A matching count, clean guide or unchanged skeleton cannot establish appearance.
- Inspect cap fans on every overlapping layer. Identify the distal end in bind coordinates and preserve bevels, return loops, seams and the opposite end. Restore underlying skin only through the passage. Check both the opening and exterior for gaps or exposed joints. Recheck culling and draw ranges after remount. Triangle numbers and mask thresholds belong to one topology.
- For a [neckline or cropped hem](../../../docs/pipeline/characters/fit62.md), check for a second wall behind the cap. Join the retained lip to the owner's flared ring with identical boundary positions and skin weights. Test posed vertex pairs, then look for skin breaking through outside the seam. A zero gap can coexist with clipping.
- For an [open front](../../../docs/pipeline/characters/fit63.md), cut the actual shell below the closure and remove the spanning hem cap. Split trim at the same edges. Share deformed attributes, retain complete support for contact and normals, and draw each face once. Restore skin through the aperture when the inner layer is absent. Check both colors, separate layers and the dressed front at rest and in motion.
- Fit straps and hardware against the posed shirt or jacket from rear stitches to waist. Exclude Roen's hood and Yeh's sailor collar from strap support. Drape the cover over the loaded strap. Preserve shell and lining thickness and common boundaries. Restore the unloaded surface from base data each frame to avoid drift. Remove straps with the pack. Raise and lower both arms, remove and remount.
- Bridge fine wrinkles with [bending resistance](../../../docs/pipeline/characters/strap59.md) along and across the band. For [local compression](../../../docs/pipeline/characters/strap60.md) sample the posed inner face, taper pressure at edges and map the offset back through each vertex's invertible blended transform. Reset positions and normals before every solve. Compare smoothness, clearance and crossings separately per role and action. Recheck skin and attached trim under pressure.
- Test intersections and clearance independently. Sample several cross-sections per side. Compare distance to the hood or collar alone and to all supporting layers. A strap can clear the collar while floating, or touch the jacket away from the hood. Inspect profile and high oblique views before locally adjusting the arc.
- Keep flat stripes on the owner's deforming triangles in both render modes. Inspect waist, bent leg, inner seam and open hem. Hiding the old strips proves nothing about the replacement. Retain real thickness for raised hardware.

## Free sleeves

- Establish what the user accepted. Keep the opening outline separate from the panel shape. Compare the isolated binding, complete sleeve along the same axis and unclipped dressed rear, oblique and side views. Label hidden layers and clipping planes. Check both arms and cuts.
- Carry the opening curves through the free panel in material coordinates. Fade them into the fitted upper sleeve. Preserve the arm band and motif alignment. Guide the free seam under gravity with bending slack. Check the elbow transition for overstretched strips and the hip for clearance.
- Measure rear reach from the wrist and signed projection of all free vertices onto the outward forearm axis. Positive projection can expose a spike despite a perfect edge. Compare the new rim to the accepted one at matching stations. Check the full silhouette as well as the numbers.
- Build the binding from the moving panel triangles. Join matching shell and lining boundaries while keeping the mouth hollow. Anchor prints to the same exterior triangles with barycentric weights. Clear consumed morph influences on baked overlays to prevent double deformation.
- Measure both joins, opening plane, aperture, rim arc and signed terminal tangent on the rendered lip. An intact arc can enclose a collapsed opening. A chord across a tapered binding measures taper. Map refined indices back to the owning rail and face before assigning a row.
- Compare whole rest-pattern area with upper and lower strips separately. Inspect strain, folds and motifs after recovery. Recheck shell, lining, hand, waist hardware and pack independently.
- If the sleeve reads as two pieces, inspect [continuity and contact](../gravity-drape-review/SKILL.md#continuity-and-contact). Distinguish a gap from a crease, a trim discontinuity or two faces crossing the same limb.

## Covers and equipment

- Inspect a collar without the pack from high oblique, rear and side views. Follow both neckline and outer edge across the shoulder. Carry trim on the same surface. Recheck the blouse at the nape, then restore equipment and inspect the strap path.
- For a hood, measure cross-sections through the shell, lining, binding and stitch. Keep the turns narrow and offset layers along the local surface normal. Fit hanging headphones to the upper chest. Check hair, hood and headphones pairwise after skinning, then inspect the shirt, harness and exposed headband. Thin edges can still intersect hardware.
- Use the [recorded failures](../../../docs/pipeline/characters/astra33.md#design-corrections) to choose regressions. Retain sampled failures separately from visual decisions.

## Knee volume

Use the same bind-space vertices within 3 mm above and below each knee for this rig. Compare principal spans, joint lengths, silhouette and orientation through extension, deep bends and wrap. A moving camera or a single projection can conceal compression. Trace weighted joints before using named helpers.

For two normalized rigid influences the transverse linear-blend scale is `sqrt(1 - 4ab sin²(theta/2))`. Use relative skin rotations in a common frame. Restore a bounded transverse radius in the half-angle frame. Taper along the leg, distribute posterior compression longitudinally and map the displacement back through the blend. Recompute from immutable rest data each frame. Keep the original pose, coverage, morphs and hand stream. Check the zero-angle and near-singular cases.

Compare front and back face orientation, local strain, folds and actual post-skin vertices. Reject a wider knee that simply folds behind the joint. Report span, intersection risk and appearance separately. See [measurements and controls](../../../docs/pipeline/characters/astra25.md#regressions-to-reproduce).

## Verify changes

Resolve the requested pose in [MEMORY.md](../../../MEMORY.md). Use [gravity review](../gravity-drape-review/SKILL.md) for free panels. Keep [44](../../../docs/pipeline/characters/tailor44.md#replay) as a rejected rear control. Include triangles when any vertex enters the wrist region. Widen the forearm region separately. Record which meshes were tested before spatial filtering.

- Compare both styles and hidden skin on the same pose ledger. Record new and cleared crossings, worst stretch, moving trim and missing probes. Shortlists select trials. Repeat the full scan before claiming improvement. Keep the [historical scanner](../../../docs/pipeline/characters/static-fitting.md#dressed-clip-replay) on compatible copies.
- Run [paired and continuous replay](../character-room-review/SKILL.md#fitting-regressions) and [contact checks](../blender-game-motion-extended/SKILL.md#release-and-contact). Check actual visuals and unresolved cases per role. Keep visual acceptance, release selection and production adoption separate.
