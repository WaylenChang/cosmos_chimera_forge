# Bounded seam recovery and compiled material paths

Local studies only. Keep the source pattern and Release independent. See [the hem study](cloth205.md) for the pressure-only control 203 and the distributed recovery trial 205. The separate 198 survey has a different solver and cannot validate these changes.

## 206

The baseline contact solve uses the pressure-only hem with the old displacement threshold. A second solve starts from exactly the same pre-wrap material state only for a net seam shortage above 1% of cut width. The trigger is an experimental cost control. It is not an acceptance threshold. After arm support, compare measured arm intersections, warp error, stretch energy, seam error, peak transverse error and tensile peak. The two panels are accepted or restored together. A 0.08 mm margin is applied to the last two width comparisons. The existing particle state advances once regardless of the result. No clip names, animation phase or precomputed poses enter the decision.

The same player also reuses two sets of modal weights and skips projection work on converged columns. The 206 SHA-256 is ce038492802a1fa43f5c31f445201e02016e185cf84d509a31d1ac589bbd1009. [206 gallery](../../../Art/_incoming/astraArt18/fitting/rain82cloth206/review.html) compares 203 on six dressed clips, with 13 sampled detail poses.

- No sampled arm hits. No higher absolute width peaks across the 648 panel observations. Eight improved. Overall width peak 85.913 to 74.941 mm. The bow step 12 return hem went from -85.913 to +6.126 mm. Two rows added 0.00884 mm of tensile error. The largest seam error among the 13 close-ups was 28.328 mm. Lower length and gap metrics matched exactly.
- Peak longitudinal deviation 0.079988 mm and maximum paired gap error 0.000236 mm do not establish normal thickness. Thin samples rose from 24066 to 24070. Bow 18 added 12 on panel 1 and 0.652 percentage points of area deviation on panel 0. Bow 12 panel 1 added 17 opposing triangles. Bow 24 panel 0 added 2.77 mm of peak travel. Bow still looks bunched and roll retains an angular tip.
- Run the stage with cloth206.py and test_select206.cjs against the resulting studio.js. Run browserReplay200.py 206, review192.py 206 and auditHem205.py 206 on completed captures to regenerate the comparison. The browser checks reuse the existing dedicated CDP session. The repeated mesh files are immutable hard links.

## 207

path207.c and pair207.c implement the same in-place, double-precision yarn projection, including the masked subset, moving arm clearances, fixed boundaries, 24 projection steps, fallback and local relaxation. Basis weights are computed in the viewer engine to avoid differences in trigonometry. The underlying renderer and coupled constraints are unchanged. Build with cloth207.py, run test_path207.cjs with the 206 and 207 room directories and run parity207.py on both sets of recorded outputs. The same-engine post-particle replay is a diagnostic, never a playback source.

A pair of instrumented diagnostic passes on 13 frames measured 115 and 482 ms per sample inside the new and previous material paths respectively. Both reproduced the captured shell points exactly. The browser was shared with other work. These are nested timings, not an FPS test. Mounted per-clip medians and measured geometry take precedence.


The mounted 207 SHA-256 is 1c9662cad08aaf3ef86556520baaad1690bb13ef5ec326c0b83f8a89556ecf58. [207 comparison](../../../Art/_incoming/astraArt18/fitting/rain82cloth207/review.html) records exact equality to 206 on all 162 measured rows excluding fitMs, all sampled body and sleeve geometry, recorded material state and all 45 JPEG payloads including fixed and tracking views. The per-step median from the raw rows ranged from 531 to 784 ms. The pre-existing audit excludes the initial fit while parity207.py includes it. Neither shows real-time performance. Rebuild the report with browserReplay200.py 207, review192.py 207 and parity207.py. The separate upload208.py replay reused invariant support buffers within each wrap trial and had zero peak residual. That optimization has not been mounted.

Continue from 207 for further measurements. Address the 74.94 mm width error at run 22 and the actual fold thickness before broader validation. Preserve the full contact checks, 203 as the signed control, the existing browser session and the independent 155 baseline. Neither the earlier 198 survey nor a 13-pose replay verifies these changes across all actions.
