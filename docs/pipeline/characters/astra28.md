# Astra Review28 handoff

## Resume

Read [MEMORY.md](../../../MEMORY.md) and the [fitting audit](../../../.agents/skills/astra-fitting-audit/SKILL.md). The December 18 fitting with Roen's neck fix remains the selected local Release. Review28 is a viewer candidate on unchanged Review25 GLBs. Preserve the sealed art, pass40b, archived stages, Drive assets and release pointers.

Run from the repository root with Python 3.11+.

```powershell
python -B tools/acg-character/check_fitting_release.py
if ($LASTEXITCODE) { throw 'Release drift' }
python -B tools/acg-character/check_astra28.py
if ($LASTEXITCODE) { throw 'Inspect local evidence before editing' }
python -B -m unittest discover -s tools/acg-character -p 'test_check_astra*.py'
```

Local evidence lives outside Git in `Art/_incoming/astraArt18/fitting/review26` through `review28`. Start with `review28/review.html`, `before/`, role shot ledgers and `*-motion28.json`. Ports 18356–18358 identify historical stages. Check the live process and hashes before reuse. The [snapshot](astra28-evidence.json) pins 12 source sheets, 25 image pairs, ledgers and report as observed at handoff. It cannot certify capture-time provenance, browser state or appearance. Recover missing copies from matching backups. A new replay cannot replace lost evidence.

## Reference decisions

| User observation | Repair and checks |
|---|---|
| Yeh's straps floated in front of the chest. | Keep rear stitches fixed. Fit the shoulder arc, pads, keepers, buckle, prongs and insignia together. Recheck the side gap and raised arms with the pack on. Check the waist and back again with it off. |
| Yeh and Roen had misplaced, incomplete sleeve insignia. | Use the front and oblique sheets. Yeh has a white anchor on a navy shield on the right upper arm. Roen has dark patches with split orange markings on both sleeves. Inspect outlines, stitching, orientation and the reverse side in motion. |
| Roen's hanging straps still looked like rectangular boards. | Review26 rotated strips with only end rings. Review27 replaced seven strips with segmented geometry, including the pass, pocket tapes and rear ties. Check root attachment, tip stitching, changing curvature and rendered centerlines. |
| Amemori's cuff missed the arm and the sleeve behaved like one sheet. | Upper-arm drape missed elbow motion. Forearm correction alone left a filled opening. Use an open return, rim, sleeve panels and coupled guides. Keep the paw design attached. Check the interior, wrist, waist and rebound after reversal. |
| Crown detail was sparse or inconsistent. | Compare all four original directions plus overhead and high oblique views. No overhead sheet exists. Treat crown flow as an inference. Preserve Yeh's fringe and side tie, Roen's lifted two-tone part and Amemori's gathered bun and red accent. |
| Amemori lost the body beneath the skirt. | The old mask removed the full hip band. Review28 uses opaque fitted shorts on the same skeleton. Its 36,981 replacement triangles match the withheld index order in both styles. Check the boundary from below, front and rear, during running and after removal. The band limits belong only to these GLBs. |

## Failure history

- [Review26](astra26.md) showed that the wardrobe reset can restore original geometry and silently switch the body view back to dressed. Check actual mesh identity, layer and visibility after reset. Preserve additive state on a normal frame. Rebuild replaced buffers and dispose owned children on remount.
- [Review27](astra27.md) exposed a floating bind-pose decal when skinning was disabled. Verify the material path and use actual sleeve weights. A newer vertex helper was unavailable. The probe explicitly applies morphs and weighted bone transforms. Initial strips folded too far. Transport part of the attachment motion, constrain segment lengths and couple adjacent sleeve columns. Retest at several frame rates.
- [Review28 overlay](../../../tools/character-room/crown28.js) uses the head transform for added crown volume. Existing tips remain separate. Numbered child primitives can lack source metadata. Inspect material and parent before matching a lock. A missing named material stopped the first mount. Check fallback colors under the actual lights.
- Rejected trials included blunt parallel rolls on Yeh's back, a gap behind the fringe, hair covering the cap badge, excess rear spikes and a floating light strand on Roen, and comb-like bun fillers on Amemori. Restore the original positions before tucking hair under the hat. Inspect accessory toggles twice. The recorded `hat` shot used the default outfit. Roen's hat slot stayed off.
- Use UTF-8 for text and JSON on Windows. Keep generated stages and localized product strings separate from the English handoff. Never execute archived writers in place.

## Reproduce

Use the [Review25 workspace and staging commands](astra25.md#resume) and [fresh stage](astra25.md#stage-a-replay) with an unused name and port. Run the control audit with `--require-complete` to verify the recovered 948 plays. Those plays belong to Review25. Set `$next` to the fresh stage before serving.

```powershell
python -B tools/acg-character/install_astra28.py $next
if ($LASTEXITCODE) { throw 'Discard this partial stage from consideration' }
python -B tools/acg-character/stage_astra22.py serve $next
```

In a second shell use the same stage and the verified dedicated Chrome session's `ROOM_CDP_PORT`. Compare served `/studio.js` and each `/<role>-astra_fit.glb` to the staged files. Use Node with built-in WebSocket. Keep one browser and separate output directories.

```powershell
node "$next/capture28.cjs" detail roen yeh_chengxi amemori_sumiha
if ($LASTEXITCODE) { throw 'Capture incomplete' }
node "$next/test28.cjs" detail roen yeh_chengxi amemori_sumiha
if ($LASTEXITCODE) { throw 'Probe incomplete' }
python -B tools/acg-character/check_astra28.py --replay $next
```

The installer composes 26, 27 and 28 on a clean 25 stage. The archived local stages are already patched. The replay check compares camera records, source identity, JPEG presence and diagnostic rows. Inspect images separately. Never update historical digests to pass an experiment.

## Limits and next checks

Each role has 374 samples across original and alternate outfits, idle, walk, run, get-up and trap placement with props off. The probe samples up to two seconds per clip at 30 Hz. It checks repeated timestamps and spring reset. A run with zero guide bend fails even if the tip moves. Solver peaks, hair displacement, guide length, drawn strip centers and cuff attachment are distinct measurements. The viewer mesh list omits generated children.

Next check sustained full-speed playback, slow motion, loop velocity, interrupted transitions, tool contact, garment strain, lining seams and collisions against hidden skin and other layers. Verify the second LOD and Unity separately. No independent visual approval, export or adoption is recorded.
