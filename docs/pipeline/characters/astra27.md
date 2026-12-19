# Review27 · badges and hanging cloth

Use a fresh [Review25 stage](astra25.md#stage-a-replay). Run `python -B tools/acg-character/install_astra27.py $next` before serving. With the shared dedicated Chrome session run `node "$next/test27.cjs" detail roen yeh_chengxi amemori_sumiha`. Keep Review26 and the Release unchanged.

The local stage is Art/_incoming/astraArt18/fitting/review27 on port 18357. Check served.json, *-motion27.json, *-badge.jpg, *-detail.jpg and *-seq-*.jpg. The six-view ledger supersedes earlier exploratory static captures. The chest badges and backpack decorations are separate from the arm designs. Reference the sealed studies' front and three-quarter sheets.

The arm graphics reuse the sleeve surface and its skin weights. On this Three.js build the overlay material must explicitly enable skinning. Mask the back of the UV projection. An unskinned overlay floated at the bind pose during the first test.

Seven Roen strips use 14 constrained segments each. During the original-style run the four backpack centerlines deviated up to 11.4–16.8 mm from their respective endpoint chords. Pocket strips reached 17.6 and 25.0 mm. The sampled drawn centerlines matched their simulation nodes within 0.001 mm. Amemori has open cuff returns and three 16-segment guides per side. The guides reached 26.0 mm of bend before lateral blending. The cuff test checks the attached edge, not arm clearance. Length measures the guide, not the fabric area or edge strain.

The two-style five-clip test covers 1,122 samples with props off. It checks pause and rewind. Check the sleeve against the waist, pack and elbow during recovery and interrupted movement. These are viewer-only estimates. No general collision solver, full crossing scan, alternate LOD, Unity validation or release change.
