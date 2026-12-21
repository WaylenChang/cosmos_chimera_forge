# Amemori run 58q

[Run preview](http://127.0.0.1:18456/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run). Local fitting candidate with pack off. Keep [57p](tailor57.md) for idle and walk. Paint Release, Drive, skeleton, hand motion, timing and the T cycle are unchanged. The player differs from 57p only by its candidate label.

## Construction

Fan transverse sections through the posed bend. Leave space for the returning forearm and redistribute the upper folds across the elbow. Project the [56g](tailor56.md) gravity and acceleration history onto the free direction. The hip-relative clearance field guides the lower panel past the skirt. Both panels share the crown and hem. A quadratic spatial lattice distributes simultaneous corrections for the hem, two opening arcs and whole sleeve area. Refit at quarter steps for 88 cloth samples over the original 22-frame loop. Speed changes reuse the bake.

The area reference is the first T grid in tailor53/final for each style. The earlier row-10-down measure omitted the crown, and the crossed 56g run stretched the upper strip. Preserve total material area while allowing redistribution across row 10. The loaded rim and hem targets use the corresponding 56g style, side, face and time. Arc length is distinct from aperture width. These checks do not establish local strain or printed motif fidelity.

## Evidence

Local workspace under Art/_incoming/astraArt18/fitting. Room tailor58q-room and review58q1ba2gnvb with served.json, live.json and matched captures. The 11 served digests matched. The GLB, idle and walk were byte-identical to 57p. A fresh rebuild reproduced both run binaries.

| Measurement | Original | Alternate |
| --- | ---: | ---: |
| T grid per sleeve, m² | 0.190529 | 0.207038 |
| Peak interpolated area error | 0.190% | 0.234% |
| Single-sleeve grid samples with proper crossings | 0 / 704 | 0 / 704 |
| Mounted rim per face, mm | 364.37–373.97 | 401.36–410.72 |
| Mounted common hem, mm | 453.85–454.66 | 491.87–492.68 |

The offline check samples both marked surfaces together per sleeve at 1/16 of an authored frame through wrap. The 16 mounted poses passed the free-panel body, hand and outfit screens, lip direction and skinned grid checks. Eight original remounts repeated the rim lengths. The arm still gathers fabric at deep flexion. Grid tests exclude coplanar contact, thickness, lining and refined binding self-contact. They do not cover uninterrupted sweeps, equipment, interruptions, independent visual approval or game export.

## Failure guide

| Symptom | Evidence and response |
| --- | --- |
| A clean grid still cuts the body | 58d hit the forearm and skirt. Check the returning wrist against the shoulder and the moving hem against waist trim. Map refined tape indices before assigning a row. |
| Length recovery creates folds | 58h met key dimensions but local row corrections reversed faces. Use the shared spatial field in [the solver](../../../tools/acg-character/tailor58.py). Preserve separate arc targets for both faces. |
| Mounted samples pass while interpolation fails | 58m failed between frames. Increasing one correction band did not solve it. Refit intermediate poses, check the player again and inspect the last interval. Trial o still crossed near the alternate shoulder at 21.25. Smooth that attachment band locally. |
| The lower panel passes while the whole sleeve shrinks | 58p kept rows 10–40 but omitted the crown. Large isolated crown offsets introduced new crossings. In 58q, distribute upper slack and solve all four constraints together. The user requested area preservation. The T reference and numerical tolerances are engineering choices. |

## Recheck

From the root with Python 3.11, NumPy, SciPy and Node, run `python -B tools/acg-character/verify_sleeve58.py`. Add `--live` to match all 11 existing routes. This checks pinned inputs, archived 57p idle/walk and 58q run, remounts, loaded dimensions and dense run interpolation. The 72 records include 48 external contact screens. No new browser sample is taken. Run `python -B tools/acg-character/test_sleeve58.py` for failure cases.

Git alone lacks the fitting workspace. Restore the same-version 53 grids, 44 run poses under tailor56, 56g and 57p rooms, review57paifpnzkx, 58q room, review58q1ba2gnvb and Paint Release. Stop on mismatched digests. Never regenerate pins to pass. Keep archived run 57p out of the combined pass.

For fresh mounted evidence reuse the dedicated Chrome session via ROOM_CDP_PORT. Start the server separately only on a free port. Omit `run` from inspect to capture all three clips. A fast probe is partial.

    python -B tools/acg-character/tailor58.py serve q 18456
    python -B tools/acg-character/tailor58.py inspect q 18456 run

Rebuild in a fresh sibling using `python -B tools/acg-character/tailor58.py build TRIAL PORT` with an unused alphanumeric suffix and port. Compare new run bytes and captures separately. Keep archived rooms immutable.
