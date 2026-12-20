# Tailor 45 idle preview

Open Art/_incoming/astraArt18/fitting/tailor45/idle.html for the 44 comparison. Only j is the review candidate. Earlier trials include elbow ridges and arm crossings. The user accepted the 43 opening direction and flagged the 44 rear folds. Keep 39 gait and Paint Release unchanged.

Stack scaled sections above the opening along gravity, smooth adjacent strips and support the elbow behind the arm. At chr_idle 22/30 s, both styles and arms retained the sampled opening and passed length and body/hand screens. On both outer panels, rows 17–40 across columns 30–51, the median vertical drop per arm increased from 20–24 to 93–95 mm. Upward steps across all four samples fell from 356 to zero at millimetre resolution. This does not establish full-cycle or self-contact clearance. Pack-off bottoms intersections increased from 29 mesh pairs each to 33 original and 32 alternate. Resolve separately before adoption.

Run from the repository root with the [44 prerequisites](tailor44.md#replay).

    python -B tools/acg-character/tailor_idle.py --version 45 --capture Art/_incoming/astraArt18/fitting/tailor45/j

For a fresh replay add --version 45 to both staging and capture in the 44 procedure. Use a fresh sibling and port. The j diagnostic also logged indices for body hits, with no hits recorded.

## Cloth quantity fails across poses

Keep the same apparent amount of silk through every action. Match the front design in T-pose, including the diagonal hem. Preserve the approved opening. Use one material cut per style and constrain both directions, shear and area through transitions. Projected width can change with folds. Do not accept a pose from longitudinal length alone.

Local diagnostic in tailor45/amount.js and amount.cjs, evidence in amount2/rows.jsonl and frames 0–5. The probe switches from idle to skeleton rest with fitting active, then walk, run, rest and idle. It samples direct switches without blending. Compare frame 22 at 30 Hz. Shots 1 and 4 show a shallower hem slope than the front design. The original style right sleeve measures as follows.

| Pose | Shell area (cm²) | Hem path (mm) |
| --- | ---: | ---: |
| Source | 1218 | 458 |
| Idle | 1199 | 280 |
| T | 1366 | 504 |
| Walk | 1144 | 678 |
| Run | 1927 | 774 |

Sum both outer panels of one sleeve from row 10 through 40, 3120 shell triangles each, excluding separate trim and lining. Trace row 40 once across columns 0–56 including facing. These are 3D paths, not image widths. The alternate style also varies across poses. Its source row was captured before the first fitting update after switching style, so do not treat that source value as an independent cut measurement. Both T samples agree to the displayed precision. No continuous lift, exhaustive clip coverage or adoption.
