# Targeted repairs

## Transfer decisions

A character can be a reference for one feature and a failure case for another. Declare the mechanism and its prerequisites. Keep each experiment in one role folder. Compare the recipient before and after under matched uncovered and dressed tests. Promote only a demonstrable improvement without regressions in identity, contact, natural motion, load or continuity. Do not force reciprocal contributions. Amemori's joint sections deserve study. Roen's low crossing count and few bones do not justify exporting his constraints. Yeh's rolled sleeves offer little evidence about free silk cuffs.

## Face

1. Isolate neutral geometry, normals, shading and expression deltas under clay, grazing light and Style 05. Compare front, oblique and profile. Keep the original character's planes and silhouette. Use the reference for surface quality only.
2. Define the authorized patch in local space. Lock nose, eyes, lids, lips, mouth corners and their borders. Add chin only when requested. Freeze the vertex mapping, all protected attributes, separate primitives and expression deltas. Never reuse another topology's coordinates or mask.
3. Taper displacement at boundaries. Try damped local quadratic fits before broader smoothing. Measure positions and normal error separately. If reduction is requested, collapse only eligible edges, preserve seams and protected indices through explicit remapping, and disclose topology changes outside the sculpt. Vertex count does not measure smoothness. Retained binary buffers can leave file size unchanged.
4. Reopen both GLBs. Compare protected attributes bitwise, check adjacency and triangle orientation in neutral, every individual expression, speech, blinking and mixtures. Inspect lip corners and jaw silhouette. Record median and P90 residuals, sample counts and maximum movement. Compare neighboring radii independent of the fitting radius. Reject lower median error with worse local peaks or expressive folds. A curved chin and flat cheek need separate baselines.

## Hair and insignia

