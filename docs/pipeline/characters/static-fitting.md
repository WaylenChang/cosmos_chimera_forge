# Static art and fitting prototypes

## Independent art

The coordinator locates original front, three-quarter, side and back sheets through the Drive character handoff index. Record input hashes. Use a fresh directory per role and revision. For delegated work use a fresh context per character, as in the GPT-6.3 Astra studies. Supply only the approved sheets and creative brief. Exclude key art, prior models, scripts, screenshots, measurements, previous prompts, style presets and production recipes.

Prioritize static fidelity. Inspect the face, expression, hair silhouette, garment construction, materials and accessories from multiple angles. Leave implementation choices open. Consider native code for measured bottlenecks. Reopen the GLB, inspect geometry and record editable BLEND, GLB, beauty, detail and multi-angle outputs. Seal at least the BLEND, GLB and beauty image with SHA-256 before accessing the old version. Never overwrite a sealed study to rebuild it.

When comparison is authorized, verify the adopted main GLB against its Drive pointer. Compare normalized full height, rest pose, camera, light and exposure. Separate studio effects from portable materials. Keep the comparison read-only. Record tradeoffs per character. A successful study alone cannot establish the cause of an improvement.

## Local studies

The 2026-12-18 comparison in `Art/_incoming/astraArt18/index.html` used Motion 26 for Yeh and Roen and the December 15 Profile for Amemori. These are historical baselines. Recheck adoption before future comparisons. Each role has its own `refs/`, `final.blend`, `final.glb` and renders. Verify all three entries in the adjacent `<role>.seal.json` against the study root. The builder checks only the source GLB. Keep derivatives in `fitting/`.

## Local reproduction

Check for an existing server and the requested role files first. Reuse a verified instance. Building replaces local derivatives. Run only the needed command and omit unchanged roles.

The ignored `Art/` folder is required. Use the verified `Art/_incoming/rain-dec15-profile/chr_protagonist_amemori_sumiha/candidate/` main GLB and the local `humanoid_motion_library` catalog and BVHs. Keep the room dependencies in `tools/character_room.py` for historical playback. From the repository root run

```powershell
python -B tools/acg-character/build_static_fitting.py roen yeh_chengxi amemori_sumiha
python -B tools/static_room.py
```

The loopback preview on port 18343 serves the existing character-skill-demo.html. Select astra_art for the unmodified study or astra_fit for the derived GLB. Face adjustments live in the page session. The room's wardrobe slots support frame geometry replacement, accessory palettes and removal. Body coverage is incomplete. The clothes and hair filters are approximate. Keep the sealed studies, normal room routes, adopted assets and saves separate.

The active fitting baseline is the 122-joint Amemori Profile (20261215). Adjust bind centers and inverse binds per recipient. Keep the earlier Roen rig out of these builds. Preserve the original female motion with bind translation adjustments. For Roen use verified male capture, with sources and frame ranges in `asset.extras.maleRetarget`. The first ten replacements use ACCAD Open Motion Project (The Ohio State University, CC BY 3.0). Remaining clips temporarily use Profile motion and still need male references. The studio label distinguishes them. Inspect the in-place foot contacts and retime events before game use.

These models require per-character skinning, complete underlayers, independent outfits, grip alignment, cloth checks, morph extremes and game validation before adoption. Studio lighting and contour passes are specific to the Blender scenes.

## Integration checks

- Select each character and switch between the static and fitted versions. Check actual mounted assets, console errors, reset, part filters and the 2D comparison. Preserve the original viewer and state handlers.
- Test jaw width, eye spacing and eye height together, then restore defaults. Inspect facial layers from the side. Change the glasses geometry, switch accessory palettes, remove and restore each slot. Check for orphaned details. Keep full clothing removal pending until underlying anatomy exists.
- The superseded first fitting copies exposed 64 joints and 158 game clips. Local smoke checks covered idle, walk, run, jump, role changes, morph values and frame swapping. See `fitting/check-pair.log` and `fitting/check-amemori.log`. These counts describe one build. Validate actual game IDs and transitions separately.
- Amemori's long sleeves crossed the waist when lowered. The room applies pose-dependent drape morphs in `tools/character-room/studio.js`. Recheck the belt, backpack and sleeves in motion. Other runtimes need equivalent behavior. Full cloth simulation, collision coverage and Unity acceptance remain open.

## Retention

The local inventory and cleanup receipt live alongside the studies. Matching bytes alone do not make a file disposable. Historical validation consumes both intermediate and promoted paths in pass37, pass39 and pass40b. Keep both while those tools depend on them.
