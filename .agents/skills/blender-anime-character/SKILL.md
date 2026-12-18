---
name: blender-anime-character
description: Build, repair or review Blender game characters, anatomy, protected cheek and chin edits, wardrobe, rigging, five-finger grips, tool and shield contacts, wrist limits, animation, GLB exports and Unity delivery.
---

# Character workflow

## Handoff

Resolve Drive with `tools.project_drive.project_drive_root()`. Under `characters`, find the all-character handoff index in the dated handoff backup and follow its current per-character adoption links. Verify IDs, SHA-256, dependencies, scripts, review records and backup volumes. The translated filenames and lookup patterns are in [project memory](../../../docs/pipeline/characters/motion-lessons.md). Keep review inputs read-only.

For design use approved front views, turnarounds and specifications. Exclude key art and its derivatives. For independent rebuilds or prohibited comparisons, isolate prior models, screenshots, measurements and generation parameters. Seal the new work and obtain permission before any read-only comparison.

Start with one outfit or a high-risk clip. Reopen the exported artifact before scaling up. Run commands from the repository root.

<a id="&#25353;&#20219;&#21209;&#36984;&#35712;"></a>
## Select the workflow

- For local face repair, hair, sleeve inertia or cross-character transfer, use [targeted repairs](references/targeted-repairs.md). For the combined display and fitting room use [integrated review](../character-room-review/SKILL.md).

- Appearance. Use [style 05](references/head-and-expressions.md) except in technical or clay views. Follow [production](references/character-production.md), [remake](references/remake.md) or [local regression](references/character-fit.md) as applicable. Find the shared character tool and multi-character setup guides under `tools/acg-character`.
- Body and wardrobe. Read the relevant anatomy, hair, ear and soft tissue sections of Drive `pipeline/blender-anime-character/reference-library/README.md`. Use [fitting](references/body-motion-fitting.md), [skin weights](references/body-and-wardrobe.md) and [material response](references/motion-and-clearance.md).
- Motion. Start with [source coverage](references/motion-source-coverage.md). For held objects read [human operation and loads](references/human-tool-motion.md) before fitting. For interactions or transitions use the [motion skill](../blender-game-motion-extended/SKILL.md).

## Motion acceptance

1. Validate the actual main mesh and LOD1 with [human deformation](references/human-deformation.md). Measure hidden skin, fingers and palms. Use the [body overlap policy](references/human-deformation.md#body-overlap) for candidate decisions. Fix anatomy before freezing and rebaking clothing.
2. Reject wrist overrotation, forearm twisting, flips and skin collapse. Check both arms, individual digit chains and the object on one timeline. Apply the [held-object rules](references/motion-source-coverage.md#held-objects-and-transitions) including the narrow finger exception.
3. Prioritize material behavior, motion and collision response for ordinary clothing and non-held accessories. Document minor visually harmless overlap and move on. Keep held-object constraints separate.
4. Use [full-speed playback](references/motion-preview.md) and the [review gate](references/quality-gate.md). Record failures and gaps. Deliver one integrated candidate per character. Publish only when authorized.