1. Trace the part, fringe gaps, cheek clearance, crown height, nape, tie, accent colors and accessory side on the approved sheets. Establish the large silhouette before subdividing. Keep the scalp narrow enough to avoid a visible dome or straight cutoff.
2. Separate scalp, fringe, left and right sides, back, knot, flyaways and ornaments. Give each lock independent mesh data, stable identity and layer. Store its root, path, width profile, thickness, taper and fork. Use vertex colors or textures for glints and gradients. Keep the rig fixed.
3. Stagger roots along a part. Seat the first cross-section against the fitted scalp. Sweep broad faces tangent to the skull, tracking frame continuity around bends. Avoid shared origins, mirrored path templates and equal angular steps. Leave fringe gaps, vary depth order and clear cheeks and eyes.
4. Build a compact folded core with overlapping wraps. Feed temple and nape sections into the tie at different heights. Check for daylight, pinched transitions and excessive rear projection in both profiles. Hide the wrapping layer to inspect support. Preserve crown volume. Vary exposed ends and split selected tips before they taper. Tuck only returning ends.
5. Reopen the export. Check independent visibility, normals, closed lock edges, root-cap contact and face intersections separately. A midshaft hit cannot prove attachment. Inspect small forks at display size and check the frame edges. Test headgear off, on and off again, including bow, pin and tuck restoration. Report untested motion separately.
- Map the correct side, motif, orientation and border to the actual sleeve triangles. Follow their weights, mask the reverse projection and check raised arms. Separate arm patches from similarly named pack, glove and shoe decorations. Check both styles after a fresh mount. See the [role examples](../../../../docs/pipeline/characters/astra28.md#reference-decisions).

## Surface artwork

1. Resolve the actual mounted model and player. Inventory by slot, side, layer and style, including hidden alternates. Match generator calls, material IDs, node names and draw ranges. A name can refer to a discarded overlay, a physical binding or a paint region. A screenshot alone cannot establish the cause.
   - If the band already shares the support, compare the seam and successive rows before and after final contact and pin restoration. Check the padded proxy against actual skin. A pin inside the proxy can raise a ridge next to a fixed seam. Measure real clearance separately from the chord across the ridge. Recheck both walls, close views, shading and deeply folded poses after smoothing. See [428](../../../../docs/pipeline/characters/cloth428.md).
   - For a flat facing on its own rails, measure separation and surface turn independently. Paint the intended interval on the shell, reverse and cap, follow the mounted palette and remove private offsets or refinement only for the retired draw. Check pressure readers and remount. See [427](../../../../docs/pipeline/characters/cloth427.md#findings).
2. For a full audit include hair glints, face accents, ribbons, sleeve and waist motifs, legwear, shoes, devices and pack graphics. Preserve articulated features, lock silhouettes, raised piping, folded edges, closures and hardware. Record uncertain classifications. Keep a focused request local.
3. Recover pattern coordinates before skinning. Prefer existing UVs or stable panel parameters. Use a separate chart for each intended face, mask unintended reverse projections and extend continuous bands to shared edges. Clamp nonrepeating textures and inspect seam filtering at gameplay scale. Keep physics vertex order and paired walls intact.
4. Resolve color by style and material index. Identical names can carry different colors. Use the glTF white default for missing base color, encode linear factors into sRGB artwork and avoid tinting twice. Flag low contrast and approximate redraws.
5. Trace runtime lookups before dropping overlays. Retire projection and collision passes specific to removed art. Reassign any support anchor to the surviving part and test secondary motion. Remap both wardrobe mesh indices, preserve node and joint IDs, and repack only referenced binary data. Compare indices, positions, normals, weights, morphs and clip inputs and outputs.
6. Reopen the matching room. Check seams and both faces at rest, during raised arms and settling. Switch styles, remove the pack and restore defaults. Verify actual maps and visible pieces. Separate sampled views, matched replay, performance and adoption. See [Amemori 326](../../../../docs/pipeline/characters/paint326.md) for the failed and corrected passes.

### Protect the moving surface

- Trace the selected node, primitive, palette binding and generated returns. A copied lapel name can belong to an untextured return. Split mirrored UVs for asymmetric folds. Use narrow charts for edge strips. Reserve padding at gameplay resolution and test triangle footprints across seams, hidden returns and the reverse.
- If one rear triangle steals the print, split just its UV corner. Compare ordered face corners, positions, weights, morphs, normals and posed seams, allowing intentional UV duplication. Check for double drawing or orphaned anchors when retiring raised flat art. Count remaining and retired contacts separately.
- Keep normals at roots, inner walls and folded returns anchored to their source. Bound local rotation and check winding and shading under motion. Inspect both palms, thumb openings, straps and the accessory side after remount.
- On Blender reimport, prefix material names with source indices. Verify bindings, actual packed image data and per-corner UVs. Only accept importer numeric suffixes after confirming the indexed source. Check the reopened editable scene separately from runtime-generated parts and actions.

## Garment contact

- Trace intersections back to the body triangle in bind space. A skirt hit may be a fingertip. A shoulder hit may come from a closed cap. Inspect the posed section before expanding a whole garment.
- For fingerless gloves follow hand normals and weights across the palm, thumb web and separate fingers. Taper ease between digits. Test wristbands and watch hardware in open, closed and loaded grips.
- Inspect the boot cavity, welt, lugs and sole from below. Recess the footbed while preserving the external profile. Carry the tongue, buckle, shaft and heel grip through the ankle crease. Check ground height and opposite-limb contact.
- Verify alternate meshes, winding, lining and morph correspondence after each cut. Use the [Amemori trials](../../../../docs/pipeline/characters/rain73.md#what-changed) for failure cases.

## Secondary motion

- Before rebuilding, inspect weights, actual animated channels, mesh visibility and vertex travel in head space. Probe idle, walk, run and a tool action. Rigid attachment and weak or intermittent animation need different repairs. Preserve strong authored motion. Add bounded damped response from head translation and angular velocity to weighted locks. For rigid tufts isolate free ends on per-view geometry, anchor roots and dispose clones. Do not mutate shared geometry. Compare the same pose with the additive layer on and off. Check pause, reverse seek, loops and headgear.
- For an approved opening with a poor drape, follow the [sleeve audit](../../astra-fitting-audit/SKILL.md#free-sleeves). Compare idle first when requested. Once motion work is in scope, repeat the same arm angle after lifting, dropping and settling. Separate attachment, elbow compression, twist and gravity. Preserve velocity history.
- A scene change may recreate every bone. Carry displacement, angular rate, prior correction and collision response through the displayed pose snapshot. Remove the inherited portion before adding a new correction. Restore the original before each evaluation. Reset on discontinuous seeks and teleports. Test first visible pose, repeated timestamps, crossfade, cancellation and another interruption before recovery. Orientation continuity alone cannot verify velocity.
- Test collision proxies against skinned cloth and body triangles. A leg proxy can push fabric back into the torso. Compare newly introduced frames, removed frames, affected triangles, acceleration and visible response independently for each LOD. Do not lock arms or flatten inertia to improve a proxy. Distinguish preview overlays, baked GLB, editable rig and engine behavior.
