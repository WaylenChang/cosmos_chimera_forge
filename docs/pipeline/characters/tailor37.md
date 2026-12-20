# Tailor 37

Rain sleeve correction on [Tailor 36](tailor36.md). Viewer only, port 18379. The right wrist approached the upper sleeve and its woven stripe at zero drape depth. Both sleeves use the same wrist-relative radial indentation, up to 8 mm. No changes to the rig, clips, positive-drop silk or cuff. Preserve Paint Release and both candidates.

Local evidence in `Art/_incoming/astraArt18/fitting/tailor37` includes `before` (original contacts at the beginning), `control` (Tailor 36 hashes), `run30`, `run60`, `shoulders`, `forearm` and `details.html`. Verify the staged script and matched ledgers via:

```powershell
python -B tools/acg-character/stage_tailor37.py --check Art/_incoming/astraArt18/fitting/tailor37
```

Original and alternate, props off, both wrists. The probe includes drawn body triangles with any vertex reaching 475 mm lateral bind position, hand accessories, drawn sleeve panels, trim, gusset and cuff. Zero wrist intersections in 142 running and 202 walking samples including repeated endpoints. Six spot checks per replay include a two-second hold. All 9,560 positive-drop silk vertex positions in upper-arm coordinates match the control byte for byte per sampled frame, using SHA-256. A separate 450 mm boundary found forearm crossings against the upper sleeve and trim near the start of running. This is not whole-arm clearance. Roen and Yeh retained both outfit and pack checks with no hood or collar crossing in three walking samples per style.

To rebuild use stage_tailor37.py with --stage and --port as in Tailor 36, then start stage_astra22.py serve. Use a fresh OUT directory for each FPS (30 and 60) with the existing ROOM_CDP_PORT and node audit.cjs detail amemori_sumiha. The local ref.cjs and ref.js compare against port 18378 and base.js. Keep the existing receipts. Other actions, props, LODs and exported assets remain outside this check.
