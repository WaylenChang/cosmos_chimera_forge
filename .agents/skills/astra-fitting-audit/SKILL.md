---
name: astra-fitting-audit
description: Audit and repair local Astra fitting copies for Roen, Yeh and Amemori. Use for donor drift, long necks, frozen fingers, outfit changes, playback and grip regressions. Excludes independent art and production recovery.
---

# Astra fitting audit

For other asset paths follow the [character handoff](../blender-anime-character/SKILL.md#handoff).

## Establish the evidence

- Check the worktree and [current handoff](../../../docs/pipeline/characters/static-fitting.md#open-replays). From the repository root run `python -B tools/acg-character/check_astra40b.py` with Python 3.11+. It reads files only. Use `--candidate` to inspect a later run without comparing the archived hashes. The original inspector's `--baseline` refers to the historical Profile.
- For a question or status request, stop after diagnosis. Distinguish missing Art, version drift, a playback defect and incomplete acceptance. Recover [matching inputs](../../../docs/pipeline/characters/static-fitting.md#local-studies) before reproducing.
- For an authorized repair, preserve the fitted GLBs, scripts, pose buffers, inventory, captures and reports in a fresh revision directory. Keep sealed inputs and earlier controls unchanged. Follow [local reproduction](../../../docs/pipeline/characters/static-fitting.md#local-reproduction).

## Diagnose the visible symptom

1. Record the exact role, source, layer, style, clip, time, camera and prop. Compare bind pose and motion. Start uncovered, remove one item at a time and check full dress separately. Partial removal can swap the entire skin.
2. For long necks, compare the chin and actual shoulder surface at matched lateral positions before changing bones. Separate rest proportion, pivot motion, local strain and occlusion. Fit accessories to the corrected body. Inspect the [Roen replay cases](../../../docs/pipeline/characters/static-fitting.md#articulated-40b-fitting-copies).
3. For missing motion, trace the channel through the local transform, inverse bind, weighted vertices and rendered mesh. Check the complete joint inventory. Test all five digits on both hands, with props off, then with contact and release. A moving socket or a procedural grip can conceal missing skin weights.
4. For a regression, change one cause and retain the failing frame and a clean control. Check [deformation and grip failures](../../../docs/pipeline/characters/astra40b-lessons.md) before transferring helpers.

## Verify and report

Run the [ordered replay](../../../docs/pipeline/characters/static-fitting.md#dressed-clip-replay) for every affected role. Use [room review](../character-room-review/SKILL.md#fitting-regressions) and [release checks](../blender-game-motion-extended/SKILL.md#release-and-contact). Report visual findings, measured coverage, worsened cases and missing tests separately. Keep local selection, Drive adoption and Unity acceptance distinct.
