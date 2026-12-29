# Amemori shared hem 193

Local study derived from [188](cloth188.md). The fitted model has the same SHA-256 as 155. No asset or Release change.

## Method

Both panels share their lower boundary. Pull overstretched neighbouring seam edges toward the average of the two cut pitches. Respect the contact tangents of both faces and spread the displacement over the lower quarter. Recover length on each face by varying the smooth deviation from its chord above the hem, stopping at a support in the attached half. Reject the entire paired step and halve it if either face fails. The coupled projection follows this pass, with 16 iterations and 0.14 transverse gain. The observed changes include both interventions. The rule has no motion identifier.

189 failed to move a taut synthetic seam and the browser worker timed out during concurrent validation. Preserve the partial result. 190 added joint backtracking and 191 a smooth mode. Both failed the taut seam test. 192 moved the anchor with support and passed but used a partial length residual for contact direction. 193 computes the full residual first. The synthetic peak dropped from 29.214 to 5.406 mm and rotation drift was below 3e-13 m. This is a numerical check only.

## Evidence

Use cloth193.py and --serve on 18994, reusing CDP 19383 sequentially. Use surface166 with version 193, then travel185.run on challenge and faces as for 188. Use challenge182.capture for bow steps 10–14, swim 23–26 and backward roll 6 and 13. Use seamControl on 188 and bowShots on 192 and 193. hemRoll193.py 188 192 193 adds tracked side and rear views. Run summary193.py then review192.py 193. The gallery verifies identical skin and panel coordinates on replacement shots. Run test_hem189.cjs with the room path and repeat the checks for 188.

Across 162 browser samples, measured arm hits were zero and peak grain error was 0.080023 mm. Peak transverse drift fell from 154.417 to 137.107 mm. Of 648 panel measurements, 554 improved and 33 worsened. Swim step 26 panel 0 worsened by 22.321 mm. Peak absolute rendered area drift increased from 5.55% to 5.95%. Thin projections fell from 32690 to 30708 but increased on 101 samples. Reversed projections fell from 5920 to 5309 and opposite face normals from 3143 to 3004. See summary.json and per-clip panels.json for regressions. Across eleven captures the two shell boundaries stayed closed and peak hem edge length fell from 66.237 to 40.416 mm. A pointed cuff and severe local creasing persist at swim steps 25 and 26.

Node replay via replay161.replay with surface166.cjs on bowShots still differs by 0.375404 mm. Browser measurements remain authoritative for this sample. Median fit times by clip were 411–595 ms. No all-clip, transition, live performance, full garment contact or thickness acceptance. Inspect the persistent upstream fold and inner face normals before increasing tension. Audit the sleeve33 support grid and opening modes alongside solveFabric before claiming a single solver for every garment.
