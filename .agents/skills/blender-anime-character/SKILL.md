---
name: blender-anime-character
description: Coordinate isolated character art, integrate sealed studies or build, repair and review Blender characters for GLB and Unity.
---

# Character workflow

## Handoff

Choose one path before inspecting assets.

- **Independent study** — Follow [isolation and sealing](../../../docs/pipeline/characters/static-fitting.md#independent-art). Stop here for static art. Give the artist only the task and approved design sheets.
- **Fitting prototype** — [Verify the seal and rebuild a derivative](../../../docs/pipeline/characters/static-fitting.md#local-studies). Follow [integration checks](../../../docs/pipeline/characters/static-fitting.md#integration-checks).
- **Existing production asset** — [Resolve matching Drive inputs](../../../docs/pipeline/characters/motion-lessons.md#restore-the-right-inputs). Keep review inputs read-only. Use approved designs and specifications. Exclude key art and its derivatives.

<a id="&#25353;&#20219;&#21209;&#36984;&#35712;"></a>
## Select the workflow

Read only the references relevant to the change. Choose the implementation freely within the asset contracts.

- Existing appearance — [Production](references/character-production.md), [style 05](references/head-and-expressions.md) outside technical views, [remake](references/remake.md) or [local regression](references/character-fit.md).
- Body and wardrobe — [Fitting](references/body-motion-fitting.md), [weights](references/body-and-wardrobe.md), [material response](references/motion-and-clearance.md). Anatomy references live in Drive `pipeline/blender-anime-character/reference-library/README.md`.
- Local face, hair, sleeves or technique transfer — [Targeted repairs](references/targeted-repairs.md).
- Actions and interactions — [Motion workflow](../blender-game-motion-extended/SKILL.md). For integrated playback use [room review](../character-room-review/SKILL.md).

## Motion acceptance

Use the [body policy](references/human-deformation.md#body-overlap) and [held-object rules](references/motion-source-coverage.md#held-objects-and-transitions) separately. Verify anatomy before rebaking clothing. Prioritize cloth dynamics and document minor harmless overlap.

## Delivery

Check the reopened export at [full speed](references/motion-preview.md) and apply the [review gate](references/quality-gate.md). Report failures and gaps per character. Publish only when authorized.
