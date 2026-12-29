# Final lining projection on the supported sleeve

Local 209 and 210 use the same 155 model and [208](cloth208.md) outer material solver. The order matters. After support, contact and seam constraints have finished, measure each lining direction against the final triangle normals. With one movable lining point per update, the projected gauge and the signed inner area are affine in the point displacement. Test candidates on a sphere of the cut gauge. Reject candidates that spend more than the available thickness or orientation margin. Restore the previous directions if an arm probe detects contact.

209 updates interior rows only. 210 includes both sides of each sewn row in one triangle fan and uses one rotation for the pair. Limit angular departure from the pre-projection direction to 0.35 radians within the current solve. This is not a temporal speed cap. Neither variant uses action identifiers.

## Evidence

Across 162 poses in six dressed motions, thin, reversed and opposing triangle counts were respectively 24053 / 3455 / 1640 in 208, 23218 / 3107 / 1221 in 209 and 20658 / 2497 / 1211 in 210. No arm hits were sampled. Relative to 208, 210 worsened none of these counts per panel. Relative to 209, 7 panels had more thin samples, 9 more reversed and 11 more opposing. Inspect the individual poses in the room review and wallAudit.json. The maximum increase in single-step vertex travel relative to 208 was 2.223 mm at run step 11 panel 0. The material's outer length, area and transverse errors stayed unchanged. Solve times were measured with varying browser load and cannot establish a speedup.

The 13 close-ups compare actual triangle indices, not just panel totals. audit210.py checks the final direction relative to 208 and outputs the comparison with both controls. Run after browserReplay200.py 210, review192.py 210 and auditHem205.py 210. test_shell210.cjs covers the shared edge, angular bound, outer position, unit length and projection on a synthetic curved shell.

## Remaining bends

folds209.py pairs edges by winding across both material faces. For two unit-normal projections normalized by the sum of each triangle's gauges, combine the two weighted normal vectors at each shared vertex. Their norms plus the weights of the two unshared vertices bound the sum of both projections. A bound below one rules out retaining half the projected gauge on both sides at the current geometry. There were 1092 such adjacent pairs in 13 poses, including 242 at shared seams. The same triangle can participate in several pairs.

The offline fold211.js experiment rotates interior vertices around their longitudinal neighbours and bounds row error. Two passes reduced thin samples from 2754 to 2728 on those poses. This is a screen only. It does not validate motion, full contact history, performance or visual adoption. The large transverse residual, sharp folds, other motions and live playback remain open.
