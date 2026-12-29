# Open sailor blouse · 63c

Selected for Roen and Yeh. Preserved rollback for [Amemori 324F](release324.md). [Open Release 63c](http://127.0.0.1:18581/). Run python -B tools/acg-character/fit_release.py --serve to restart or use --live to verify all three GLBs, the viewer script and nine data files. Only the two display labels differ in the staged viewer script. Keep the 18580 study unchanged for replay. Drive adoption and Unity acceptance remain separate.

## Local storage

December 28 retention supersedes earlier trial replay instructions for Roen and Yeh. Use the [storage receipt](../../../Logs/storage-final.md). Keep the 63c source, pinned evidence, shared props, sealed originals and shared 40b viewer inputs. Pass 39 supplies the 40b reconstruction chain. The older stand-alone measurements, pre-fit snapshots and role-specific captures were pruned. Old reports may lack images and measurements. The shared GLBs are read-only. Copy before editing.

Under the fitting root, preserve archive-shared/cleanup.jsonl, archive-shared/conservative-63c.jsonl and the read-only files they reference. Each row records relative path, SHA-256, bytes and disposition. Shared historical files are hard links. Never edit them in place or change their permissions. To replay a pruned trial, copy its directory to a fresh sibling. For each removed row for that trial, copy the matching basename from archive-shared after verifying its digest. Work on independent copies. Preserve the study receipts, scripts and failure images.

## Evidence

Study context. Keep Paint Release and adopted models unchanged. For the next edit use [62e](fit62.md) for Roen's neckline and Yeh's inner layer, [61d](hang61.md) for hanging objects, [60d](strap60.md) for pressure and [59f](strap59.md) for support. Preserve [58q](tailor58.md) sleeve inputs. **Only Yeh was sampled in 63c.** Earlier collision results do not certify this viewer.

## Resume

From the repository root run `python -B tools/acg-character/verify_fit63.py`. It checks archived inputs, ledgers, images, strap results, garment seams and opening widths. Add `--contacts path.csv` to create a new file listing changed 61a → 61d Roen and 61a → 61c Yeh and Amemori pairs per phase. New and cleared rows include assembly joints. Inspect them before grading.

The archive is local under `Art/_incoming/astraArt18/fitting`. Preserve receipts and [pinned hashes](../../../tools/acg-character/fit63-evidence.json). A checkout alone lacks the GLBs, grids and captures. Restore missing matching inputs before claiming a replay. Never regenerate pins to silence drift.

If port 18580 is free and the room stopped, run `python -B tools/acg-character/hang61.py hang61fit63c serve`. In another shell run `python -B tools/acg-character/verify_fit63.py --live` and open [Yeh](http://127.0.0.1:18580/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit). Live verification compares HTTP bytes. It does not capture new poses.

## Visual control

Use `Art/_incoming/astraArt18/yeh_chengxi/refs/chr_protagonist_yeh_chengxi_01_portrait_front.png`. Keep the closure behind the knot. Part the actual white fronts below it, expose a little dark underlayer between the scarf tails and stop both blue stripes at the edges. Preserve the bare waist. Trial a exposed too much. Trial b left small white notches. In c the band uses the blouse's moving vertices, disjoint faces and full-surface normals. Keep the support surface complete before separating trim.

Check `hang61fit63c/review` idle images 9, 12, 13, 15 and 18 for outer only, dressed front, oblique, loaded and unloaded return. Forty posed width samples widen from about 34 to 96 mm over four stations. Forty inner hem samples have zero seam gap. These counts include layer switches at the same time. The ledger calls the unloaded return `remount`. The fresh replay below tests actual reattachment.

## Remount evidence

The separate 81-image Yeh remount replay was retired. Its historical result was two visible straps, zero with the pack removed and two after remount in each idle style.

## Fresh capture

Use a new sibling, free port and one existing Chrome debug session in `ROOM_CDP_PORT`. Leave `LIMIT` unset. Stage scripts use fixed historical parents. Verify the intended parent before branching again.

```powershell
python -B tools/acg-character/fit63.py hang61fit63_replay 18663
python -B tools/acg-character/hang61.py hang61fit63_replay serve
# Second shell
$env:OUT='review'
node Art/_incoming/astraArt18/fitting/hang61fit63_replay/audit.cjs detail yeh_chengxi
python -B tools/acg-character/verify_fit63.py --replay hang61fit63_replay
```

Run `python -B tools/acg-character/test_fit63.py` for checker regressions. Recheck both render modes, full motion, skin, equipment and trim before broader adoption. The study checks do not establish visual approval or export readiness.
