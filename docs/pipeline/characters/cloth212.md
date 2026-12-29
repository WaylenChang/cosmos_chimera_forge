# Local fold relaxation and gravity isolation

Continue [210](cloth210.md) with the original 155 model. No Release changes.

## 211 and 212

At a sharp fan, rotate a single vertex about the chord through its two longitudinal neighbours. The two segment lengths are invariant. Keep the sewn rows fixed. Evaluate the adjacent face normals, winding and inner triangle area. The accumulated absolute error of each transverse row and of the entire panel area must stay within their starting values. Restore both panels if the resulting shell intersects the arm. 211 allowed vertices just above half gauge to cross that threshold. 212 protects the lower bound in the tolerance band and skips the expensive search at smooth vertices. Both use 210 as the comparison.

Test the staged player with test_fold211.cjs and the 210 bowShots/result.json. In the browser capture the six clips, then run browserReplay200.py 212, review192.py 212, auditHem205.py 212 and audit211.py 212. The 211 intermediate raw bowShots and hemRoll were discarded after review. Its comparison remains available in the self-contained report.

In 13 matched views of 212, the 120-degree fold count including sewn rows decreased from 2240 to 2162. The analytic thickness bound failed at 1030 adjacent pairs versus 1092. One extra pair was infeasible on the first sleeve in swim step 26. The subset at the seam increased by one pair on the first sleeve in bow step 13. There were no new measured thin, opposing or reversed triangles in these views. The 377 rows improving by over 0.001 mm came with zero rows worsening by that amount. The maximum longitudinal segment change measured on rendered vertices was 0.000139 mm and the sewn rows did not move.

Across 162 poses, 212 showed no arm hits and 20313 thin samples. The largest transverse length residual was still 72.399 mm. Nine lower-garment measurements changed by at most 0.000030 mm. The two trials ran during other browser work. Timing does not establish live playback. Inspect the actual report and the 159-motion survey before broader conclusions.

The full survey uses this exact player. Run survey212.py to check the mounted baseline and install the probe, then test_watch198.py under CLOTH_SURVEY_VERSION=212. watch156.py survey212 uses the existing ROOM_CDP_PORT. Never run a duplicate. The worker saves clips.jsonl. The supervisor checks equality against the aggregated result before removing that duplicate. Check the self-updating survey212/status.html for per-motion statistics and the final receipt.

## 213 isolated experiment

The 212 particle constraints inherited three downward angular drives plus flattening of the return width axis. Remove these in cloth213.py to isolate the effects of gravity from the material constraints. Keep gravity on the shared solver, moving supports, drag, strip lengths and material bending. test_frame213.cjs exercises the selected local constraints on the same synthetic sheet at multiple rotations with gravity excluded from the test. The maximum discrepancy decreased from 50.46 mm to numerical precision. This does not establish that the dressed result has acceptable swing, length or contact. Test the player before adopting.
