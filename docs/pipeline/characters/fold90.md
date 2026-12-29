# Amemori sleeve fold 90

[Open the dressed room](http://127.0.0.1:18891/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=climb_move). Raised-arm study on [Silk 89](silk89.md). Same model, default outfit, clip clock and 88b force history. Local only. Keep the selected Release.

## Construction

The 57-column by 41-row grid has two layers per panel. Row 10 separates the area bands. Rows 0 and 40 are sewn. These indices apply only to this topology. The captured 89 panels folded back at the flare near columns 20–26. The largest edge stretch occurred just before the binding at column 52. The lining also turned across the opposite face at the bottom stitch. Pushing both branches apart symmetrically created new folds near the shoulder. That trial was excluded.

[Fold 90](../../../tools/acg-character/fold90.js) uses the projected span of both faces to open the returning layer horizontally under compression. The response fades into the existing grid. From columns 36 through 52 redistribute tension along the current arc using the cut lengths. Keep the outer opening in place. Aim the lining into the wedge between the two faces at the shared bottom stitch, including beneath the binding. Convert world corrections through the actual skin blends before normals and motif updates. The pressure range, maximum lateral correction of 28 mm and redistribution strength are estimates. The solve is spatial and does not feed the supports or modify the motion integrator.

## Matched contacts

Four phases per clip in climb hold and movement. Each number counts intersecting triangle pairs in the dressed main panels, including their lining. Same-panel intersections fell from 2,604 to 767. None of the 32 panel/pose rows increased. At quarter movement .002 and .003 fell from 415 and 553 to 103 and 60. At three-quarter movement the other sleeve fell from 473 and 627 to 112 and 61.

Between faces the raw screen fell from 888 to 788 with six existing rows worse and no new rows. The subset without a common sewn vertex fell from 101 to 2. Both residual pairs were at quarter movement on .002/.003. The subset excludes triangle pairs sharing a material index at row 0 or 40 on the same layer. Those excluded pairs can still contain real crossings. Do not subtract them from the raw report or equate the subset with clearance. Shoulder strap (1,658), pad (2,298) and kosode (939) were unchanged. This screen excludes generated binding triangles, full skin, swept intersections, coplanar cuts and containment. Other roles, outfits, transitions, interruptions, engine export and adoption remain open.

## Verification

Use [the read-only handoff](motion-lessons.md#amemori-secondary-motion) first. If the port is free, start the existing room from the repository root. Reuse the project Chrome session via ROOM_CDP_PORT for fresh captures.

~~~powershell
python -B tools/acg-character/rain82.py rain82silk90 18891 --serve
~~~

Use node Art/_incoming/astraArt18/fitting/rain82silk90/verify.cjs detail with fresh OUT folders. Set CONTACT=1 for the triangle screen or DENSE=1 for the motion probe. Add BASE89=1 only for the control at 18890. Run sequentially. Clear BASE89, CONTACT and DENSE between modes. Wait for the complete mount before sampling. A failed load left a served receipt alone in the earlier 89 trial. The archived control snapshot snap contains 89 world geometry at all eight phases. Run `node tools/acg-character/contact90.cjs --check` to verify the stored classification. Omit the flag only to regenerate classified.json. For fresh controls use CONTACT=1 with BASE89=1. Run `python -B tools/acg-character/verify_fold90.py` to compare hit90, dense89 and dense90 and write [the paired report](../../../Art/_incoming/astraArt18/fitting/rain82silk90/comparison.json).

## Dressed replay

All 95 frames including wrap matched the 276 bone matrices, elbow and wrist loads and responses, clip time and outer opening measurements. Both shared seams stayed closed. Minimum cuff drop was 286.85 mm. Sampled cloth displacement peaked at 18.72 mm. Interior world RMS speed was 98.59% of control in hold and 99.62% in movement. Relative velocity field differences were 11.82% and 4.79%. World motion includes the actor. Visual and material calibration remain open.

Across 380 panel samples, main area ratios to 89 ranged from 99.51% to 100.47% with mean 99.99%. Upper and lower bands averaged 99.96% and 100.00%. Hem arc averaged 99.84% with minimum 98.89%. Relative to the original cut, upper area averaged 97.07% and lower area 142.78% with a lower-panel peak of 179.97%. The high lower-area ratio was already present in 89 and remains unresolved. Surface area includes folds and does not measure visible coverage.

Exterior grid edges are compared with the source cut in both material directions. The worst individual length ratio fell from 3.631 to 3.047. Mean per-panel peak fell from 3.497 to 2.338 and mean per-panel 99th percentile from 2.307 to 2.226. Neither metric increased in any matched panel sample. Severe local strain persists. See [before](../../../Art/_incoming/astraArt18/fitting/rain82silk90/beforechr_climb_move150.jpg) and [after](../../../Art/_incoming/astraArt18/fitting/rain82silk90/afterchr_climb_move150.jpg).
