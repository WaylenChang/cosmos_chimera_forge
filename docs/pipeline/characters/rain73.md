# Amemori garment handoff, 72 and 73

## Select the evidence

The user requested incremental revisions, piece by piece across actions, preserving appearance and natural motion. Keep the asymmetric crossover from [71](rain71.md), 63c hair, full body, shared grip and animation. Open the original HTML tool on Amemori with its controls and approved portraits after changes. These studies have no visual approval or adoption. The selected Release remains in [MEMORY.md](../../../MEMORY.md).

Local root is `Art/_incoming/astraArt18/fitting/`. Keep the study folders intact. A repository checkout alone lacks these inputs.

| Study | Authoritative files | Limits |
| --- | --- | --- |
| [72](http://127.0.0.1:18672/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) | `rain72/confirmed/` for the final room, `test6/results.jsonl` for the collar screen | `final/`, `replay/` and `body.csv` predate the last trim fix. Keep their 22-piece views as historical evidence. |
| [73](http://127.0.0.1:18673/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) | `rain73/before/` vs `soft/` for the paired screen, `final/` for held images, `contacts.csv` for individual actions | The final GLB is shared by several trials. Verify the player too. `nested/` and `hip/` are rejected controls. |

Each folder owns its animated `amemori_sumiha.glb`, static `Sumiha.blend`, `studio.js` and `start.py`. The static file reopened with 745 objects. Neither standalone file includes the room contact solver. Both rooms use 276 joints and 158 original clips plus the sleeve cycle.

## Verify and resume

From the repository root run only the relevant commands. Omit live flags for offline work.

```powershell
python -B tools/acg-character/verify_rain73.py --study 72
python -B tools/acg-character/verify_rain73.py --matrices
python -B tools/acg-character/verify_rain73.py --live 18673
python -B tools/acg-character/test_rain73.py
python -B tools/acg-character/test_rebuild_rain73.py
```

The verifier checks pinned local files, the 63c base, preserved rig, animation, body, 22 garment groups, accessor lengths, receipts and exact sample grids. Matrix mode reads the saved before/soft bone arrays. The buffers include padding. Live mode checks model, player and four portrait routes. Append `--cdp PORT` for decode and mount using an existing dedicated Chrome session. Restart an absent room with `python -B start.py` from its folder. Never displace an unknown listener. The rebuild test runs both pinned builders and regenerates the 73 player in a temporary directory. Hashes document local handoff state, not provenance or acceptance.

To continue 73, choose a fresh sibling and unused port. For 72 add `--study 72` and use its capture helper. Example from the root:

```powershell
python -B tools/acg-character/stage_rain73.py rainNext 18674
Set-Location Art/_incoming/astraArt18/fitting/rainNext
python -B build.py
Get-FileHash amemori_sumiha.glb
```

Compare the unedited rebuild with the printed expected hash. Read player sources explicitly as UTF-8 on Windows. Use Python with NumPy, SciPy and Pillow. For 73, `build.py` executes `tailor.py` after the 72 construction. Edit those sources for geometry. For runtime changes edit `contact.js` and `apply73.py`, then run `python -B apply73.py` to regenerate `studio.js` from the sibling 72 player. Check the unmodified regeneration first. Inspect insertion counts and syntax. A helper defined inside the old closure was unavailable to the appended solver. Keep dependencies in scope. Never replay trial patch chains. Run Blender 5.2 in the new directory with `-b --factory-startup --python-exit-code 1 -P editable.py` only for a fresh static export.

## Reproduce the 73 screen

Serve the copy using `python -B start.py`. In a second shell in the same folder set `ROOM_CDP_PORT` to the current dedicated debug port. Use new output names and clear any inherited `TEST` subset. Run capture and measurement sequentially to avoid reading incomplete shards.

```powershell
$env:PORT = '18674'
$env:TEST = ''
$env:OUT = 'poses01'
node batch.cjs detail amemori_sumiha
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P measure.py -- poses01
& $blender -b --factory-startup --python-exit-code 1 -P self73.py -- poses01
$env:OUT = 'views01'
$env:IDS = '92,94,120,137,86,115,75,87,69'
node held.cjs detail amemori_sumiha
python -B ../../../../../tools/acg-character/compare_rain73.py poses01
```

Stop on failure. Verify `done.txt`, 159 pose files, 229 unique action-phase rows and 70 cloth rows. Check each name against the mounted catalog. The archived batch loader special-cases 18672. For a fresh control run use its own folder and port. Never reuse the historical `verify.ps1` or `run.ps1` with fixed machine ports. The comparison defaults to 73. Add `--baseline 72` for the original paired control. It checks captured inputs and matrices, then reports body and layer regressions. Compare self-contact and strain separately. Revisit the grid when clips change.

## What changed

- **Collar and jacket.** In 71 the return near rows 0–10 and the 17 mm inward tuck at rows 37–40 cut through the body. A raised curved stand and separate offsets cleared the neckline. Distribute chest flex across the facing. A sharp weight transition folded rows 29–36 on pickup. End the tab inside the wide upper turn of the obi. Ease the underlap around rows 17–23 for sneaking and walking and support its braid around rows 7–9. Preserve the shared nape seam. These indices apply only to the 41 by 7 pattern.
- **Counterexample.** Transferring the placket blend to the whole lining reduced some folds but raised pickup lining/body pairs from 404 to 2,408. Revert the lining change. Keep the tested facing weights. Inspect strap support separately with the pack removed and remounted.
- **Gloves.** Enlarging rings missed the thumb and web spaces. Derive the fingerless panels from the matching hand surface with common offsets and weights across cuts. Taper transverse ease between fingers. Refit wristbands independently. Check both gripping and open hands. Fishing and reaching still stress the bands.
- **Boots.** Idle contacts clustered at solid welt caps, tread and sole. Recess the footbed, keep inner walls, tread height and external silhouette. Carry tongue, buckles and shaft through the ankle crease. The remaining pickup sample involves the right cuff and upper. Recheck sock clearance and ground support.
- **Skirts.** Sideways expansion alone failed at high knee flexion. Lift both hems from the posed thigh, taper toward the waist, include hand pressure and use the deformed red skirt to support the outer layer. Without that last step the two skirts crossed in 34 samples. Fixed outward offsets also worsened sleeve contact.
- **Sleeves.** Replace the closed shoulder cap with an open patch and remap every morph stream. Sample posed torso and arm clearance, then diffuse only the correction across paired faces. Cache transforms and interpolate a coarse grid after checking row order. The outward hip trial failed to improve sleeve/skirt contacts. Strong pressure kept lip length but increased self-folds. The final pass limits neighboring displacement differences and tapers to zero at seams and the lip. Preserve the original movement.

## Results and next checks

72 tested both lapels and braids against cropped skin, jacket, lining, obi, self and mutual contacts outside the shared seam. All eight counters were zero across 229 reconstructed samples. The final room additionally checked idle, pickup and sneaking. The crop excludes limbs outside the region and uses recorded matrices. It cannot clear every player overlay.

73 compared original style with pack mounted. All 229 recorded bone buffers matched. Each clip has a 40% sample. Roll, forage, pickup, mining, run, walk and sleeve cycle have eleven phases each. The final phase is 99% in 73 and 100% in 72's collar test. Neither establishes wrap continuity.

| Contact | Affected samples 72 to 73 | Newly affected | Higher pair count |
| --- | --- | ---: | ---: |
| Sleeve/body | 229 to 219 | 0 | 25 |
| Skirt/body | 82 to 25 | 0 | 1 |
| Glove/body | 229 to 48 | 0 | 0 |
| Boot/body | 229 to 1 | 0 | 0 |
| Left/right sleeve | 17 to 17 | 0 | 1 |
| Left sleeve/outer skirt | 45 to 53 | 8 | 35 |
| Right sleeve/outer skirt | 40 to 58 | 18 | 39 |
| Outer/red skirt | 14 to 17 | 9 | 10 |

Prioritize sleeve compression in revive, fishing and mining. Inspect skirt contact on recovery, knockdown and backward roll. Check pickup at 40% for the boot and both sleeves. Keep the collar as a regression target. Within-panel sleeve self-pairs rose on both sides across the 70-pose subset. Lip lengths held at reported precision but the lowest sampled panel area ratio was 0.934. Inspect local edges, seams and motifs before tuning pressure again.

Counts include concealed triangles. Remeshing changes pair density. The screen excludes zero-draw replacements, child-only binding geometry, active hand shapes and some morphs. Held pictures and matrix sweeps have different playback histories. Check full-speed dressed playback, interpolation, interruptions, remount, alternate style, grip and ground independently. No continuous collision, visual, export or adoption pass.
