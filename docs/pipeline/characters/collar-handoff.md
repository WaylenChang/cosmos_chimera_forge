# Collar and strap handoff

Local viewer candidates only. [MEMORY.md](../../../MEMORY.md) owns Release and motion selection. Use the [fitting skill](../../../.agents/skills/astra-fitting-audit/SKILL.md#layered-revisions) for the inspection sequence. An explicit role or revision overrides this table.

| Role | Unloaded | Strap view | Gallery | Edge median / peak (mm) |
|---|---|---|---|---|
| Roen | seat81c :18834 | seat81c3pack :18837 | [81](../../../Art/_incoming/astraArt18/fitting/seat81c/review.html) | 6.5 / 31.7 |
| Yeh | seat81c :18834 | seat81c3pack :18837 | [81](../../../Art/_incoming/astraArt18/fitting/seat81c/review.html) | 8.6 / 28.6 |
| Amemori | rain82c :18840 | rain82cpack :18841 | [82](../../../Art/_incoming/astraArt18/fitting/rain82c/review.html) | 4.0 / 25.2 |

For Amemori body motion and the dressed default, resume [Body 84](body84.md). Use the Amemori selection in 82 for collar comparisons. The other characters in that room were not reviewed there. The gallery links target the correct role. The render toggle restores occluders. A strap end extending to the hidden bag is still attached.

## Resume from the repository root

1. Run `python -B tools/acg-character/check_collar_handoff.py --gait` with Python 3.11+. It reads the archive without changing it. Missing inputs require the matching local study folder under `Art/_incoming/astraArt18/fitting`, including review receipts, images, models and scripts. Preserve earlier trials. Never substitute a Release GLB for a missing player.
2. Restart only missing rooms with `python -B tools/acg-character/seat81.py seat81c 18834 --serve`. Substitute the table name and port. Use `rain82.py` for both 82 rooms. Keep the shared sleeve resources from hang61fit63c. Run the checker with `--live` for the four players and served models. It compares against local receipts, without re-rendering.
3. For new captures use a fresh folder, the existing Chrome CDP session and the staged verify.cjs. Check version switches before rebuilding. seat81.py applies the last Yeh correction only for the exact 81c3pack name. Base new changes on verified player bytes or explicitly port that correction. A renamed stage can silently drop a patch. Recheck the edited source reproduces the recorded player. A 10 vs 12 mm fold coefficient once changed the reconstructed hood.
4. Keep real pack removal separate from the visibility-only inspection. Check unloaded layers first. Before accepting a loaded repair compare the same actor, style, clip time, camera, draw range and garment owners. Restore the full outfit and reassess occlusion.

Run `python -B tools/acg-character/test_collar_handoff.py` after changing the checker. The archive is external to Git. Keep served receipts with the corresponding player, GLBs, audit code and capture ledgers.

## Evidence limits and next checks

- Each pair covers two styles at idle, pickup 40% and run frame 9 of 22. Layer isolation and repeat remount were sampled at idle. The six loaded samples per role recorded zero drift in the selected mesh position arrays and bone world matrices and no tested strap/pad crossings. The comparison is within the loaded player at matched off/on times. The separate unloaded room supplies visual controls. Verify full owner identity and posed vertices on future captures.
- The reported edge distances are unsigned nearest-triangle measurements. Inspect the worst station on each side. Small gaps can hide penetration and a clean collision count can hide lift. No continuous acceptance, complete hardware, hidden-skin, garment self-contact, second LOD, export or adoption follows.
- Repeat the [80i gait control](fit80.md) on the new players. Prioritize Roen walk frames 7–9, alternate Yeh run 6–7 and pickup 24%, 40%, 55% and 72%. Check run 8–10, head turns, reversals, interpolation and settling. Recheck the full hood, hair, headset and bag. Old results cannot validate a changed collar or new return triangles.

## Why earlier versions failed

- [77](collar77.md) and [78–79](collar78.md). Dressed references obscure layer boundaries. Infer hidden edges from adjacent views, opening geometry, waist, belt and overlap. A sealed seam can still float. Amemori needed the actual lining and an extended sleeve cap. An extra patch missed the opening. A change that cleared stride contact worsened pickup. Compare each mesh and phase before aggregating.
- [80](fit80.md). The user rejected pressure-driven clothing movement. Port only the harness regions around the newer blouse code. Keep posed cloth fixed and solve the equipment. Row-only probes missed convex trim. Raising the entire strip bridged the shoulder. Front-facing probes failed around the ribs. Use interval support, independent rail heights and local side probes. Reset history on seeks. Keep attachment hardware aligned.
- [81](seat81.md). Draw-only isolation exposed the placket, cords, nape and trim behind hair and equipment. Do not hide an entire clothing slot to remove a headset. Stop a neckline edit before the insignia. Preserve both stripe rails on the final panel. Audit by slot as well as name.
- [82](rain82.md). The user still saw a high collar and upward neck pull after static fitting. Test bone influence before narrowing a collar further. Lower the rim independently of the shoulder and inspect the rear for exposed skin.
