---
name: astra-fitting-audit
description: Audit Astra outfit fit for Roen, Yeh and Amemori. Use for high or floating collars, neck pull, plackets, hems, trim, sleeves, pack straps, garment collisions, skin coverage, knees, grip and style parity.
---

# Astra fitting audit

## Resolve the control

Read [MEMORY.md](../../../MEMORY.md) for pose-specific controls. Verify the selected Release separately. Record served role, revision, model and script hashes, LOD, clip, clock, camera, outfit, visible meshes and prop. See [Review33](../../../docs/pipeline/characters/astra33.md#fresh-replay) and [Review25](../../../docs/pipeline/characters/astra25.md#resume) for earlier inputs.

For clothing work preserve the skeleton, inverse binds, timing, playback corrections, shared skin, grip and knee behavior. Run the [fixed-layout garment guard](../../../docs/pipeline/characters/astra25.md#verify-an-apparel-edit) where compatible. Check the changed byte ranges and JSON, including accessory ownership, accessor bounds and shared attributes. Re-bake through the same viewer. Compare joint matrices, drape values and rendered landmarks. Never improve collision counts by restricting motion.

For body-only revisions use [body self-contact](../blender-game-motion-extended/SKILL.md#body-self-contact). Preserve the original coverage indices and restore the [default outfit](../character-room-review/SKILL.md#restore-the-default-outfit) after inspection. A dressed screenshot cannot establish hidden skin clearance.

## Clothing review order

1. Trace each attachment from the fixed seam through its load path to the free end. Check both styles against their own rest dimensions. For sparse hardware, use point-to-triangle distance and follow the same barycentric station. Track drift separately from separation. A positive projected gap proves separation along that axis. Overlapping projections cannot prove contact.
2. Review [material-specific motion](../blender-game-motion-extended/SKILL.md#soft-attachments) during lift, running, reversal, abrupt hold and settling. Retain the motion the user approved when repairing construction.
3. Compare metal, leather, cloth and silk under a shared light from several angles. Check actual shader assignments and moving highlights. Record source material properties separately from preview shading.
4. Match pose, lens and outfit to the approved front, oblique, profile and rear sheets. Inspect insignia, collar outline and sleeve motifs. Label inferred hidden detail and unreferenced alternate colors.

## Layered revisions

### Collar and front edges

Start with the [role controls](../../../docs/pipeline/characters/collar-handoff.md). Match pose, lens, scale and landmarks across front, oblique, both profiles, rear and overhead views. Infer hidden paths from other views, seams and layer order. Label inferences. Unload the pack and hide hair, ornaments and headphones only during drawing.

- Inner layer alone, then dressed. Locate the collar at the throat, shoulders and nape. Compare front, side and rear hem heights against the navel, waist and hips. Check how much shows through the opening and below the outer layer. Inspect the actual edge behind masks.
- Outer layer without straps. Follow both collar roots, tips, lapels and front edges down to the hem. Inspect edge lift, curling, gaps from the supporting cloth and penetration independently of silhouette and closure position. Preserve designed rolls, Yeh's opening below the knot and Amemori's asymmetric overlap.
- Resolve lift and alignment before loading. Inspect the nape and low obliques along both edges. A joined seam can still float. Check folds for lining, skin and insignia breaking through.
- Separate excess height at rest from head-driven pull. Measure Head and Neck influence by piece and height, including binding and lining. For a chest-supported wrap transfer unwanted influence to UpperChest, preserve arm weights and check normalization. Shape the rim independently of shoulder volume. Build returns after fitting both owners. Test turns, flexion and recovery with hair restored.
- Remount at identical times. Inspect webbing with only the bag hidden, then restore the complete outfit.

Report by role, style, layer and pack state. Record the worst view, frame, location, regressions and untested surfaces.

### Piece ownership and construction

- Give editable pieces stable owners. Keep shell, facing, lining, trim and fasteners together unless independently adjusted. Test removal in both directions. A hat slot may own hair ornaments. Include the watchband with its case and inspect opposite-side ornaments after removing a device.
- For a full review compare each piece alone, progressively worn over complete skin, and dressed with normal masks. Use calibrated front, rear, both profiles, four obliques, top and underside. Record per-piece recentering. Preserve a fixed full-body camera for scale. Inspect every view, including obscured edges after removing outer layers. Record target IDs and visible covers before and after hiding each group. An apron switch may also hide its slip. Verify the subject remains visible, then restore layers in reverse order and compare remounts. Hiding a cover keeps the existing drape.
- Sample each limb independently at several heights. Fit ring centers and directional radii, then move attached trim. Remove only verified passage caps. Preserve returns, inner walls, winding, skin weights and morph correspondence. Check boots over socks from inside and below. Keep the sole continuous between lugs and retest ground contact.
- Fit both crossover facings from the common nape seam to the actual jacket. Preserve material coordinates. Blend only intended influences continuously across both strips. A hard cutoff can kink one side during turns.
- When pressure puts two hems on one surface, test extra outer clearance against inward displacement. Check both hems, sleeve contact and hidden legs after each trial. Report viewer corrections separately from exported geometry. See [Amemori evidence](../../../docs/pipeline/characters/rain71.md).

- Trace each collar facing and braid separately against skin, lining, jacket, sash and the opposite return. Separate a verified shared nape seam from crossings. Test deep pickup, turns and sneaking. Recheck lining contact before transferring a facing weight blend.
- For [layered skirts](../gravity-drape-review/SKILL.md#layered-skirts), check the unloaded profile before thigh lift. Recheck sleeve pressure, trim and wrap neighbours after refitting. [Garment diagnostics](../../../docs/pipeline/characters/rain73.md#results-and-next-checks) separate new failures from total pairs.

## Distinguish skeleton, skin and equipment

- Start with props off. Compare uncovered, partial and dressed views at identical clocks, morphs and angles. Remove the pack and inspect the back, side, waist, seat, cuffs and shoe soles. Repeat with equipment. A similar silhouette can conceal a moving gap.
- If both views fail, check joint lengths and actual weighted surfaces before moving garments. For necks measure chin and shoulder surfaces. For hands track the fingertips in palm space. Test both sides on each role independently. See [deformation tracing](../../../docs/pipeline/characters/astra40b-lessons.md).
- If only clothing fails, compare bind cross-sections with the body at the same heights. Correct center, circumference, length and clearance before tuning weights. Anchor belt and pockets near the pelvis. Blend each leg into its own thigh. Preserve the intended overlap or exposed waist through bending. Move cuffs, lining, bands and trim with the owner. Use projected mesh bounds to identify floating pieces, then verify names, side, material, slot, style and dominant joints.
- If the defect changes after restore, trace omitted style keys, default-off pieces, joined outfits, cached masks and stale mounts. A missing style must follow the renderer's default. Preserve immutable original indices, clone per view and share the active range with temporary grip geometry. Never seed a new mask from an already compacted index. Check full index order after removal.

## Complete skin

Pin the original triangle sequence in body mode before fitting. The player can compact the index prefix in place and leave a stale tail. Increasing the draw range or reading the whole allocation can duplicate faces and omit covered skin.

1. Decode the trusted GLB body primitive in original vertex order. Hash its indices as little-endian unsigned 32-bit values. For the indexed room mesh, load [pin_body_index.js](../../../tools/acg-character/pin_body_index.js) into the diagnostic probe. Call `const ref = await pinBodyIndex(mesh, sha256)` in body mode before starting the replay.
2. Build the sampler with `ref.copyFor(mesh)` after dressing. Read current fitted positions, morphs and bone transforms through those indices. For each measured pose record `ref.verify(inputIndices)` on the actual input before remapping or chunking. Check ordered face coverage after splitting. Repin on mesh or binding changes. For transformed topology verify an explicit face and corner map instead.
3. Keep the visible draw intact. Use a separate diagnostic geometry for an unmasked render. Inspect buried surfaces and exposed contact separately. Without this proof, limit claims to the recorded surfaces and flag missing coverage. See [the C149 correction](../../../docs/pipeline/characters/amemori-portrait-abc.md#skin-coverage-correction).

## Visible surfaces

- Reproduce the user's camera and layer first. Inspect the uncovered surface, clothing alone and the dressed result at the same clock. Look up through open hems from front and rear in both styles and during a stride. Trace hidden faces, culling, missing geometry and displaced weights separately.
- Compare immutable source indices against the actual drawn range. If an opaque lining replaces hidden triangles, derive both sets from one predicate. Check ordered face identity, disjointness, bind transforms and the animated boundary. Check material opacity and visible gaps. Remove the lining in body mode and when the garment is off. Preserve unrelated coverage and grip buffers.
- Use [hair and insignia](../blender-anime-character/references/targeted-repairs.md#hair-and-insignia) for fidelity and [soft attachments](../blender-game-motion-extended/SKILL.md#soft-attachments) for dynamics. Compare visible geometry after remount. A matching count, clean guide or unchanged skeleton cannot establish appearance.
- Inspect cap fans on every overlapping layer. Identify the distal end in bind coordinates and preserve bevels, return loops, seams and the opposite end. Restore underlying skin only through the passage. Check both the opening and exterior for gaps or exposed joints. Recheck culling and draw ranges after remount. Triangle numbers and mask thresholds belong to one topology.
- For a [neckline or cropped hem](../../../docs/pipeline/characters/fit62.md), check for a second wall behind the cap. Join the retained lip to the owner's flared ring with identical boundary positions and skin weights. Test posed vertex pairs, then look for skin breaking through outside the seam. A zero gap can coexist with clipping.
- For an [open front](../../../docs/pipeline/characters/fit63.md), cut the actual shell below the closure and remove the spanning hem cap. Split trim at the same edges. Share deformed attributes, retain complete support for contact and normals, and draw each face once. Restore skin through the aperture when the inner layer is absent. Check both colors, separate layers and the dressed front at rest and in motion.
- Keep flat stripes on the owner's deforming triangles in both render modes. Inspect waist, bent leg, inner seam and open hem. Hiding the old strips proves nothing about the replacement. Retain real thickness for raised hardware.

## Backpack webbing

Evaluate the current sleeve fit before the strap solve. A small load applied to ray origins can switch supports by centimetres. Apply tangential compliance on the fitted surface, carry the vertical component to hardware and limit residual travel in chest space. Check for delayed clearance after limiting velocity. See [Cloth 86](../../../docs/pipeline/characters/cloth86.md).

1. Identify the worn outfit and its player per role. Compare against that outfit without the new solver. Port only the verified harness region. Stop if it overlaps a newer garment edit. Check the localized label, actual outfit slots and served bytes after mounting. See the [Amemori replay](../../../docs/pipeline/characters/strap76.md).
2. Anchor both ends. Fit the band to posed clothing in chest space. Identify covers and supports from the references. Separate passing sleeves from load-bearing cloth. Resolve row counts per strap face and pad.
3. Sample both edges and the interior. Allow crosswise tilt and distributed bending along the material rails. Bridge fine folds with [bending resistance](../../../docs/pipeline/characters/strap59.md). For a missed ray inspect its range and layer before probing farther along the same line. Keep the nearest valid support. Check for jumps as hits appear and disappear.
4. Move only equipment. Solve both rails over the interval between rows. Change probe direction at the rib turn. Blend around raised sleeves by arm reach. Carry piping by seam station, pads with straps and buckles rigidly. The [pressure study](../../../docs/pipeline/characters/strap60.md) moves clothing and is unsuitable for fixed outfits.
5. Compare off/on/off/on at matched clocks. Require unchanged garment positions and bone matrices, then deterministic recovery and remount. Pair by slot, owner and side. Measure both edge gaps, section minima and triangle crossings separately. Inspect peaks and jumps through [continuous gait](../blender-game-motion-extended/SKILL.md#soft-attachments), bends and settling. Report new hits even when totals fall.

For [moving strap probes](../../../docs/pipeline/characters/roen1230.md), cull only outside the finite ray segment. Rebuild conservative candidates on the current fitted triangles. Preserve hit ordering and the narrow-phase solve. Compare both edge traces and every strap and pad buffer across palettes. Inspect pockets, zipper, lining and printed overlays separately. On [puffed sleeves](../../../docs/pipeline/characters/yeh1230.md) distinguish the artwork subset from its support. Recheck exposed skin and both sides of the forearm after any compression.

## Free sleeves

- Verify the [sleeve root](../gravity-drape-review/SKILL.md#sleeve-roots-and-turned-hems) against the actual moving shoulder cover. Check both sides at maximum flexion. Record the cover topology and stitch ownership before transferring a fit.

- Establish what the user accepted. Keep the opening outline separate from the panel shape. Compare the isolated binding, complete sleeve along the same axis and unclipped dressed rear, oblique and side views. Label hidden layers and clipping planes. Check both arms and cuts.
- Carry the opening curves through the free panel in material coordinates. Fade them into the fitted upper sleeve. Preserve the arm band and motif alignment. Guide the free seam under gravity with bending slack. Check the elbow transition for overstretched strips and the hip for clearance.
- Measure rear reach from the wrist and signed projection of all free vertices onto the outward forearm axis. Positive projection can expose a spike despite a perfect edge. Compare the new rim to the accepted one at matching stations. Check the full silhouette as well as the numbers.
- Build the binding from the moving panel triangles. Join matching shell and lining boundaries while keeping the mouth hollow. Anchor prints to the same exterior triangles with barycentric weights. Clear consumed morph influences on baked overlays to prevent double deformation.
- Measure both joins, opening plane, aperture, rim arc and signed terminal tangent on the rendered lip. An intact arc can enclose a collapsed opening. A chord across a tapered binding measures taper. Map refined indices back to the owning rail and face before assigning a row.
- Use [deep fold checks](../gravity-drape-review/SKILL.md#deep-folds) for area, strain and crossings. Inspect motifs and the lining turn beneath the generated binding after recovery. Recheck shell, lining, hand, waist hardware and pack independently.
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
