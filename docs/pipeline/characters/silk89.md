# Amemori sleeve self-contact 89

[Open the dressed climb study](http://127.0.0.1:18890/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=climb_move). Derived from [88b](motion88.md). Local only. Preserve the Release.

## Method

The 88b material map shows a returning fold near the elbow crown and overlapping rows where the short sleeve flares into the long panel. Uniform smoothing in the captured poses lost about 6% of some panel areas. Spreading the entire lower panel increased contacts between faces. Neither trial is used.

[The raised-arm correction](../../../tools/acg-character/silk89.js) measures compression across the sewn crown along the wider ring below it. Both faces take the same fan displacement. Short alternating bend and recovery passes favor the grain down the flared cut. Weights and the pressure range are estimates for this cut. Apply displacements through each actual skin inverse to the shell and lining after torso support and before binding normals and motif updates. Keep the last row, facing, cuff opening, shoulder anchors and the driving grid untouched. No changes to pose, timing, gravity, air drag, motion history or the 88b load limits. Only climb hold and movement use this correction.

## Dressed comparison

The main mesh triangle screen uses four matched phases each of hold and movement. The 32 same-mesh rows include lining. Same-panel intersections fell from 5,205 to 2,604 with no increased rows. Opposing panel intersections fell from 990 to 888. Four opposing rows increased on .002/.003 at half hold (58 to 70), start of movement (51 to 53) and half movement (56 to 62), and on the other sleeve at start of movement (55 to 64). No newly affected mesh/pose rows. Shoulder strap went from 1,660 to 1,658, pad from 2,303 to 2,298 and kosode remained at 939. At quarter movement .003 still has 553 same-panel pairs, down from 636.

Counts include local folds, intentional seams and overlapping linings. The screen excludes generated trim, coplanar cuts, containment, full body clearance and swept contact. It does not establish continuous clearance or visual acceptance. Other roles, outfits, transitions, interrupted playback, export and adoption remain open.

## Replay

Use [the read-only handoff](motion-lessons.md#amemori-secondary-motion) first. If the port is free, start the existing room from the repository root. Reuse the project Chrome session via ROOM_CDP_PORT for fresh captures.

~~~powershell
python -B tools/acg-character/rain82.py rain82silk89 18890 --serve
~~~

Run node Art/_incoming/astraArt18/fitting/rain82silk89/verify.cjs detail with a fresh OUT per capture. Use CONTACT=1 for the eight phases or DENSE=1 for the 95-frame replay. Add BASE88=1 only for the 88b control on 18889. Run sequentially. The archived comparison uses 88b/check162011, hit89, dense88 and replay89. Run python -B tools/acg-character/verify_silk89.py to regenerate [the paired report](../../../Art/_incoming/astraArt18/fitting/rain82silk89/comparison.json).

## Motion checks

In the mounted 95-frame comparison including wrap, all 276 bone world matrices and elbow and wrist load and response vectors matched exactly. Opening measurements and sampled hem positions were identical. Both sewn edges remained closed. Minimum opening drop was 286.85 mm. The minimum free-panel distance to the forearm axis proxy was 98.71 mm. This is not skin clearance.

Interior world RMS speed on the sampled grid was 99.930% of control in hold and 99.938% in movement. Relative velocity field differences were 3.07% and 2.71%. World velocities include actor motion. These checks do not establish physical calibration. Main mesh area was 98.19–99.31% of control, averaging 98.98%. The highest per-panel 99th percentile edge length ratio to the rest cut went from 2.955 to 2.944. Strong local stretch and folds remain. Largest sampled displacement was 13.98 mm. See [88b](../../../Art/_incoming/astraArt18/fitting/rain82silk89/dense88/chr_climb_move150.jpg) and [89](../../../Art/_incoming/astraArt18/fitting/rain82silk89/replay89/chr_climb_move150.jpg) at the same movement phase.

See [Fold 90](fold90.md) for the deep fold, lining and stretch comparison.
