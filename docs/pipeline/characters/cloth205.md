# Signed strain and paired sleeve hem

Local experiments based on [the inner elbow comparison](cloth200.md). Leave 155, the selected Release and the separate 198 survey intact. All rooms reference immutable shared GLBs. Only the sleeve material code changes. No clip or pose identifiers are passed into the solver.

## 203

Require non-increasing absolute width error and tensile error separately on each sleeve face when comparing sliding with sticking at equal contact counts. Relative to 202 this rejected sliding at bow 16, 17 and 18 on the right. All 648 measured panels matched the predicted branch. Against 199 there were no higher tensile peaks in these samples. Two rows gained compression with a maximum increase of 1.682 mm. Thin samples fell to 24066, but opposing orientations increased to 1643 from 1624 in 202. Peak transverse error stayed at 85.913 mm in bow. [203 gallery](../../../Art/_incoming/astraArt18/fitting/rain82cloth203/review.html) and audit203.py cover the signed checks.

## 204 and 205

In [204](../../../Art/_incoming/astraArt18/fitting/rain82cloth204/review.html) the local compressive response ramps up with net seam shortening. Bow 12 right return hem error changed from -85.913 to -23.561 mm. However the 10 micrometre step cutoff suppresses small corrections in a uniformly shortened edge. The 204 kernel fails test_slack204.cjs.

In [205](../../../Art/_incoming/astraArt18/fitting/rain82cloth205/review.html) accumulate missing edge lengths along their directions, remove the common translation and reproject onto both yarn lengths. The synthetic 280 mm hems recovered from 266.562 and 253.136 mm to 279.987 and 279.966 mm. Both attached edges stayed fixed in this kernel test. Full shoulder contact still needs separate review.

Both use 203 for the browser comparison. Neither is approved. The shared gravity solver, time steps, arm checks and source pattern are unchanged. Compare all 162 dressed samples and 13 matched captures. Normal thickness failures, angular folds, travel and any added local distortion remain material even with small paired gauge errors. No broader motion or real-time acceptance is established.

For each N of 204 and 205 run browserReplay200.py N, review192.py N and auditHem205.py N in order from tools/acg-character using the existing room session. The final audit adds signed.json, lower.json and seamLength.json to the report. Test code in test_slack204.cjs expects a room directory. Keep diagnostic data out of the runtime.

## Playback investigation

profile205.py instruments only the post-particle sleeve solve on 13 browser snapshots. Material path projection was 30.6% of measured stages in one run. path206.py skips already converged basis projections and precomputes the two sets of weights and differences. Both branches replayed all 121524 shell points exactly. The timings varied with concurrent work. This is a diagnostic prototype without a mounted 206 player. Retain strict parity checks and measure in isolation before claiming a speedup.

## 205 decision

The 205 player hash is 9ecf917e0fecaacbf63bbb0f232b484ffdee5e7c676a186c9507a3cd9626846a. The same-engine replay had zero position residual. There were no sampled sleeve/arm hits. Peak transverse error decreased from 85.913 to 74.877 mm. Bow 12 return hem overshot to +6.126 mm and the upper seam still had +35.325 mm of error. The 13 close-ups had coincident seam points and peak hem error 28.457 mm. Bow remained bunched with a pointed corner and roll retained angular folds.

Across all 648 panel samples relative to 203, 131 absolute width peaks increased, including sling 8 panel 1 by 15.426 mm. Compression worsened there by 17.045 mm. Run 22 panel 0 added 11.351 mm of stretch and 8.557 mm of peak travel. Opposing triangles increased from 1643 to 1746 despite fewer thin samples. Thirty lower readings differed within 0.000237 mm. The per-clip median fit times were 598–1181 ms during shared browser use. Retain 203 as the signed-strain control. Investigate an energy-constrained hem update that accepts only useful recovery and checks both sides after arm support, without action-specific rules.
