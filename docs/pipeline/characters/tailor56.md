# Tailor 56 — Amemori elbow, skirt and playback

[Idle](http://127.0.0.1:18420/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=idle) · [Walk](http://127.0.0.1:18420/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk) · [Run](http://127.0.0.1:18420/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run)

Historical [55b](tailor55.md) derivative. Use 56g for loaded material paths and acceleration history. Its external screens did not test self-intersection. Continue with [57p idle/walk](tailor57.md) and [58q run](tailor58.md). Preserve the [53](tailor53.md) icon, [39](tailor39.md) gait and Paint Release.

## Changes and failed trials

- The mounted left forearm repeatedly cut the interior of the sleeve. Projecting individual vertices onto a capsule still allowed a triangle to bridge the limb. Place the hanging cloth on the free side of the moving elbow plane, keep the crown attached and spread the fold under the elbow. Avoid pulling the panel back through the forearm while restoring area. The rear view still shows folds with bent arms.
- A lateral push alone moved the wrist through its binding. Guide the sleeve tangentially past the arm and let the skirt yield in the contact region. A world-space pressure field follows the two visible sleeves. Pleats and trim return to their original coordinates every evaluation. The loose pennant has extra travel. Only the waist sling responds in running. The displacement limits are artistic assumptions. Check silhouette and skirt-to-body clearance separately.
- The cubic player could shorten paths at intermediate times. Correct the common hem, row 30 and each rim against the linear blend of their own adjacent baked arc lengths. Keep the endpoints fixed and share each correction through neighbouring stitches. Preserve the axial binding and the offset of the lining. This check does not force unequal key lengths to become identical.
- Earlier tests in tailor56-room through tailor56f-room remain separate. Trial E retained a right panel hit at alternate run 12 and a pennant hit at original walk 12. Trial F cleared the arm and exposed a waist sling hit at alternate run 8.

## Resume safely

Use Python 3.11 with NumPy and SciPy, Node 24 and the existing fitting workspace. Start at the repository root.

1. Run `python -B tools/acg-character/verify_sleeve56.py`. It checks 46 pinned artifacts, the shared Paint inputs, mounted ledger, remount, seam identity and interpolation. A contact hit, wrong clock or missing scope fails the gate. Run `python -B tools/acg-character/test_sleeve56.py` for negative tests.
2. Add `--live` to verify 11 loopback routes. If 18420 is free, start `python -B tools/acg-character/tailor56.py serve` in a separate process. Preserve an occupied mismatched server. Live identity and fresh sampling are separate.
3. For a fresh review set `ROOM_CDP_PORT` to the existing dedicated Chrome session and run `python -B tools/acg-character/tailor56.py inspect`. Each attempt creates a new sibling folder with served hashes, the pinned probe, screenshots and incremental `live.json.tmp`. Only a complete run produces `live.json` and runs the full report. The quick and run modes are partial.

Local evidence lives under `Art/_incoming/astraArt18/fitting`. Git alone lacks the binaries. Restore the same-version rooms and grids listed in [the receipt](../../../tools/acg-character/tailor56-evidence.json) plus the shared Paint inputs. Keep 56g frozen. Never regenerate pins to pass a check.

## Rebuild a separate experiment

Use a separate fitting workspace. Preserve the 55b model, player, grids, reference captures and the 53 T cycle. With 55b running and the same Chrome session, use PowerShell from the repository root.

    $d = 'Art/_incoming/astraArt18/fitting/tailor55b-room'
    $url = 'http://127.0.0.1:18413/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk'
    node tools/acg-character/cloud56.cjs $url "$d/cloud56.jsonl" '{"run":22,"idle":16,"walk":32}'
    python -B tools/acg-character/tailor56.py prepare
    python -B tools/acg-character/tailor56.py build

Stop on failure. Reuse matching completed inputs. Prepare creates the pose cache in `tailor56`. Build requires a fresh room and starts its server. Rebuilding produces a separate experiment that needs its own capture and receipt. The archived verifier and inspect command target the pinned candidate only.

The post-skinning screens cover six keys and two half keys per clip and style, with original remount for repeatability. The body screen covers the free sleeve and includes hand accessories. The hand screen includes trim. The bottoms screen includes the side ornaments. These screens do not measure depth, all hidden layers, cloth self-intersections, uninterrupted sweeps, interruptions, equipment or game acceptance.

## Geometry measurements

Across both arms and both faces, mean turns at the former junction (row 9, columns 20–51) decreased in both outfits. Measurements are in degrees. The area column is the largest absolute change in the baked two-face grid estimate relative to 55b across either outfit. It excludes live subdivision and skinning.

| Clip | Original before → after | Alternate before → after | Peak area change |
| --- | ---: | ---: | ---: |
| Idle | 9.49 → 7.53 | 9.88 → 7.54 | 3.98% |
| Walk | 14.81 → 11.63 | 16.36 → 12.75 | 2.73% |
| Run | 13.13 → 10.22 | 13.10 → 10.52 | 1.85% |

The wider rows 6–16 improved in walk and run. Idle increased slightly from 9.10 to 9.46 degrees on original and from 8.95 to 9.63 on alternate. The offline player test uses 140 key intervals including wrap, three internal fractions, four faces and three local paths. Peak absolute length residual was 0.058 mm at row 30 on original walk. The rim and hem stayed within 0.011 mm of the interpolated material targets. This residual excludes changes of the targets themselves and mixed shoulder skin weights. Local strain, artwork distortion and clothing-to-body clearance need independent review.

The completed 56g player report matched all 72 mounted samples including remount. No crossing pairs were detected in the three scopes at 48 screened poses. Rendered hem lengths ranged from 454.34–455.40 mm on original and 492.39–492.64 mm on alternate. The former alternate run wrap shortage was reduced from about 10.5 mm to about 0.2 mm. The interior path at row 30 still compresses to 322.20 mm on original run and 360.64 mm on alternate run. The playback constraint preserves changes already present in the keys.
