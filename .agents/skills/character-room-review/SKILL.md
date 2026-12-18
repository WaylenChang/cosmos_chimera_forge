---
name: character-room-review
description: Maintain the unified character display and fitting room, verify Motion 38 and 39 captures, compare GLB and runtime regressions, and recover missing review inputs in cosmos_chimera_forge.
---

# Character room review

Read [project memory](../../../MEMORY.md) and the [current evidence map](../../../docs/pipeline/characters/motion39.md). Use the [character workflow](../blender-anime-character/SKILL.md) for asset edits and the [motion workflow](../blender-game-motion-extended/SKILL.md) for animation. Start with saved evidence.

```powershell
python -B tools/acg-character/inspect_character_room.py
```

A successful comparison verifies recorded data only. An unverified or missing run cannot stand in for an adopted release. Use the [older inspector](../../../docs/pipeline/characters/motion-lessons.md#inspect-before-editing) only for Motion 36.

## One viewer

- Extend the original page, source management, renderer, clock, mixer and control handlers. Keep the compact fitting controls as the default. Reveal the original inspection controls in the same side panel. Route both entries through the same handler. No parallel viewer, duplicate state or per-round UI fork.
- Inspect the local server routing, enabled marker, script order and template match counts before launch. Keep the base sampler for external sources. Gate fitting IK and role overlays to compatible rigs. Restore temporary transforms before evaluating another frame. Protect archived viewers and their source hooks.
- Reconnect to one dedicated Chrome session. Use an isolated tab per probe. Check server identity, actual loaded role, LOD, clip, bone count, errors and network failures. A page returning 200 can still have a missing overlay. Reacquire the view after every selection. Wait for the intended new mount. A stale view can have a disposed mixer.
- Test both directions between fitting and inspection. Exercise original sources and references, layer and part filters, outfit changes, split resizing, four views, arbitrary clips, orbit, pause, seek, replay and return to a held object. Verify desktop and narrow layouts. Exercise optional Drive or import routes only when available and authorized. Record untested routes.
- For missing hair movement and loose sleeves use [secondary motion](../blender-anime-character/references/targeted-repairs.md#secondary-motion). Check actual vertex displacement and restoration at a repeated timestamp.

## Compare a revision

1. Freeze source and dependency hashes before and after capture. Isolate output directories, ports and per-role edits. Keep exact source versions, shot order, random seed, entry history, frame times, visible equipment, overlays and pose data. A separate role test cannot validate the integrated viewer.
2. Replay the highest-risk transition and a clean control first. Capture actual matrices after morphs, blending and IK. Review both LODs at normal speed as well as slow motion. Keep raw body, cloth, equipment and hand contact reports separate.
3. Compare equal ordered scenes and times. Preserve repeated visits. Report newly affected samples and cleared samples alongside totals and worst locations. Distinguish localized folding from torso penetration. Follow [body overlap](../blender-anime-character/references/human-deformation.md#body-overlap). Missing scans, unmeasured depth and unknown severity remain explicit.
4. Keep diagnostic playback, visual approval, release selection and Unity validation separate. Record next replays and residuals in the project evidence map. Publish only with authorization.
