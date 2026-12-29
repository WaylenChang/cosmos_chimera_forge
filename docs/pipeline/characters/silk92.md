# Amemori sleeve study 92

[Matched views and local playback](../../../Art/_incoming/astraArt18/fitting/rain82silk92/review.html) against [91](silk91.md). Local study on Body 84. No adoption.

## Method

On the actual 57 by 41 cut, the last edge before the facing carried the largest climbing strain in the sampled snapshots. Measure the live cross-grain arc against the original cut from column 32 to 52. Share the horizontal tension correction between both faces below row 10, translate the five facing columns together and redistribute interior points on the curved arc. Keep vertical cuff drop fixed. The remaining high edge at column 0 is near the proximal attachment.

Forging showed folds near columns 20–35 and skirt cuts primarily in the lower distal panel. Use a flared front proxy in moving hip space, guide both faces together and fan the elbow over the material interval between columns 14 and 39. The clearance, arch and compliance are estimated. The lining turns with the corrected outer surface. The proxy cannot guarantee clearance through every pose. A second tension pass in offline snapshot trials reduced lower area to about 90% of the cut and raised self-contact counts. Excluded.

## Matched evidence

[Per-panel data](../../../Art/_incoming/astraArt18/fitting/rain82silk92/check/comparison.json) cover 62 hold, 33 movement and 50 forge samples, including wrap. Same mounted GLB, outfit, clip times, 276 bone matrices, elbow and wrist loads and responses. Seams held. World RMS speeds relative to 91 were 99.59%, 99.80% and 100.30%, with velocity field differences of 3.36%, 2.37% and 17.87%. These include actor movement and do not establish physical accuracy.

- Climb hold and movement lower areas averaged 123.01% and 122.00% of cut, down from 135.02% and 133.73%. Peak across both clips fell from 157.04% to 144.45%. Peak edge ratio fell from 1.933 to 1.790. No increases in lower area, p99 or peak over 380 panel samples. Mean hem arcs changed from 489 to 445 mm and 490 to 448 mm. Cuff drop was unchanged and the free opening moved horizontally.
- Forge mean upper and lower area changed from 85.19% and 98.51% to 78.62% and 105.76%. Mean p99 edge ratio rose from 1.613 to 1.830 across 200 panels, with all rows worse. 101 peak ratios increased. Overall peak stayed at 2.381. Mean horizontal cuff offset rose from 55 to 62 mm. Review compression and cross-grain strain before adoption.

[Contact changes](../../../Art/_incoming/astraArt18/fitting/rain82silk92/check/contacts.json) count triangle pairs at four phases per clip. No newly affected mesh-pose combinations. Forge self pairs fell from 27,636 to 10,386 with no worse rows, skirt pairs from 7,812 to zero. Opposing faces rose from 6,731 to 7,189, with six worse rows at start, half and three quarters. Excluding shared stitches, 6,433 rose to 6,846. Hold opposing pairs rose from 398 to 423. Movement self pairs rose from 465 to 468 with .001 worse at three quarters. Nonshared opposing pairs rose from two to five at quarter movement on .002 and .003. Generated binding, full skin, props, containment, coplanar and swept cuts, transitions and other outfits remain unverified.

## Next checks

- Inspect .002/.003 at quarter climb movement and .001 at three quarters. Recheck the proximal edge and rising forearm in profile. Measure area and local percentiles separately from visible coverage.
- In forge compare both face pairs at start, half and three quarters with the lining isolated. Recover upper area and reduce opposing cuts while retaining skirt clearance. Test the binding, full skin, prop, intervening frames, interrupted entries and settling. Inspect the actual pleats before tuning the estimated pelvis proxy.
- Offline snapshot trials located the flare at columns 20–35 and skirt pressure toward the distal hem. Forcing the opening to stay fixed displaced tension inward. Uniform column spacing overstretched the flare. Extra tension reduced area and restored folds. Screen candidates on snapshots, then verify the dressed player. These indices and coefficients apply only to this cut.

## Reproduction

1. Run `python -B tools/acg-character/resume_silk92.py` from the repository root. Add `--live 92` for the [climb](http://127.0.0.1:18893/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=climb_move) and [forge](http://127.0.0.1:18893/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=craft_forge) player. See [server recovery](motion-lessons.md#amemori-secondary-motion).
2. The 92 archive uses `check` and `checkhit`. Its `base` and `basehit` must match 91's `third` and `thirdhit`. Run `python -B tools/acg-character/test_resume_silk92.py` to exercise rejection cases. The verify_silk scripts regenerate reports and pictures. Keep them off reviewed inputs during recovery.
3. For new captures use a separate room and one existing Chrome session via ROOM_CDP_PORT. From the room run `node verify.cjs detail` sequentially with a fresh OUT per run. Set only DENSE=1 for movement or CONTACT=1 for hits. Clear unused flags entirely. BASE91=1 selects the control in the 92 runner. Verify served, mount and result receipts separately. Pair the exact same modes, order and history before comparing.
