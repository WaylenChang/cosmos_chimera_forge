# Inner elbow contact studies

## 200

Use [199](cloth199.md) for the control. The same marked cuts and gravity solver remain. In 200 the bend shortens the available contact span along each support by its inset. The free sheet fades out of the constraint. Only the projection after the particle step changes. The sleeve and lower solver receive no animation identifiers. Existing body pose and skin adjustments from 155 are separate.

The mounted player SHA-256 is 978e5cdc0f7391c7c7def6ef9e01b8a07db6a8a446de8ca6f316759e867b3d9e. [View the 200 comparison](../../../Art/_incoming/astraArt18/fitting/rain82cloth200/review.html). The swim 25 sleeve opens up and has less of a pointed crease, but the bow still shows bunched layers. Do not adopt. Across 162 time samples the swim transverse peak fell from 120.645 to 5.068 mm, but run steps 22 and 23 panel 0 introduced 57 and 55 triangle hits. Run peak width error grew to 144.331 mm and peak area error rose to 7.452%. Thin samples grew from 25182 to 28646. Roll peak width error rose to 63.619 mm. The archived stressShots include roll 10–12 and run 20–23. The run ends at step 23.

A shared upper-edge correction on four recorded inputs reduced the transverse error but increased thin and opposing samples. See bench/root.c and numeric results. Do not apply this change to the controls.

## Replay boundary

The Node and Chrome math libraries produce different floating-point results for trigonometric operations. In a paired replay of the same pre-wrap data, the first different grid hashes appeared immediately after wrapping. Chrome reproduced the measured result exactly. This observation does not establish that trigonometry is the sole cause. The strict Node failure stands.

Set ROOM_CDP_PORT to the dedicated running browser. From the project root run `python -B tools/acg-character/browserReplay200.py` for 199 and 197. Append the version number for 200 or 201. The test uses the extracted production grid solver in an isolated blank tab, checks shell positions at 13 poses and compares the triangle counts with the shared detector. Each of 197, 199 and 200 matched its own 121524 recorded shell positions exactly in Chrome 159. This is a post-particle replay test only. It does not establish cross-engine equality, full animation determinism, thickness quality or live throughput. No replay data is used to drive the viewer.

## 201

Test sticking and sliding at the same pose, restoring the starting material state before the second solve. The second trial runs under transverse tension above 4% or unresolved triangle contact. This trigger limits extra work. It is not an acceptance threshold. Compare contact first and require a reduction in both peak transverse error and stretch energy when counts tie. Bound the longitudinal residual before accepting the trial. Keep both faces and the lining direction field together.

Build with `python -B tools/acg-character/cloth201.py`. The room uses serial dispatch on 19002. All models linked to 156 are immutable. Run test_contact201.cjs and test_elbow200.cjs against the staged studio.js and verify matched temporal changes before adoption.

The 201 room resolved the two new run penetrations. The 201 to 199 comparison shows a new bow discontinuity at step 14. A lower combined stretch energy concealed an increase of 40.9 mm on panel 0.

## 202

[Matched viewer captures](../../../Art/_incoming/astraArt18/fitting/rain82cloth202/review.html) compare 202 with 201. The new tie-breaker requires non-increasing peak absolute width error on both panels independently. Browser 202 player SHA-256 is 41f265aa8a7acfdba89ab33dcd86c7978f0872e32007643d82b522e0934a24cc. Build with cloth202.py. Repeat browserReplay200.py 202, review192.py 202, audit202.py and signed202.py from tools/acg-character against the local captures. Do not edit the archived hard-linked GLBs.

The three rejected sliding branches relative to 201 were right sleeve bow 14 and 19 and roll 2. All 648 measured sleeve panels matched the expected branch, including contact and wall measurements. Lower measurements match 201. Seven lower entries in pickup 0–2 diverged from 199 by up to 0.000555 mm, still within the length and gap bounds. Equality to 199 is not established.

Against 199, no panel's absolute width peak rose and 40 fell. Swim peak width error fell from 120.645 to 5.449 mm, while bow stayed at 85.913 mm. The fold remains bunched in bow. Sampled sleeve/arm hits were zero. Thin samples fell from 25182 to 24250, but bow 17 panel 0 added 97 thin and 36 reversed samples. Peak warp and gauge deviations were 0.079988 and 0.000236 mm. Paired distances do not establish normal thickness. Area error still peaks at 7.316%. Bow 16 panel 1 added 21.355 mm of peak travel. Relative to the upper arm, swim 26 panel 2 added 12.974 mm. The fit medians of 539–723 ms per step do not support real time.

Use signed.json for the signed width check. Three panel samples gained tensile error in bow 16–18, worst +27.312 mm on step 18 panel 0. Two gained compression, worst +1.682 mm on swim 24 panel 1. The next physical change should distinguish tension from slack and avoid switching contact modes when stretching the other face. Keep the 198 survey separate from all these results. These candidates are local studies only.
