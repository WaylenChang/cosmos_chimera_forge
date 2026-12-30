# Protagonist appearance study 01

Use [archive recovery](cast-1230.md#archive-viewer-and-p2-controls) for retired paths. Verify this viewer with `python -B .local/cast-1230/cloud_room.py check 0`. The commands below require the original local inputs.

[Amemori](http://127.0.0.1:19862/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) · [Roen](http://127.0.0.1:19862/character-skill-demo.html?character=chr_protagonist_roen&version=local:chr_protagonist_roen:astra_fit) · [Yeh](http://127.0.0.1:19862/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit)

Local review on the [19861 physical profile and support pass](body-profile-1229.md). Keep 828C, 63c, saved actions and adoption pointers unchanged. The 12 [reference hashes](../../../.local/body-profile-handoff-1229/sheets.json) identify the nonlegacy portrait designs. Historical paint verification encountered a missing pre-roen-neck/fitting/roen-motion.bin and Review31 evidence drift. The direct 19861 comparison and both current Release checks passed.

## Visual review

Use `.local/portrait-1229/` in the shared prior archive. The paired `comparison.png` and `outfits.png` show 19861 above 19862 at the same idle tick and camera. Inspect `angles.png`, `wardrobe.png`, `back.png` and `motion.png` in role order.

| Role | GLB materials | Visual change | Remaining detail |
|---|---:|---|---|
| Amemori | 17 | Warmer lower iris, cooler aubergine locks and distinct red accent | Fine hair seams and shoulder strap edges |
| Roen | 20 | Gray-violet eyes, cocoa and honey locks, folded pearl jacket against charcoal | Overlapping lock tips near temple |
| Yeh | 18 | Amber iris, darker locks, visible white cap planes and deeper navy | Short strap transitions near upper chest |

The [palette builder](../../../tools/acg-character/portrait_room.py) writes color factors and proportionate emission to the GLBs. The [light response](../../../tools/acg-character/portrait.glsl) belongs to the original fitting renderer. Preserve its paint switch and base diagnostic. Unity shader parity, visual selection and gameplay performance remain open. Minor clipping was deferred.

## Verification

Rebuild only in an empty sibling with restored inputs. Historical comparison commands follow.

```powershell
python -B tools/acg-character/portrait_room.py --live
python -B tools/acg-character/check_portrait.py .local/portrait-1229/before .local/portrait-1229/polished
```

[Receipt](../../../Art/_incoming/astraArt18/fitting/portrait-1229/motion.json) · [Probe](../../../.local/portrait-1229/ground.cjs) · [Log](../../../.local/portrait-1229/progress.log). All GLB binary payloads and all non-material JSON match. The initial outfit map is sparse on a fresh origin. Compare effective slots using the viewer's original fallback. The 18 comparisons include uncovered, original and alternate states at idle entry and through run tick 6. Check the visible meshes, sampled foot and ankle data and pack removal and remount. Both catalogs contain 158 animations per role. These are focused captures only. No new contact sweep or sustained playback measurement was performed.
