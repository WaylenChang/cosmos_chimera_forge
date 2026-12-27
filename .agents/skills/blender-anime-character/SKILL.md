---
name: blender-anime-character
description: Coordinate isolated character art, integrate sealed studies or build, repair and review Blender characters for GLB and Unity.
---

# Character workflow

## Handoff

Choose one path before inspecting assets.

- **Independent study** — Follow [isolation and sealing](../../../docs/pipeline/characters/static-fitting.md#independent-art). Stop here for static art. Give the artist only the task and approved design sheets.
- **Fitting prototype** — Use the [Astra audit](../astra-fitting-audit/SKILL.md) on sealed derivatives. Test each uncovered body before transferring techniques. Preserve design, scale and facial controls. Resolve the pose-specific control in [MEMORY.md](../../../MEMORY.md). Track the approved feature independently of the remaining silhouette and contacts.
- **Existing production asset** — [Resolve matching Drive inputs](../../../docs/pipeline/characters/motion-lessons.md#restore-the-right-inputs). Keep review inputs read-only. Use approved designs and specifications. Exclude key art and its derivatives.

## Surface artwork

For an apparently floating band, distinguish a separate draw from a ridge or fold in the painted support. For stripes, insignia or a broader decoration audit, trace the [support and artwork](references/targeted-repairs.md#surface-artwork) from source through export and runtime. Paint flat color on the support's own triangles. Preserve relief that changes the silhouette or moves independently. Confirm wardrobe switching and motion before reporting coverage.

<a id="&#25353;&#20219;&#21209;&#36984;&#35712;"></a>
## Select the workflow

Read only the references relevant to the change. Choose the implementation freely within the asset contracts.

- Existing appearance — [Production](references/character-production.md), [approved rendering](../../../docs/pipeline/characters/static-fitting.md#character-rendering), [legacy Style05 comparison](references/head-and-expressions.md), [remake](references/remake.md) or [local regression](references/character-fit.md).
- Body and wardrobe — [Fitting](references/body-motion-fitting.md), [weights](references/body-and-wardrobe.md), [material response](references/motion-and-clearance.md). Anatomy references live in Drive `pipeline/blender-anime-character/reference-library/README.md`.
- Local face, crown flow, headgear, sleeve insignia, cuffs or technique transfer — [Targeted repairs](references/targeted-repairs.md).
- Face and gesture controls — [Live2D correspondence and 3D layer ownership](../character-room-review/SKILL.md#expressions-and-social-layers). Verify the mounted meshes and authored gestures independently.
- Actions and interactions — [Motion workflow](../blender-game-motion-extended/SKILL.md). For integrated playback use [room review](../character-room-review/SKILL.md).

## Visual reference checks

For [hair and insignia](references/targeted-repairs.md#hair-and-insignia) compare the original sheets with matched front, oblique, profile, rear and overhead renders. Distinguish observed design from inferred hidden surfaces. Keep the character-specific silhouette, part, accent colors and accessories.

## Skin and wardrobe

Before fitting, trace the sheet from neckline to waist. Record which edges meet, where they separate, which layer shows through and where each stripe ends. Distinguish exposed skin from an underlayer. Recheck the same landmarks in the final camera. Use [garment openings and harnesses](../astra-fitting-audit/SKILL.md#visible-surfaces) for topology and support.

For [Astra outfit changes](../astra-fitting-audit/SKILL.md#distinguish-skeleton-skin-and-equipment), preserve the approved body and motion. Separate visibility, grip and garment deformation. Compare the same frame with the pack off, then on. For collapsing joints follow [knee volume](../astra-fitting-audit/SKILL.md#knee-volume). For displaced hems and trim verify bind cross-sections and the actual moving owner before editing weights.

Fit the uncovered proportions before moving a collar, headset or hood. Check surface landmarks separately from joint lengths and edge strain. Trace the visible mesh after clothing changes. See [fitting failures](../../../docs/pipeline/characters/astra40b-lessons.md#separate-geometry-from-animation).

- For seamless anatomy, reconstruct the join before triangulation. Reopen the export and check connectivity, winding, normals and morph extremes. Inspect the jaw, neck and shoulders in motion. A closed surface can still fold.
- For a multi-angle clothing review use the [ordered fitting checks](../astra-fitting-audit/SKILL.md#clothing-review-order). Match each worn style before transferring anchors. Preserve accepted motion while correcting volume or attachment.
- Assign one owner to each trim piece using source groups, material and bind position. Names alone can confuse skin with gloves or hair bows with shoe ties. Move fasteners and trim with their owner in both styles.
- Fit rigid hardware, draped panels and stretch fabric separately. For [openings, continuous collars, thin hoods and pack interfaces](../astra-fitting-audit/SKILL.md#visible-surfaces), inspect cross-sections, sewing paths, lining and trim before editing weights. Check hidden skin, dressed visibility and changes in both skin and layer intersections. Preserve material coordinates through each pose. Use [gravity review](../gravity-drape-review/SKILL.md) for loose sleeve motion.

## Motion acceptance

Use the [body policy](references/human-deformation.md#body-overlap) and [held-object rules](references/motion-source-coverage.md#held-objects-and-transitions) separately. Verify anatomy before rebaking clothing. Prioritize cloth dynamics and document minor harmless overlap.

## Delivery

Check the reopened export at [full speed](references/motion-preview.md) and apply the [review gate](references/quality-gate.md). Report failures and gaps per character. Publish only when authorized.
