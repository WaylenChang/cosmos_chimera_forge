# Amemori 185 and 186 | Motion through arm contact

Both rooms derive from the pinned [183 player](cloth183.md). The 184 survey is a distinct serial evaluation of 183. Preserve that job and its files. These are local candidates using the 155 fitting mesh and existing controls.

## Contact model

The 183 affected samples split into two groups. Near the shoulder, the lining and occasionally outer skin passed through the upper arm beyond the axial support interval. At the elbow and forearm some long edges crossed the centre of the limb despite apparently clear endpoints. Directly disabling free drape caused large width changes. Projecting vertices at intermediate increments alone left holes across edges. Retain the experimental screens in rain82cloth185/bench.

Extend shoulder support to the proximal end, bound the first sample bin and account for both walls when testing the arm interior. route185.js checks vertices and long-edge midpoints against a conservative inner region of each limb. On a deep violation, replay the geometric projection from the same integrated particles with a tangent plane during support release. No extra simulation time is advanced. Retain the incoming solve and both lining fields if the penetration measure does not improve or length residual grows above the incoming tolerance. The proxy is approximate. The browser audit separately intersects actual hidden arm triangles against the dressed silk and binding. Endpoint and midpoint tests alone cannot demonstrate contact safety.

The alternate path unwraps the polar angle along the connected strip before limiting the bend. 185 walks from shoulder to cuff and 186 walks from the free boundary toward the shoulder. Both use body pose and material state, without motion names. Branch selection remains discrete and can cause visible pops.

## Reproduction

Build cloth185.py and cloth186.py and serve each with --serve on 18986 and 18987. Use the existing CDP profile. test_route185.cjs takes a studio.js path and checks long edges with clear endpoints, seed restoration, both outcomes of the alternate solve, length rejection and lining rollback. Reuse test_clock174.cjs, test_corner164.cjs, test_transport181.cjs, test_strip183.cjs and test_coupled182.cjs.

travel185.run audits matched full clips with wall measurements and per-step world-space motion. Use the original 183 travel folder as control. The additional contactShots comparison uses contact185.contacts after surface166 setup. relative185.py estimates the moving upper-arm frame by least-squares rigid alignment of its skinned vertices. Only consecutive sampled poses are comparable. Run review186.py to build the standalone browser comparison and separate JSON records. Offline reconstruction remains a separate check.

## Results

183, 185 and 186 were measured over the same 162 steps in six clips. Both candidates removed the 484 arm triangle intersections observed on 12 steps of 183, with none newly detected. The 186 raised-arm contact captures were checked again against actual hidden skin in two separate browser runs. This does not establish unrestricted contact safety. In 186 thin projections fell from 32861 to 32661 but reversed projections rose from 5832 to 5906 and opposing normals from 2889 to 3175. Across the two sets of 312 and 336 panel samples, 80 worsened in absolute area error, 43 in thin count, 32 in reversed count and 46 in opposing normals. See faces/worse.json and challenge/worse.json. Bow peak longitudinal residual remains 21.806 mm. Swimming transverse error reached 154.417 mm. Median fitting times were 341 to 531 ms depending on clip.

For swimming, the peak world-space panel RMS displacement was 88.76 mm in 183, 135.79 mm in 185, and 130.25 mm in 186. The 186 upturns moved to steps 17 and 22, outside the adjacent pairs in the original contact-only selection. Capture reversal186.sequence on 183 and 186 with a tracking camera and a complete swimming lead-in. Relative to rigid upper-arm alignment, the worst swimming step in that window reached 118.30 mm RMS at step 22 in 186. The sleeve flips across the raised arm. A 3.529 m world-space displacement at backward roll step 19 is shared across all three versions. It includes character motion and does not isolate the garment.

The two contact capture runs use different preceding roll durations. Same-frame body samples match exactly. The largest repeated vertex difference was 8.367 mm in both versions at swimming step 24. Inspect reversal/repeat.json. The paired captured mesh checks still found no 186 arm crossings. Track the fixed-step reset and branch history before transferring the contact algorithm. Keep the continuous displacement measurement across the entry and exit of each contact. The report is a browser comparison only. Full coverage, uninterrupted physics, visual fit, physical thickness, other collisions and live acceptance remain open.
