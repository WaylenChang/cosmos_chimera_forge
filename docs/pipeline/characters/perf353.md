# Amemori accessory and material frame studies

353 derives from 350. The 351 waist variant remains separate. The current
batch98 group holds the complete weighted skin and bind product. Reuse
that matrix only after batch98 succeeds and the piece and skin group match.
Keep the Three.js inverse. The fallback still builds the product locally.
The fabric and piping solvers use separate stopping rules and identical
edge order, pins, peak and energy criteria to 326. Scratch memory belongs
to the main instance and is reused after panel work has joined.

Node test353.cjs runs the production accessory batch with moving bones and
a skin weight version change. All 8,640 frame matrices and 60 fabric and
piping results matched. This synthetic fixture took 35.35 versus 17.18 ms.
The supervised measure353.py run uses perf353/status1798165980892389300.log.

354 adds batches of at most 4,096 frames per mesh with the original order
of four-weight blending, bind, inverse bind and world products. All matrices
and weights are read on each invocation. Only the row grouping persists.
The determinant guard and inverse use their original distinct expressions.
Node test354.cjs matched 140,400 frames and inverses across three meshes,
including a split batch and updated weights. Both paths rejected the
singular case. The timed 20 warm passes took 29.11 versus 13.89 ms.

Use the corresponding perf script under tools/acg-character to build and
--serve on 19163 or 19164. The 354 supervisor writes
perf354/status1798166088222476200.log. It checks per-step frame counts and
trim activity in addition to the existing native and full-load checks.
Neither synthetic benchmark establishes playback speed.

## 353 diagnostic

The 24 paired native images matched. Live receipt live1798166250525139800
measured 40 current steps at 1.967 FPS and added 18.950 seconds of debt.
All 80 sleeve and 1,800 panel jobs completed. The accessory pass averaged
16.825 ms. It ran 1,840 piping jobs, 1,080 fabric jobs and 81,960 matrix
reads without fallback. Material preparation took 97.578 ms and skirt
finishing took 117.649 ms. This did not meet the live target.
See [355 and 356](perf356.md) for ring scheduling.

## 354 diagnostic

The 24 native pairs and independent state histories matched. Receipt
live1798166481426639600 measured 48 steps at 2.360 FPS with 18.726 s of
additional debt. The per-step material batch covered 31,225 rows in 110
groups and averaged 8.091 ms. Waist integration averaged 82.011 ms and
skirt finishing 118.293 ms. All 96 sleeve and 2,160 panel jobs completed.
These single samples do not establish a controlled comparison or acceptance.
