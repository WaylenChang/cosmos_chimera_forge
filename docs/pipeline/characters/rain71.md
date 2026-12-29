# Amemori layered clothing, studies 69-71

For the bent collar and subsequent garment work use [72 and 73](rain73.md).

## Choose the input

Use [MEMORY.md](../../../MEMORY.md) for live selection and [the room skill](../../../.agents/skills/character-room-review/SKILL.md#reference-and-playback-checks) for playback. These are local candidates under `Art/_incoming/astraArt18/fitting/`. The user requested a clean restart from 63c. Preserve sew67 and sew68 as rejected evidence. Never inherit their models or textures. Keep the original 63c face, hair, body, rig and motion. Hair 66 is a separate study. Use the four approved Drive portraits and Paint rendering.

| Folder | Use | Evidence |
| --- | --- | --- |
| rain69 | First independent derivative of 63c | `matched/` vs `control/` for playback, `review/` for removal only. Early captures did not wait for the sleeve overlay. |
| rain70 | Full layered comparison before the collar correction | `original/` vs `outer/` for isolated pieces, `outer/on-*.jpg` for progressive fitting, `held/` for sampled contacts. |
| rain71 | Asymmetric collar control | `before/` vs `paired/` for the straight front, `review/` for actions and contact reports. Use `bind-straight.jpg` and `92-clear.jpg`. |

Each folder has an `index.html` report. Open the original tool for interactive work. Use [71](http://127.0.0.1:18671/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) or [70](http://127.0.0.1:18592/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit). The root can select Yeh. A port or copied Release label cannot identify a model.

## User corrections

- Keep the silhouette and painted finish. Start on complete skin. Use independently hideable editing meshes, without adding a dress-up system. Preserve all 22 groups, including separate sleeves, gloves, boots, skirt layers, collar faces, pack and ornaments. The sheet has no hat. Keep the exploratory Blender cap hidden. The room hat slot holds hair ornaments.
- Adjust each piece in context from every direction. Follow [layered revisions](../../../.agents/skills/astra-fitting-audit/SKILL.md#layered-revisions). Shape individual pleats, drape and folds in geometry. Use textures for patterns, stitches and buttons. Some inherited details remain geometric.
- Always include the approved 2D sheets in the original room. The 70 launcher initially omitted PNG routes. A valid GLB and a local refs folder still yielded an empty candidate list.
- The user rejected 70's symmetric X. In the approved front, the viewer-right red edge crosses toward viewer-left. The underlap disappears at the chest. One indigo panel reaches the waist with a red edge and pale diagonal confined to blue below the sternum strap. Compare the V, crossover, stripe and waist entry before judging the rest.

## What changed and why

- **69**. A radial estimate included arm samples, inflated the jacket and exposed skin. Use the torso surface and shared weights for the lining. Replace blocking neck, hem and sash caps with turned edges and backed surfaces. Dressed masks hid failures. The source material and face order still need visual inspection.
- **70**. Move the watchband and thread with the case. Keep side clasps and pennant with the sash, away from the console. Refit socks and thigh strap by limb section. Move boot upper, tongue and buckles together. Inspect through each opening and beneath the sole. The extended tread needs ground testing.
- **70 skirt**. Sleeve pressure collapsed both layers onto one field. Compare `review/`, rejected inward trial `press/` and outward trial `outer/`. Inward pressure cleared visible flecks but increased hidden contacts. The outer trial allows 6 mm extra space in `studio.js` for this cut. It improved sampled idle views only. The standalone GLB lacks that correction. Different playback histories prevent causal comparisons across action dumps.
- **71**. Use `build.py` as the assembled source. The jacket and insert share a V cut. Fit the raised placket against the jacket. A fixed row switch between head and torso weights produced a visible step on turns. Blend by height and use a shared curved nape seam. Inspect both returns, the neckline without straps and the full dressed front. Preserve the failed `second/`, `third/`, `four/`, `five/` and `six/` views.

## Verify and resume

Run from the repository root. The verifier reads local Art and uses handoff-time pins for selected evidence and source receipts. It does not authenticate the capture session or raw pose dumps. It works without Drive access once restored. Missing local studies require the matching files and evidence. The repository alone cannot reconstruct the art.

```powershell
python -B tools/acg-character/verify_rain71.py --history
python -B tools/acg-character/verify_rain71.py --live 18671
python -B tools/acg-character/verify_rain71.py --study 70 --live 18592
```

Append `--cdp PORT` to a live check with an existing dedicated Chrome endpoint and Node 22+ with WebSocket support. It checks the mounted role, 276 bones, sleeve overlay, all four image mappings and decodes, and visible front. Test manual view switching separately. Expect 158 authored clips plus the room sleeve cycle. A check for exactly 158 can capture the wrong cloth state.

If the room is stopped, run the selected folder's `python -B start.py` from that folder after checking port ownership. The room depends on 63c, shared props and gait grids. Verify the live endpoint again. Do not replace an unrelated listener.

For another revision, choose a fresh sibling and unused port. Example from the root:

```powershell
python -B tools/acg-character/stage_rain71.py rainNext 18672
Set-Location Art/_incoming/astraArt18/fitting/rainNext
python -B build.py
```

- Edit the copied `build.py` and rebuild there. It reads `base.glb` from 63c using the study-specific `model.py` and requires NumPy, SciPy and Pillow. Compare the unedited rebuild first. Never apply its hard-coded mesh ranges to new topology.
- Run Blender 5.2 in background with `--factory-startup --python-exit-code 1 -P editable.py` from the copy. It reopens the static `Sumiha.blend`. The animated artifact is `amemori_sumiha.glb`. Do not overwrite hand-edited Blender files on a subsequent build.
- Serve the new folder with `python -B start.py`. From a second shell in that folder, set `ROOM_CDP_PORT`, a fresh relative `OUT`, `IDS=92,69,136,94` and `DUMP=1`. Run `node capture.cjs detail amemori_sumiha`. Run Blender in background with `-P audit.py -- OUTPUT_FOLDER` for all four dumps. Check clip names and poses against the current catalog. Numeric IDs are historical indices.
- Avoid archived `fit.ps1` and `assemble.py`. They regenerate the builder from older inputs. The inherited `ready.cjs` in 71 targets 70. The new stage excludes all three. The 70 ten-view procedure uses `SHEET=1` and `WORN=1` in `rain70/ready.cjs` and `probe.js`. Adapt both only in a copy, with the correct port and fresh output.

## Remaining checks

Read both Lapel rows in `contacts-*.json`. In 71 idle the underlap had zero body pairs and the upper lapel had 243. Counts include hidden triangles. They omit red braid contacts, inter-sleeve checks, penetration depth and unsampled times. The skirt neighbor loop does not close both wraps. Visibility-only removals retain prior cloth deformation. Captures did not record every final mixer time or matrix.

Recheck deep bending, turn and lift, nape continuity, jacket and sash overlap, shoulder and pack support, glove thumbs, sleeve self-contact, gait wrap and ground contact. Preserve motion. Full texture conversion, alternate style, other LODs, grip, remount, visual acceptance, adoption and game import remain open.
