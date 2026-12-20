# Tailor 39

## Resume

The user restored 39 after rejecting [40](tailor40.md). Keep 39 for gait and rollback. For later idle studies follow [MEMORY.md](../../../MEMORY.md). Preserve Paint Release and the original captures.

From the repository root with Python 3.11+ and Git, run the following checks. Stop on any error.

```powershell
python -B tools/acg-character/paint_release.py
python -B tools/acg-character/check_astra33.py
python -B tools/acg-character/resume_tailor.py --live
```

Omit `--live` for offline verification. If the verified room is stopped and port 18381 is free, run `python -B tools/acg-character/stage_astra22.py serve Art/_incoming/astraArt18/fitting/tailor39` in another shell. Rerun the live check and use the printed Amemori URL. It compares the reconstructed studio and all three GLBs with disk, run receipts and HTTP responses. Inspect rendered state separately.

## What to keep

- [35](tailor35.md) missed walking contacts in a focused arm-lift and run review. [36](tailor36.md) reduced original walking hand hits from 31/34 to 0/34 and put loaded straps on clothing under the hood or collar. On removal hide straps and return the cover to clothing. Recheck both shoulders after remount.
- [37](tailor37.md) traced remaining run hits to the upper sleeve and rank stripe at zero drop. Local compression preserved all 9,560 moving silk vertices. A wider forearm probe still found crossings. Keep that distinction.
- [38](tailor38.md) addressed visibly separate lines and a misdirected running opening. Keep the binding on the actual silk triangles and a single hollow opening. Do not restore the separate ring or gusset. Check the signed axis, both joins and the dressed silhouette.
- Walking still flared outward. Preserve the gravity response below. The relaxed pose can compress cloth too far. The requested natural stacking without shortening remains open. For a future redesign first compare a relaxed dressed pose against a concrete visual target. Do not infer a fold pattern from a length target.

## Evidence

Local viewer only, port 18381. Rebuild from [Tailor 38](tailor38.md). Keep its continuous silk and binding, printed motif anchors, opening plane, wrist compression, skeleton and clips. The cuff now responds to gravity in forearm coordinates and to the simulated panel displacement. Damped bending and gathering use substeps no longer than 1/120 s. The inboard panel hangs below the gathered edge. No gait-specific or periodic forcing is used.

Local evidence under `Art/_incoming/astraArt18/fitting/tailor39` includes `before` (original style on 38), `final30` and `final60` (both styles on 39), `others` (Roen and Yeh pack replay) and `details.html`. Exclude intermediate trials. To check the gait ledgers alone run

```powershell
python -B tools/acg-character/stage_tailor39.py --check Art/_incoming/astraArt18/fitting/tailor39
```

For fresh captures follow Tailor 38 with a new sibling and free port. Use stage_tailor39.py and output names final30 and final60. Measure midpoint pairs along the bottom row at columns 24, 32, 40, 48 and 56 relative to the cuff center in world axes. Horizontal reach uses column 56. Vertical drop uses column 40. Original walking at nominal 30 Hz averaged 221 to 131 mm reach and 83 to 169 mm drop. Both styles, walking and running, 344 samples including endpoints. No measured wrist crossings, zero sampled seam gaps, facing direction within 0.001 degree. Two-second holds test residual motion after freezing the skeleton. Matched 30/60 Hz positions differ by up to 10.1 mm walking and 27.5 mm running.

The opening is constrained to face along the forearm. When it points down the rim gathers and the fabric behind it carries the drop. This real-time approximation permits local compression. A trial preserving the rim arc via deep corrugations produced pointed folds and was rejected. No calibrated weave, bending stiffness, density, stretch limit, full self-contact, torso clearance or physical validation is claimed. Preserve the earlier proximal forearm caveat. No export, adoption or Unity change.
