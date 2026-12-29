# Amemori hair · 64–66

Local static studies on the [63c fitting rig](fit63.md) with the Paint preview. [Open 66](http://127.0.0.1:19866/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit). No visual approval, Drive adoption, Unity acceptance or change to the selected Release.

## Corrections and evidence

| Study | Independent locks | Knot beyond back hair | Review |
| --- | ---: | ---: | --- |
| 64 | 50 | 41.21 mm | The user flagged regular rear sections and concentric bun rolls. Mirrored paths and seven evenly phased sweeps caused repetition. |
| 65 | 65 | 54.49 mm | Uneven nape lengths, crossed wraps and split ends improved variation. The user flagged a projecting, detached-looking bun and roots converging at one point. More locks increased projection. |
| 66 | 73 | 10.76 mm | Compact the core, spread roots along the part, turn broad sections with the skull and feed the tie at different heights. Check residual parallel temple bands and the top seam with the user. |

The measurement subtracts the farthest Back extent from the farthest Knot extent along negative Z in the shared bind space. From 65 to 66 the knot moved inward 43.72 mm at the extreme. The two extrema can occur at different heights. Use both profiles to judge attachment. These values are specific to this rig.

- Preserve the offset high knot, swept tuft, looped flyaway, red streak, triangular clip and floral bow. Infer the hidden part from the four approved portraits. Follow the [modular hair workflow](../../../.agents/skills/blender-anime-character/references/targeted-repairs.md#hair-and-insignia).
- Inspect fringe over the eyes, straight exposed nape edges, hollow wraps, blunt forks and clipped top tips. The 65 drafts and 66 first and second renders retain intermediate failures. A side hollow required support under the visible sweep. Compare the same camera before changing framing.
- Root seating permits buried roots. Review temple intersections separately from cheek and eyelid contact. The original contacts.json records scalp and body triangle pair counts and minimum hit triangle height in mm. It measures neither penetration depth nor clearance. Dynamic contacts, hair self-contact, headgear restoration and both LODs remain unverified.

## Verify and resume

Run the [verifier](../../../tools/acg-character/verify_hair66.py) from the repository root. It checks the [historical pins](../../../tools/acg-character/hair66.json), receipts, GLB metadata, lock inventory and shared camera script. New round numbers use local receipts only. Never refresh historical pins to silence drift.

```powershell
python -B tools/acg-character/verify_hair66.py
python -B tools/acg-character/verify_hair66.py 65 66 --compare "$env:TEMP/hair65-66.png"
python -B tools/acg-character/verify_hair66.py 66 --blender 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --live
```

- Local inputs live in Art/_incoming/hair64 through hair66 outside Git. Use sheet.png, comparison.png where available, locks.json, Amemori.blend and amemori_sumiha.glb. The BLEND comes from static.glb without clips. The GLB retains 158 clips and 276 room bones. Locks follow Head rigidly. Legacy secondary motion targets old names. Treat the animation catalog separately from hair motion.
- The [Blender check](../../../tools/acg-character/check_hair_roots.py) tests unique data, colors, manifold edges, visibility, first-ring center and root-cap contact in saved geometry. It assumes 45 rings of 24 vertices in export order. Revisit the probe after topology changes. The whole-lock contact record alone can pass with a floating root.
- If offline, confirm port 19866 is free and run `python -B serve.py` from Art/_incoming/hair66. Verify live bytes before capture. An occupied port once returned another study. The old crown28 overlay expected Chignon base and failed on the replacement. Preserve the Scalp marker guard in the study viewer.
- Reuse the dedicated Chrome session. Set ROOM_CDP_PORT from its current DevToolsActivePort first line. Run `python -B tools/acg-character/verify_hair66.py 66 --capture "$env:TEMP/hair66-new"` with Node 24, Pillow and a fresh output path. Both image commands refuse overwrite. Rows follow input order. Columns follow front, left45, right45, profile, other, reverse, top, rear, inner.
- The archived runner freezes after loading without seeking an explicit timestamp. Replays changed RGB pixels in all nine views despite matching camera, model and viewer hashes. Inspect drift.json and the frames. For strict comparisons capture both controls again after explicitly seeking the same pose and verifying the visible mesh set.

## Next revision

Resolve the [adopted inputs](motion-lessons.md#restore-the-right-inputs) and compare portrait hashes with source.json. Keep 63c as the fitting source for this series. If local files are missing, recover the matching study from verified backups before claiming continuity. Pins cannot restore files.

Copy only the verified source scripts, studio.js, stage.json, source.json and other room roles into a fresh sibling. Match the free port in stage.json and verify.cjs. Preserve the existing camera script. Check probe.py body node 1012 and build.py Head joint slot 43 against the actual source before reuse. Generated lock names depend on creation order. Map replacements by path and group before changing order.

Run build.py with NumPy and SciPy from the new folder, then edit.py in background Blender and check.py on the saved BLEND. These scripts overwrite outputs. Serve the copy and run `node verify.cjs detail amemori_sumiha` there with OUT set to the new study directory and ROOM_CDP_PORT set. Inspect all nine views. For a new hair67 directory run `python -B tools/acg-character/verify_hair66.py 67 --record` from the repository root to create sheet.png and hashes.json once. Substitute the actual round number. Compare against 66 using --compare. Preserve localized viewer labels.
