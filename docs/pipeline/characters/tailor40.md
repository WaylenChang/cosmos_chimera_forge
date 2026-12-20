# Tailor 40 (rejected)

The user rejected this interpretation of relaxed sleeve folds and restored [Tailor 39](tailor39.md). Keep this experiment for diagnosis only. No particular replacement shape was approved.

## Findings

- Preserving the sewn length addressed a real measurement gap. A projected span cannot distinguish gathered cloth from lost material. Fixed returns can satisfy length while producing conspicuous repeated ridges, loops or pointed silhouettes. The alternate cut needed a different bend profile. Inspect both the lining and the complete dressed figure before tuning motion.
- The review30 and review60 ledgers passed the interval, wrist and opening screens. Peak sampled interval change was below 0.025%. Original walking mean horizontal reach increased from 131 to 176 mm at 30 Hz.
- The separate body gate failed. In `body/rows.jsonl` the first alternate run probe (120) recorded 34 and 35 hits on Draped_silk002 and Draped_silk003. The first alternate walk probe (137) recorded 162 on Draped_silk002. These are probe counts, not distinct defects. See `verify.err` for the terminal exception. A generic interruption status hides this failure. The stage checker alone does not run this gate.

## Reconstruction

Archived viewer on port 18382. The experiment used the two silk panels, binding and opening plane from 39. It solved the shared endpoint before moving either face, rotated intervals from rows 10 through 40 into returns and translated whole strips near the forearm. Gravity and the dynamic panel drove the endpoint. Upper transitions, transverse strain and fold self-contact fall outside the length check.

Local evidence in Art/_incoming/astraArt18/fitting/tailor40:

- prior, compare40 and compare.html show the same original-style frames, plus the new alternate. The axial close-up uses a clipping plane. compare40 includes 238 sampled poses across standing idle, walking and running at nominal 30 Hz. Check both shell and lining loops for proper segment crossings, the join, binding axis, and segment lengths on both sides at columns 24, 32, 40, 48 and 56. Its hand check runs only at three capture times. narrow samples the hanging sleeve against drawn body triangles in the original style.
- The supervised replay writes progress.log, review30, review60, body, details.html and verify.log or verify.err. Use their actual receipts. All other test folders are development evidence. In particular pass30 and pass60 precede the extra clearance response. Do not use them as approval.
- Run python -B tools/acg-character/stage_tailor40.py to verify reconstruction. After the two full replays add --check Art/_incoming/astraArt18/fitting/tailor40. The body sample is separate. Use fresh destinations for another replay following Tailor 39. The six rows at each rate now include chr_idle. An extra newline in the pinned studio patch is intentional for byte identity.

No full body, hidden skin, equipment or self-contact certification follows from these samples. No Drive, export, game acceptance or release selection changes.
