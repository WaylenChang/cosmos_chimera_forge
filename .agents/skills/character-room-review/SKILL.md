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

## Fitting regressions

- Compare the same bare, partial and fully dressed frame. Record the active mesh and draw range. Verify both finger motion and grip release. Treat runtime exceptions as test failures even when the runner exits successfully. See [Astra replays](../../../docs/pipeline/characters/static-fitting.md#dressed-clip-replay).

- Check slot membership, actual geometry, material, draw range and parent. Verify removal, alternate, restore, partial dress, body and clothing-only modes. A successful dropdown change proves little about the rendered parts.
- Preserve the full index buffer. A temporary grip mesh must reference the original coverage source. Reset grip draws, release state, drape and visibility on switches. Discard late loads for stale views.
- Mount shared props outside character exports. Verify preview socket, flight parent and cleanup. Check the actual clip clock after retiming. Repeat timestamps after a backward seek.

## Compare a revision

1. Freeze source and dependency hashes before and after capture. Isolate output directories, ports and per-role edits. Keep exact source versions, shot order, random seed, entry history, frame times, visible equipment, overlays and pose data. A separate role test cannot validate the integrated viewer.
2. Replay the highest-risk transition and a clean control first. Capture actual matrices after morphs, blending and IK. Review both LODs at normal speed as well as slow motion. Keep raw body, cloth, equipment and hand contact reports separate.
3. Compare equal ordered scenes and times. Preserve repeated visits. Report newly affected samples and cleared samples alongside totals and worst locations. Distinguish localized folding from torso penetration. Follow [body overlap](../blender-anime-character/references/human-deformation.md#body-overlap). Missing scans, unmeasured depth and unknown severity remain explicit.
4. Keep diagnostic playback, visual approval, release selection and Unity validation separate. Record next replays and residuals in the project evidence map. Publish only with authorization.
