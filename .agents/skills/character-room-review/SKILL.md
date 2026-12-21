---
name: character-room-review
description: Maintain the existing character room, test fitted GLBs and compare playback regressions or historical captures.
---

# Character room review

Use the [Astra audit](../astra-fitting-audit/SKILL.md) for fitted studies. Confirm server identity before launch or reuse. Keep archived playback separate.

For recorded [Motion 39 evidence](../../../docs/pipeline/characters/motion39.md), run `python -B tools/acg-character/inspect_character_room.py`. Use the [older inspector](../../../docs/pipeline/characters/motion-lessons.md#inspect-before-editing) only for Motion 36. Report source drift separately from live results.

## One viewer

- Extend the original page, source management, renderer, clock, mixer and control handlers. Keep the compact fitting controls as the default. Reveal the original inspection controls in the same side panel. Route both entries through the same handler. No parallel viewer, duplicate state or per-round UI fork.
- Inspect the local server routing, enabled marker, script order and template match counts before launch. Keep the base sampler for external sources. Gate fitting IK and role overlays to compatible rigs. Restore temporary transforms before evaluating another frame. Protect archived viewers and their source hooks.
- Reconnect to one dedicated Chrome session. Use an isolated tab per probe. Check server identity, actual loaded role, LOD, clip, bone count, errors and network failures. A page returning 200 can still have a missing overlay. Reacquire the view after every selection. Wait for the intended new mount. A stale view can have a disposed mixer.
- Test both directions between fitting and inspection. Exercise original sources and references, layer and part filters, outfit changes, split resizing, four views, arbitrary clips, orbit, pause, seek, replay and return to a held object. Verify desktop and narrow layouts. Exercise optional Drive or import routes only when available and authorized. Record untested routes.
- For missing hair movement and loose sleeves use [secondary motion](../blender-anime-character/references/targeted-repairs.md#secondary-motion). Check actual vertex displacement and restoration at a repeated timestamp.

## Runtime overlays

- Trace source node, primitive, parent metadata, material, skeleton and rendered buffer. Multi-material exports can split a named lock into numbered children without the parent's metadata. Verify the actual Three.js skinning path on a moving pose. A decal can stay at bind pose even when its source arm moves.
- Check geometry identity after each style, slot and role change. Rebind replaced buffers, restore originals before reuse and dispose only owned clones and children. Include overlays excluded from the viewer mesh list in direct probes. Capture after the last reset and visibility pass. Verify the body layer again after wardrobe actions.
- For [Astra replay](../../../docs/pipeline/characters/astra33.md#fresh-replay) freeze the complete role manifest. A partial rerun can overwrite the full receipt. Preserve default-off slots when changing style and verify the mounted meshes. An alternate hat may be intentional. Inspect generated children and empty draw ranges separately.
- Label controlled joint sweeps separately from authored clips. Record actual times, paired angles, frame rate, held pose, conditioning history and pack state. Compare garment vertices and rendered images with identical controls. Preserve control frames and all digests outside the next working copy. For historical headgear and hem views use [Review28](../../../docs/pipeline/characters/astra28.md).

## Fitting regressions

- Resolve the pose in [MEMORY.md](../../../MEMORY.md). Check served script and model hashes, then verify the actual role, style and pack. A selector label can survive a build change.
- For [gravity review](../gravity-drape-review/SKILL.md) match player, model, metadata and all clip/style grids. Distinguish clip frames, baked cloth samples and interpolation probes. Verify native selection, seek, paused orbit, wrap and repeated mounted dimensions after remount.
- Report archived evidence, matching live bytes and fresh capture separately. Reuse a clip's evidence only with matching dependencies and explicit provenance. Require correct clocks, finite paths, separate self-contact and external scopes and unchanged clean controls. Remounts without collision tests add no external coverage.
- Give each rate, close-up and body probe a fresh output folder with one creator. Keep the served receipt inside each run. Compare expected roles, styles, clip IDs and sample counts. Read worker stderr and separate body results even when the stage checker passes. A watchdog may report a verifier exception as an interruption.
- Smoke-test a complete group before a batch. Check every camera, view size, shader variant, remount, stop and rendered sample count. Replaying to the stop must not emit duplicate early captures. A stage generator must fail if a source insertion point is missing or ambiguous.
- Validate the ordered catalog, role, style and clip identity, fine-rate stop time, attachment coverage, finite histories and final file count. Read only the published prefix while a writer is active. Preserve partial evidence after errors. Report sampling completion separately from visual review.

- Test first load before touching restore. Wait for the new clip and outfit mount, then compare the actual slot map by key, visible mesh list, clock and camera. Exercise missing keys, explicit off, original, alternate, joined and mixed parts. Check full index order as well as count. Capture matched rear views with the pack off.
- Freeze the inputs. Compare same-clock skin landmarks after the viewer correction and actual skinning, including both knees. Pair sampled checks with full-speed plays. Report ordered and interrupted coverage separately from untested pairs. For a stale status page follow [playback recovery](../../../docs/pipeline/characters/astra25.md#playback-recovery).

- Use the [Astra layer contract](../astra-fitting-audit/SKILL.md#distinguish-skeleton-skin-and-equipment). Compare both layers at identical samples including the last pre-wrap frame. Check active grip vertices, prop identity and transform, skin matrices, morphs, index restoration and actual garment visibility. Reject stale async loads after changes of role, clip or tool.
- Keep props outside character exports. Check socket, flight parent, cleanup, repeated seeks and the retimed clock. Test style and individual slot changes, clothing-only mode and full removal. Share the original coverage index with temporary grip geometry.
- Separately play full clips at normal speed. Switch without seeking back after entry. Include interruptions, repeated visits and transitions out of held props. Record ordered source, destination, layer, prop, entry step, wrap step, largest in-clip step, frame timing and rendered cloth probes. Report missing probes and sampling stalls.
- Fail on runtime exceptions even after a successful process exit. Preserve clip and stack. Verify ordered receipts against the ledger and frozen hashes before resuming. Recreate the previous pose and layer history. Count completed rows once. Keep the [failed and successful controls](../../../docs/pipeline/characters/astra22.md#inputs-and-failure-history).

## Compare a revision

- For the [59–63 fitting series](../../../docs/pipeline/characters/fit63.md), validate archived evidence before live checks. A combined viewer may have different last-tested revisions per role. Record actual outfit maps, independent time samples and repeated holds. A pack removal is not a remount. Pair contact keys by mesh, side, action, phase and pack state before aggregating. Report new samples even when totals fall.
- Syntax-check generated scripts and smoke-test each changed runtime branch. Verify catalog additions after asynchronous loads. Use UTF-8 for capture ledgers. Confirm a progress row, worker exit handling and alert delivery separately. A mocked notification only tests the handler.

1. Freeze source and dependency hashes before and after capture. Isolate output directories, ports and per-role edits. Keep exact source versions, shot order, random seed, entry history, frame times, visible equipment, overlays and pose data. A separate role test cannot validate the integrated viewer.
2. Replay the highest-risk transition and a clean control first. Capture matrices after blending and IK plus final morph and skin results. Review both LODs at normal and slow speed. Keep body, cloth, equipment and hand reports separate.
3. Compare equal ordered scenes and times. Preserve repeated visits. Report newly affected samples and cleared samples alongside totals and worst locations. Distinguish localized folding from torso penetration. Follow [body overlap](../blender-anime-character/references/human-deformation.md#body-overlap). Missing scans, unmeasured depth and unknown severity remain explicit.
4. Keep diagnostic playback, visual approval, release selection and Unity validation separate. Record next replays and residuals in the project evidence map. Publish only with authorization.
