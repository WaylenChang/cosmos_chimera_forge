# Tailor 34 and 35

## Resume

[Paint Release](static-fitting.md#character-rendering) remains selected. Both candidates use its three main GLBs with viewer-side geometry, motion and shader changes. The selector may still say Release. Verify the served studio digest, role and model. No second LOD, export, Drive or Unity acceptance follows from this work.

Local evidence lives under `Art/_incoming/astraArt18/fitting/`. Preserve `detail-audit20/`, `tailor34/` and `tailor35/`. Open `tailor35/details.html` for close-ups and `tailor35/report.html` for action frames. Each candidate has `all<version>/` with inputs, served hashes, catalogs, ordered rows, images and watchdog output. Use the full-run receipt. Later partial camera runs may replace the root receipt.

From the repository root with Python 3.11+ and Git, take a single read-only snapshot when resuming.

```powershell
python -B tools/acg-character/inspect_tailor.py 34 --frames --require-complete
python -B tools/acg-character/inspect_tailor.py 35
python -B tools/acg-character/stage_tailor35.py
```

The inspector checks frozen inputs, route hashes, published row order, hold histories and fit probes. Add `--frames` for file presence and nonzero size. Use `--require-complete` for a final ledger. Compare numeric flags with watchdog-only rows such as cropping. A partial snapshot cannot establish a final result. Check `error.txt`, `worker.log`, `state.json`, `guard.txt` and surviving processes before any restart. Never resume cloth history from a row count.

## Evidence and limits

- Tailor 34 finished 948 groups and produced 17,064 frames. Eleven 30 Hz holds exceeded the settling screen. Roen failed knockdown and roll dodge in both styles and swimming in original. Amemori failed swimming and crouch jump in both styles, harpoon reel in alternate and roll dodge in original. Worst observed steps were 7.93 mm and 4.85 mm respectively. Yeh's passing holds missed the detached stripes and strap crossings.
- Tailor 35 finished 948 groups with eleven 30 Hz settling flags. Recheck those clips first. Each style had six controlled arm-lift samples and five run samples in the focused review. No strap or pad triangle crossings with hood or sailor collar were detected at those 44 role/style/time combinations. Covered distances were nearest section-vertex to garment-triangle estimates, up to 13.3 mm for Roen and 8.3 mm for Yeh. The paired sleeve sample spanned 84–91 mm. These are local observations. Recheck remaining bridges, tight sleeve folds, and the small exposed patch at Yeh's original crotch from below.
- Full runs cover 158 clips × three roles × two styles, props off. Each clip advances at approximately 30 Hz, replays to a shared stop near 63%, then holds the sampled pose for two seconds while cloth advances. Running also uses 60 Hz at the same stop. This isolates residual motion. Authored braking, interrupted transitions, load-bearing strength, buried contacts and real-time playback need separate checks.
- Each group stores front, side and rear views at early motion, mid-motion, end, replay stop, +0.2 s and +2 s. Tailor 35 checks fit at these six instants. Join probes run on each step. The settling screen uses the largest per-step displacement over the last quarter second, rounded up to whole frames, with limits of 0.1 mm at 30 Hz and 0.05 mm at 60 Hz. Other screens are in [the inspector](../../../tools/acg-character/inspect_tailor.py). These are triage rules, not physical tolerances.

## What changed

| Finding | Failed approach | Working correction and next check |
|---|---|---|
| Roen pocket tape | The alternate root sat 42 mm lower than the hard-coded original. The folded tip separated by at least 26 mm. The source tape had no drawn triangles. | Read the worn style's sewn edge and blended influences. Transform the last dynamic station through the fold's own inverse skin blend. A roughly 2 mm inset held in the focused checks. Verify both legs during flexion. |
| Roen jitter | A hard bend cutoff produced persistent oscillation. | Continuous resistance, finer substeps and damping reduced the run tail from 1.26 to below 0.002 mm per 30 Hz step. Roll and swim still need independent tests. |
| Yeh cup and Amemori roll | A fixed cup hoop disappeared inside one style. Sparse tie vertices suggested a false 35 mm gap. | Fit the hoop to each cup and bridge wrap bands to stays. Track a surface triangle with barycentric coordinates. The tie sample was about 1 mm. The handle is a drift reference. Inspect anchors after remount. |
| Amemori sleeve | Plausible lower-edge movement still read as a flat sheet. | Preserve gravity and the existing hem path. Bridge the moving front and rear silk edges after panel deformation. Return the cuff around an open wrist. Check both motifs, inner shadows, end view and compressed bends. |
| Yeh shorts | Three vertical inlays and four hem braids moved independently. | Use the actual shorts and trouser triangles in both base and paint renderers. Derive the stripe mask in undeformed garment coordinates per style. Verify visible stripes as well as seven disabled overlays. |
| Loaded straps | Increasing clearance eliminated intersections but left a bridge. Lowering the entire strap restored rear and front crossings. | Sample skinned supports in upper-chest coordinates, including generated collar children. Fold the loaded hood locally, fit strap and pad sections, preserve stitches and release pressure on removal. Narrow corrections to the offending angles. Compare hood/collar distance against distance to all supporting garments. |
| Material and design | Uniform highlights blurred metal, silk and leather. A shield replaced Roen's round insignia. | Separate material response under the approved light, keep highlights with fringe, and compare the round patch and flatter sailor hem with original sheets. Patch details are approximate. Alternate palettes lack independent sheets. |

## Rebuild a disposable viewer

The [stager](../../../tools/acg-character/stage_tailor35.py) verifies the pinned Paint inputs and reconstructs the exact historical candidate and probes. The patch is relative to that Release only. Shared room dependencies and local assets are still required. New captures do not recover missing historical evidence.

```powershell
$next = 'Art/_incoming/astraArt18/fitting/tailor35-review'
python -B tools/acg-character/stage_tailor35.py --stage $next --port 18378
if ($LASTEXITCODE) { throw 'Inspect inputs or choose a fresh destination' }
python -B tools/acg-character/stage_astra22.py serve $next
```

Choose an unused port and a new sibling. The stager changes the runner's port and adds an exclusive output guard. In another shell with the same `$next`, set `ROOM_CDP_PORT` to the verified existing dedicated browser port. For a short smoke test use Node with built-in WebSocket.

```powershell
$env:OUT = 'run-smoke'
$env:LIMIT = '1'
node "$next/audit.cjs" detail roen yeh_chengxi amemori_sumiha
```

The smoke test checks running in both outfits. The output directory must not exist. For a new full run use a fresh output and 158 clips under an independently supervised worker. Adapt the local watchdog to the new output contract before launch. The historical watchdog creates its own destination. Verify alerts, the guard, live progress and an actual row. Stop manual polling after handoff.

Avoid archived builders that overwrite their own inputs. A file named `inspect.py` shadowed Python's standard library. A camera insertion keyed to a moved line silently removed three camera definitions. Verify unique replacement counts, shader compilation, camera keys, exact image counts and delivered hashes before scaling up.
