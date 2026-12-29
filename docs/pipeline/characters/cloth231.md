# Amemori local studies 228–231

Use the original 155 cut. Keep Release and the browser profile unchanged. See [227](cloth227.md) and [223](cloth223.md). Neither the old 212 survey nor the 229 survey certifies 231.

## Integration

227 had 11 sleeve-arm intersections on backward roll step 15. Do not use its shear and compression changes. The other five short clips had no sampled arm intersections. The 61-step hold reproduced the temporary measurement exactly after stripping the build metadata. Its redundant raw copy was removed after validating all measured values and 150 extracted images.

228 replaces the independent spring pair on soft hanging assemblies with two constrained material spans in solveFabric. Their skin blend supplies the moving anchor. The two ribbon groups, two middle tassels, two pack tassels and game strap use the shared fixed clock, gravity, damping and directional compliance. Hard lamps, earrings and hair retain separate responses. The backpack webbing load is still a separate rail model. Do not claim all garment geometry is solved. See hanging228.js and test_hanging228.cjs.

229 integrates those assemblies with the 223 garment and 226 compiled projection. The mounted backward roll matches all 20 corresponding 223 measurements for panels, walls, strain, arm triangles and waist. At local port 19029, watch156.py with CLOTH_SURVEY_VERSION=229 runs the full survey. Use survey229/status.html. Each pose records seven assembly entries in addition to the continuous full-skin arm and waist checks. Assembly values in order are maximum stretch, maximum shrink, maximum movement and chain length error, all in mm. These are relative to the moving skin before accessory displacement. They cannot prove unstretched rest geometry.

230 tried to pin the whole attachment ring to its pre-motion positions and regressed the tie. 231 holds the moved ring in place. It accepts a projected mesh only if both maximum edge deviation and total squared edge error decrease. Rendering is still subject to floating point rounding. Shared vertices with matching position and skin weights are welded for this solve. Compare accessory228/review.html in the 231 room. The runner takes 24 chronological run poses including the fractional clip endpoint. The 228 and 231 support, rotation, bend and simulated length records agree exactly. Among 1008 mesh/step pairs, no maximum absolute edge error increased by more than 0.01 mm. Edge errors are nonzero. Check trim continuity, hard ferrules, the ends of the straps and motion reversals before selection.

231 player SHA-256 is 6b50eaedcd36b6d3a37e2d0a93cc45192dd975c601e4af3fc3f69c78f2c2f9f4. Local port 19031. The six-clip check started using validate215.py and CLOTH_STUDY=231, with the existing ROOM_CDP_PORT=19383. See validation231/status.html, then assembly231.json for differences against 223. Do not restart an existing job. Full 231 coverage and real-time performance are open.
