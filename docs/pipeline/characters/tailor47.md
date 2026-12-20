# Tailor 47 fitting cycle

[Open the controlled arm cycle](http://127.0.0.1:18391/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&pose=sleeve). Re-select the sleeve button in basic motions. Use normal orbit, zoom, seek, speed, pause and wardrobe controls. The link starts with the original middle and pack off. Only this independent viewer adds the pose. Preserve [46](tailor46.md), the idle control and gait. No release, export or general motion adoption.

## Construction

The cycle uses the 46 T cut, a 22 mm design interpretation at the inner hem, and the same bone endpoints. A damped fold response and a gravity offset in world down load the free panel. Smooth adjacent material rows, then project their lengths alongside the original area, hem and mouth constraints. The study uses sampled cloth, not live collision physics. Native bone tracks and cubic interpolation of the two style grids match the mixer clock. Keep paused orbit independent of pose time.

The grid file contains 186 frames at 30 Hz. Each frame stores right then left, two outer panels per side, 2337 XYZ float32 vertices each. Rebuild the thin lining offsets, motifs and axial lip in the room. Interpolated frames can vary between keys. Do not infer local strain from total area or one cross section.

## Evidence

Under Art/_incoming/astraArt18/fitting, tailor47/bake contains the two ledgers and source receipts. Both styles passed the 0.1 percent drift check for combined shell area per sleeve, hem, rim and row 30 paths. Original row 30 spans 397.846–397.936 mm, compared to 351–401 mm in 46. The shirt variant uses its own cut. Nine screens per style found no body or hand hits. Bottoms still intersect in descent, idle and ascent. At frame 93 the counts were 28 and 32 mesh pairs respectively. Check elbow bunching, trim, motion, intersections and visible design separately.

The live report in tailor47-room/live47.json covers original, alternate and remounted original at frames 0, 48, 48.5, 93, 138 and 185. The sampled lip tangent stayed within 0.002 degrees of the forearm axis. The launcher and manual checks use the existing dedicated Chrome profile.

## Reproduction

From the root run python -B tools/acg-character/tailor47.py --serve to restart the staged room. Use --stage once for an absent tailor47-room. Verify a bake with --check followed by its output folder. For a new solve pass --solver with a fresh fitting sibling and --port with an available port. Serve the solver via stage_astra22.py and follow [44](tailor44.md#replay) with its own audit.cjs and a fresh OUT name. Preserve existing evidence. The playback server reads tailor47/bake by default. The solver room alone does not serve the fitting button.
