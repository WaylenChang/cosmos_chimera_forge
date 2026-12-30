# P1 face, hair and costume review

Use [archive recovery](cast-1230.md#archive-viewer-and-p2-controls) for retired paths. Verify this viewer with `python -B .local/cast-1230/cloud_room.py check 2`. Open the [verified P1 comparison](http://127.0.0.1:19868/p1/).

[Amemori](http://127.0.0.1:19864/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&p1=after) · [Roen](http://127.0.0.1:19864/character-skill-demo.html?character=chr_protagonist_roen&version=local:chr_protagonist_roen:astra_fit&p1=after) · [Yeh](http://127.0.0.1:19864/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit&p1=after) · [P0 control](structure-p0-1229.md)

Local review pending art approval. The top selector remounts either the independent P1 candidate or a frozen copy of the 19863 P0 GLB on the same viewer. Keep 19863 for the old origin and settings. Portrait 01, releases 828C and 63c, manual selections, animation lab and adoption pointers are unchanged. The P1 selector is local to 19864.

## Evidence

- [Comparisons](../../../.local/p1-portrait-1229/report/index.html) · [face sheet](http://127.0.0.1:19868/p1/summary.png) · offline review (`.local/p1-portrait-1229/P1-review.zip`) · [role hashes](../../../Art/_incoming/astraArt18/fitting/p1-portrait-1229/motion.json).
- [Full body](../../../.local/p1-portrait-1229/report/measurements.csv) · [height bands](../../../.local/p1-portrait-1229/report/bands.csv) · [registered skin widths](../../../.local/p1-portrait-1229/report/jaw.csv) · [playback](../../../.local/p1-portrait-1229/report/playback.json) · [verification log](../../../.local/p1-portrait-1229/verify.log).
- The [sheet review](../../../.agents/skills/blender-anime-character/references/sheet-review.md) uses the [original approved sheets and registrations](../../../.local/sheet-audit-1229/projection/metrics.json). P0 was captured again on 19863. All 12 white renders and registered silhouettes matched the previous results. Apply the same transform to both revisions. The four views have equal weight. Oblique yaw is estimated at 54°, 39° and 47°. The other angles have no independent sheet scores.
- The frontal width error uses the average absolute skin width difference at 50, 65, 75 and 85 percent of eye-to-chin height, in sheet pixels. Omit occluded rows and retain 95 percent separately for context. Manual readings have roughly 1–3 px uncertainty. The larger changes at the cheeks deserve more weight than subpixel differences.
- [Viewer adjustments](../../../.local/p1-portrait-1229/adjust.py) stay on the P1 path. Check the low locks, shoulder design and shorts in the room when reviewing the GLBs. Transfer these changes separately if approved for a different runtime.

| Candidate | Captures | Mean silhouette IoU, % | Mean width error, px | Remaining visual checks |
| --- | --- | --- | --- | --- |
| [Amemori v3](../../../.local/p1-portrait-1229/amemori_sumiha/review.json) | shot5, turn1, play1 | 77.410 → 77.420 | 9.86 → 2.96, three rows | Oblique and rear silhouettes lost 0.151 and 0.051 points. Inspect the far eye, bun depth, side locks, tassels and sleeve in motion. |
| Roen v3 (`.local/p1-portrait-1229/roen/review.json`) | shot6, turn1, play1 | 77.607 → 78.524 | 1.74 → 0.61 | Front lost 0.033 points. Inspect the narrow rear hair, orange hood lining and residual upper and lower strap gaps. Upper gap width fell by 2 px while lower gap area grew. |
| Yeh v5 (`.local/p1-portrait-1229/yeh_chengxi/review.json`) | shot7, turn2, play2 | 75.431 → 76.703 | 12.33 → 2.89 | All four whole-body scores rose. Check the tail curl, belt height, shorts, leg pouch and hidden intersections. The static cuff result covers the drawn triangles only. |

## Recheck

Each candidate retained the original rig, skin bindings and 158 animation clips. The viewer can add an extra study clip on remount. The verification scripts checked 30,186 protected accessors per role. The checks cover the uncovered body, original and travel outfits, pack removal and remount, idle entry and run through tick 6. The comparison checks recorded pose and foot data, visible items and the action catalog. It does not establish full motion contact, continuous playback speed, live facial tracking, Unity parity or visual acceptance.

The [measurement script](../../../.local/p1-portrait-1229/metrics.py), [local readings](../../../.local/p1-portrait-1229/assemble.py) and [playback checks](../../../.local/p1-portrait-1229/play.py) select matching captures by served hashes. The [report exporter](../../../.local/p1-portrait-1229/report/export.cjs) reuses the dedicated browser on 19383. The [bundle helper](../../../.local/p1-portrait-1229/bundle.py) includes the approved views, comparison masks, captures and checksums. The viewer and model assets are separate from the report.
