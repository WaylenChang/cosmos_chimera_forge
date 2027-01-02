---
name: blender-anime-character
description: Plan anime character studies and Blender revisions from approved sheets. Review faces front first, diagnose cheek bands, ears and smile depth, check speech and verify per-role QA. Cover layered clothing, painted markings, modular hair, GLB and Unity.
---

# Character workflow

## Handoff

Choose one path before inspecting assets. For a multi-role production queue the coordinator uses [character studio batch](../character-studio-batch/SKILL.md) separately from each artist.

- **Independent study** — Follow [isolation and sealing](../../../docs/pipeline/characters/static-fitting.md#independent-art). Give the artist only the task and approved design sheets. After sealing, the coordinator uses the [sheet review](references/sheet-review.md) against those sheets. Stop there for static art.
- **Requested revision** — Resolve the requested feature per role in [MEMORY.md](../../../MEMORY.md). For latest work, check newer handoffs before using a Release. Separate the clothing source from a donor technique. Preserve its model, player corrections and controls outside the requested change. Verify its sources and rebuild unchanged in a fresh sibling before editing. Match the animated GLB and any generated player independently. Keep the reviewed version intact.
- **Fitting prototype** — Use the [Astra audit](../astra-fitting-audit/SKILL.md) on sealed derivatives. Test each uncovered body before transferring techniques. Preserve design, scale and facial controls. Resolve the pose-specific control in [MEMORY.md](../../../MEMORY.md). Track the approved feature independently of the remaining silhouette and contacts.
- **Existing production asset** — [Resolve matching Drive inputs](../../../docs/pipeline/characters/motion-lessons.md#restore-the-right-inputs). Keep review inputs read-only. Use approved designs and specifications. Exclude key art and its derivatives.

## Choose the next part

1. Separate planning, review and editing. A question about the next stage calls for a recommendation. A named target or repeat from a named base takes priority. Identify the source, visual references, motion baseline and Release independently. Record the parent and SHA-256 for each trial. A higher number, port or timestamp establishes no inheritance.
2. For an open next step, list completed subjects across branches and what the chosen model actually contains. Treat a bow and its loose tails as one ornament. Keep already reviewed components, unfinished refinements and known contact issues out of the untouched list. A sibling result is a separate option for integration. Do not silently import it.
3. Choose the largest visible, unreviewed clothing discrepancy supported by the sheets. Preserve completed areas. If none remains, report gaps and distinguish a revisit, integration and full-body review. For [Amemori](../../../docs/pipeline/characters/amemori-portrait-abc.md) consult the study index first.
4. Start with the uncovered body. [Expose the garment](../astra-fitting-audit/SKILL.md#piece-ownership-and-construction), verify the isolated target is still present, then compare worn, remounted and default views. For a whole-body request review every layer before selecting a change. Record the actual change and residuals against the parent.

## Controlled modeling trials

For a requested [A/B/C portrait study](references/sheet-review.md#controlled-modeling-trials), freeze one control, compare Blender Python, C++ and topology-first builds in order, then review reopened exports independently. Preserve revision scope, protected features and the published selection.

## Surface artwork

For an apparently floating band, distinguish a separate draw from a ridge or fold in the painted support. For stripes, insignia or a broader decoration audit, trace the [support and artwork](references/targeted-repairs.md#surface-artwork) from source through export and runtime. Paint flat color on the support's own triangles. Preserve relief that changes the silhouette or moves independently. Confirm wardrobe switching and motion before reporting coverage.

<a id="&#25353;&#20219;&#21209;&#36984;&#35712;"></a>
## Select the workflow

Read only the references relevant to the change. Choose the implementation freely within the asset contracts.

- Existing appearance — [Production](references/character-production.md), [approved rendering](../../../docs/pipeline/characters/static-fitting.md#character-rendering), [legacy Style05 comparison](references/head-and-expressions.md), [remake](references/remake.md) or [local regression](references/character-fit.md).
- Body and wardrobe — [Fitting](references/body-motion-fitting.md), [weights](references/body-and-wardrobe.md), [material response](references/motion-and-clearance.md). Anatomy references live in Drive `pipeline/blender-anime-character/reference-library/README.md`.
- Local face, crown flow, headgear, sleeve insignia, cuffs or technique transfer — [Targeted repairs](references/targeted-repairs.md).
- Face and gesture controls — [Live2D correspondence and 3D layer ownership](../character-room-review/SKILL.md#expressions-and-social-layers). Verify the mounted meshes and authored gestures independently.
- Actions and interactions — [Motion workflow](../blender-game-motion-extended/SKILL.md). For a remake [separate the performance, measured channels and references](references/motion-source-coverage.md#separate-source-roles). For armed moves check [family identity and shared branches](../equipped-motion-review/SKILL.md#long-weapons-and-casting). For integrated playback use [room review](../character-room-review/SKILL.md).

## Visual reference checks

Use the [supplemental chapter index](references/review-sources.json) to find current instructions by review item. Preserve the v8 rubric and its card hashes.

For staged work and face repairs, follow the [front-first review](references/face-review.md). Establish identity with the approved views, then inspect continuous turns, bare skin, expression mixtures and adjacent supports. A clean frontal overlay or a better local fit cannot clear a visible ridge. Keep a short record of the worst view and the reason to stop.

For scoped modeling and revisions use the [sheet review](references/sheet-review.md) to identify protected features and choose the construction change. Lock each view before comparing, isolate the first mismatch and recheck adjacent features in the full assembly. Use [mask measurements](references/sheet-review.md#optional-mask-measurements) only for registered views. Keep expression and motion checks tied to the same [reopened candidate](references/sheet-review.md#repair-and-handoff).

For [hair and insignia](references/targeted-repairs.md#hair-and-insignia), trace approved views first. Label inferred surfaces. Review silhouette, root flow and layer order before refining individual tips. Check both profiles and the exposed inner layer after every silhouette change. For [suspended trim](../blender-game-motion-extended/SKILL.md#suspended-trim), trace the moving attachment and verify the runtime solver on each outfit. Use [room review](../character-room-review/SKILL.md#matched-hair-views) for repeat captures.

## Skin and wardrobe

Trace the approved front from throat to waist before fitting. Mark the overlying edge, concealed end, exposed skin or insert, trim stops and landmarks above and below the harness. Confirm depth on the oblique sheet. A diagonal closure can look symmetric where the strap hides it. Check [layered revisions](../astra-fitting-audit/SKILL.md#layered-revisions) in the same front pose with and without equipment.

For [Astra outfit changes](../astra-fitting-audit/SKILL.md#distinguish-skeleton-skin-and-equipment), preserve the approved body and motion. Separate visibility, grip and garment deformation. Compare the same frame with the pack off, then on. For collapsing joints follow [knee volume](../astra-fitting-audit/SKILL.md#knee-volume). For displaced hems and trim verify bind cross-sections and the actual moving owner before editing weights.

Compare uncovered landmarks and garment edges separately. For [collars and plackets](../astra-fitting-audit/SKILL.md#layered-revisions), isolate rest shape, skinning and occlusion before moving the rig. Check the drawn surface after every change. See [fitting failures](../../../docs/pipeline/characters/astra40b-lessons.md#separate-geometry-from-animation).

- For seamless anatomy, reconstruct the join before triangulation. Reopen the export and check connectivity, winding, normals and morph extremes. Inspect the jaw, neck and shoulders in motion. A closed surface can still fold.
- For a multi-angle clothing review use the [ordered fitting checks](../astra-fitting-audit/SKILL.md#clothing-review-order). Match each worn style before transferring anchors. Preserve accepted motion while correcting volume or attachment.
- Assign one owner to each trim piece using source groups, material and bind position. Names alone can confuse skin with gloves or hair bows with shoe ties. Move fasteners and trim with their owner in both styles.
- Fit rigid hardware, draped panels and stretch fabric separately. For [openings, continuous collars, thin hoods and pack interfaces](../astra-fitting-audit/SKILL.md#visible-surfaces), inspect cross-sections, sewing paths, lining and trim before editing weights. Check hidden skin, dressed visibility and changes in both skin and layer intersections. Preserve material coordinates through each pose. Use [cut response](../gravity-drape-review/SKILL.md#cut-response) for attachments, [deep flexion](../gravity-drape-review/SKILL.md#deep-flexion-and-thigh-contact) for thigh support and [gravity review](../gravity-drape-review/SKILL.md) for loose sleeves.

After changing topology, remap every morph stream for each wardrobe variant. Check attribute counts, seam correspondence and animation sampler bytes. A static Blender reopen cannot validate the animated GLB or room overlays. See [garment repairs](references/targeted-repairs.md#garment-contact).

## Motion acceptance

For loose items and fabric use [moving supports](../blender-game-motion-extended/SKILL.md#moving-supports). Trace authored overrides through the [mounted player](../character-room-review/SKILL.md#runtime-overlays). Check [raised arms](../gravity-drape-review/SKILL.md#raised-arm-regression) and [loaded sleeves](../gravity-drape-review/SKILL.md#loaded-sleeves) separately. For [sleeve thickness](../gravity-drape-review/SKILL.md#impact-and-settling), measure paired shell and lining stations after posing. Compare both walls and interior paths with the original cut even when binding length is stable. Taper added loft away from sewn joins. Keep the arm-facing lining, binding and motifs tied to their material stations.

Use the [body policy](references/human-deformation.md#body-overlap) and [held-object rules](references/motion-source-coverage.md#held-objects-and-transitions) separately. Verify anatomy before rebaking clothing. For vigorous motion follow the [body self-contact checks](../blender-game-motion-extended/SKILL.md#body-self-contact) before judging cloth or props.

## Delivery

For staged work apply the [revision order and registration checks](references/sheet-review.md#revision-order). For three retained versions, GLB optimization or cloud verification use [model delivery](../character-model-delivery/SKILL.md). Keep a report-only request separate from later edits.

Check the reopened export at [full speed](references/motion-preview.md) and apply the [review gate](references/quality-gate.md). Report failures and gaps per character. Publish only when authorized.
