---
name: character-model-delivery
description: Choose and verify initial, best-view and final anime character models after a sheet review. Use for Blender and GLB compaction, visual parity, expression checks, per-role QA.html verification, archive recovery, player-dependent Releases and verified review delivery.
---

# Character model delivery

For coordinators after [art isolation](../../../docs/pipeline/characters/static-fitting.md#independent-art) or a scoped revision. Use [studio batch](../character-studio-batch/SKILL.md) for queue ownership. A measurement-only request ends with the report. Follow the requested storage and publication scope.

## Freeze the comparison

1. Identify the approved views, role, exact starting revision, served player, control files, camera, effective outfit and pose. Hash every input. Check visible, skinned geometry as well as animation. A motion-only GLB can have a complete clip catalog. Reconcile any paired editable source against binds and posed surfaces before building a control.
2. Follow [sheet review](../blender-anime-character/references/sheet-review.md). Keep the initial file intact, choose the strongest visually valid multiview result, then choose the final result with movement and runtime constraints. Preserve all three logical slots, even for identical bytes. Archive other attempts with reasons. A small silhouette loss may buy substantially safer hair clearance. Show that tradeoff and every new contact.
3. Bind the four scores to the exact best file. Re-render an independently authored middle version. Reuse final renders only after proving matching relevant streams, pose, camera, material and viewer behavior. Keep the highest-scoring rejected trial when seams, shading or contact disqualify it. Distinguish visible render parity from numerical identity.

## Verify the final asset

- Reopen the editable file with factory settings and automatic scripts disabled. Check linked libraries, packed images, visible collections, skin ownership, custom controls and representative posed frames. Explain extra Blender meshes with actual collection visibility and bone references. A hidden rig widget still contributes to a naive triangle count.
- Decode each GLB and compare the actual primitive data, transforms, joint order, inverse binds, normalized weights, morph targets, animation channels, samples, textures, alpha and material settings. Validate indices, strides, offsets, sparse data, unused influences and animated bounds. Recheck all palettes and original actions. A matching accessor count can hide wrong normalized weights.
- For lossless packing, share identical physical storage only when logical references, alignment and decoded values survive. Keep independently editable parts. Measure bytes before and after against the same artwork. Report geometry or material changes separately. Never infer speed from bytes or calls.
- In the [mounted viewer](../character-room-review/SKILL.md#compare-a-revision) compare initial, best, final and the reverse sequence. Verify the loaded hashes and actor after switching. Use fixed framing with overscan. For translating roots use one documented follow rule across slots. Preserve the first clipped trial and repeat every affected slot with the same wider framing.
- Check neutral, half, full and reset for each actual control at front, both obliques and profiles. Recognize left/right key aliases from the asset. Record missing, hidden, unchanged and failed channels separately. For paired blink and gaze combine open, staggered, unilateral, nearly closed and fully closed lids with both gaze directions. Inspect iris leakage and lash seams. Restore the source and keep diagnostic fades out of production.

## Gate a render optimization

For a reversible preview merge, restrict grouping to compatible render state, skin, morph behavior, depth and ordering. Compare raw, merged and restored native pixels, draw submissions, triangles and framing at identical times. Exercise poses, action keys, intervals, turns, facial extremes and remounts. Repeat independently. A single mismatch fails an exact-parity claim even if a later run passes. Keep the unmerged fallback. Record worst coordinates, color deltas and mask changes separately.

After parity, test the actual switch and time both orders on the same loaded actor, such as enabled, disabled, disabled, enabled. Report frame spacing, stalls, runtime, hardware, FPS cap and duration. A short greeting cannot establish sustained fitted physics or game performance. Use [playback audit](../character-playback-audit/SKILL.md) for those claims.

## Player-dependent releases

- Freeze the actual approved player, actor, motion inputs, fitting modules and generated labels together. A previous standalone launcher may lack a runtime fix. Record the resting portable mesh, editable file and live actor separately, including wardrobe and action counts. Never apply a runtime fitting to an already fitted export.
- Reopen the editable file and portable asset. Check an isolated launch with the selected room's captures, actual request hashes, measurement records, defaults and remounts. Pixel parity is scoped to those frames. See [C153](../../../docs/pipeline/characters/release-C153.md#checks-and-rollback).
- For authorized publication, verify the old models and selection first. Preserve the rollback set and stable IDs. Use an authorized mounted sync for oversized archives when available. Read back the remote identity and local contents before updating the selection last. On interruption reconcile both copies and the pointer before retrying.

## Portable face packets

For a requested [front-first face review](../blender-anime-character/references/face-review.md), stage one folder per role with the final `<role>.glb`, `<role>.blend` and self-contained `QA.html`. Include the matched views, worst transitions, unresolved differences, three silent original-speed clips and downloadable evidence. Verify each role even when a shared viewer exists.

- Run [check_face_qa.py](../../../tools/acg-character/check_face_qa.py) with one `--role ID FOLDER` per expected character. The R3/R4 check binds the offline review, technical record, asset pair, measured views, clip order and witness hashes. R4 adds all three turntable modes. A zero exit confirms those bindings only.
- Open the delivered page offline. Test desktop and narrow layouts, zoom, all angle steps and modes, media, evidence download and the [playback protocol](../blender-anime-character/references/face-review.md#playback-evidence). Confirm the witness form starts locked. A stale page, missing role or old embedded digest blocks delivery.
- For an authorized in-place update, freeze the prior file IDs, parent folders, names and hashes. Recheck them before writing. Stop on concurrent change. Use the provider's original IDs, preserve sharing and read back the new sizes and SHA-256 values. After interruption reconcile each file independently. Never use a cached success from a previous run.

For R3/R4 regeneration, start from the verified role page and [project review card](../blender-anime-character/references/quality-gate.md). Regenerate measurements before the card. Put `project/review.json`, `project/technical.json` and the bound JSON records in one ZIP. Bind one current `watch*/report.json` and keep previous attempts as history. Embed MP4s in dialogue, light, action order. Build `card=` and `hashes=` from the same data. In R4, bind all three `const set=` image arrays to `qa/angle.json`. Distinguish source-frame indices from player labels. Preserve prior human receipts with their original hashes.

## Archive and recover

1. In a role-specific review directory save the three slots, editable source where applicable, registered evidence, report and portable comparison. Include software versions, hashes, failed trials, scripts, dependencies and source-relative paths in the intermediate archive. Keep shared dependencies indexed once.
2. Verify a mounted readback and the provider's active file ID, parent role folder, length and SHA-256. Wait for provisional IDs to resolve. Check ZIP member sets, uncompressed sizes, CRC, per-member hashes and path containment. A mounted write, a listing or a stalled sync icon alone is insufficient. Retry a transient read only after checking worker and file identity.
3. Open the review from the roster on desktop and narrow screens. Test all slot controls, linked original views, zoom, overlays, detail jumps, expressions, motion and restoration. Distinguish the local viewer's dependencies from portable review files.
4. Only for authorized cleanup, freeze a manifest of exact source-to-member matches. Verify the entire set before any removal and recheck each path and digest immediately beforehand. Reject ambiguous, unmatched, external or linked paths. Protect active inputs, selected Releases, saves and unique evidence. Restore only into an empty isolated directory after verifying the archive and restore code.
5. Record the verified paths, remaining local dependencies, failed checks, tradeoffs and untested scope. Keep user review, Release selection and engine adoption independent. See [the cast cases](../../../docs/pipeline/characters/cast-1230.md#lead-decisions) for concrete outcomes.
